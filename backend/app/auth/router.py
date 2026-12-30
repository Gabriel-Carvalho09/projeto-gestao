from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode
import base64
import hashlib
import secrets
import httpx
from authlib.jose import JsonWebToken, JoseError
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.email import EmailDeliveryError, confirmation_body, recovery_body, send_email
from app.auth.models import GoogleOAuthState, Sessao, TokenAutenticacao, Usuario
from app.auth.rate_limit import clear_account, consume as consume_rate_limit
from app.auth.schemas import EmailRequest, LoginRequest, MinhaContaRead, RegisterRequest, ResetPasswordRequest, TokenRequest, UsuarioRead
from app.auth.security import create_one_time_token, create_session, current_session, get_current_user, hash_token, normalize_email, password_hasher, require_csrf, verify_password
from app.config import settings
from app.db import get_db

router = APIRouter(prefix="/auth", tags=["autenticação"])
_attempts: dict[str, list[float]] = {}  # compatibilidade com fixtures antigas; o contador real fica no banco.


def _check_rate_limit(db: Session, key: str, message: str, origin: str) -> None:
    for bucket_key in (key, f"origin:{origin}"):
        allowed, retry_after = consume_rate_limit(db, bucket_key, settings.login_rate_limit_attempts,
                                                   settings.login_rate_limit_window_seconds)
        if not allowed:
            raise HTTPException(status_code=429, detail=message, headers={"Retry-After": str(retry_after)})


def _clear_rate_limit(db: Session, key: str) -> None:
    # O bucket da origem é deliberadamente preservado após um sucesso.
    clear_account(db, key)


def _google_redirect(code: str) -> RedirectResponse:
    return RedirectResponse(f"{settings.app_base_url}/?oauth_error={quote(code)}", status_code=303)


def _set_oauth_browser_cookie(response: Response, state: str) -> None:
    response.set_cookie(
        "gestao_oauth_state", state, httponly=True, secure=settings.cookie_secure,
        samesite="lax", max_age=600, path="/auth/google",
    )


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def _google_authorization_url(db: Session, owner_id: int | None = None, session_id: int | None = None) -> str:
    now = datetime.now(timezone.utc)
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    db.query(GoogleOAuthState).filter(GoogleOAuthState.expira_em < now).delete(synchronize_session=False)
    db.add(GoogleOAuthState(state_hash=hash_token(state), nonce_hash=hash_token(nonce), code_verifier=verifier,
                            usuario_id=owner_id, sessao_id=session_id, expira_em=now + timedelta(minutes=10)))
    db.commit()
    params = urlencode({"client_id": settings.google_client_id, "redirect_uri": settings.google_redirect_uri,
                        "response_type": "code", "scope": "openid email profile", "state": state,
                        "nonce": nonce, "code_challenge": _pkce_challenge(verifier), "code_challenge_method": "S256"})
    return f"{settings.google_authorization_endpoint}?{params}"


def _validate_google_token(id_token: str, jwks: dict, expected_nonce_hash: str) -> tuple[dict | None, str | None]:
    try:
        claims = JsonWebToken(["RS256"]).decode(id_token, jwks)
        claims.validate(leeway=60)
    except (JoseError, ValueError, KeyError, TypeError) as exc:
        return None, "token_expirado" if "expired" in str(exc).lower() else "token_invalido"
    issuer = claims.get("iss")
    if issuer not in {"https://accounts.google.com", "accounts.google.com"}:
        return None, "emissor_invalido"
    audience = claims.get("aud")
    if settings.google_client_id not in (audience if isinstance(audience, list) else [audience]):
        return None, "audiencia_invalida"
    nonce = claims.get("nonce")
    if not isinstance(nonce, str) or not secrets.compare_digest(hash_token(nonce), expected_nonce_hash):
        return None, "nonce_invalido"
    if not isinstance(claims.get("sub"), str) or not isinstance(claims.get("email"), str):
        return None, "claims_incompletos"
    if claims.get("email_verified") is not True:
        return None, "email_nao_verificado"
    return dict(claims), None


@router.post("/login", response_model=UsuarioRead)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> Usuario:
    key = f"login:{normalize_email(str(payload.email))}"
    origin = request.client.host if request.client else "unknown"
    _check_rate_limit(db, key, "Muitas tentativas. Tente novamente mais tarde.", origin)
    user = db.scalar(select(Usuario).where(Usuario.email == normalize_email(str(payload.email))))
    if user is None or not user.ativo or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos.")
    if not user.email_verificado:
        raise HTTPException(status_code=403, detail="Confirme seu e-mail antes de entrar.")
    _clear_rate_limit(db, key)
    _, raw_session, raw_csrf = create_session(db, user)
    response.set_cookie(settings.session_cookie_name, raw_session, httponly=True, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    response.set_cookie(settings.csrf_cookie_name, raw_csrf, httponly=False, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    return user


@router.post("/register", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)) -> Usuario:
    key = f"register:{normalize_email(str(payload.email))}"
    origin = request.client.host if request.client else "unknown"
    _check_rate_limit(db, key, "Muitas tentativas. Tente novamente mais tarde.", origin)
    if payload.senha != payload.confirmar_senha:
        raise HTTPException(status_code=422, detail="As senhas não coincidem.")
    if not any(char.isupper() for char in payload.senha) or not any(char.islower() for char in payload.senha) or not any(char.isdigit() for char in payload.senha):
        raise HTTPException(status_code=422, detail="A senha deve ter ao menos 10 caracteres, incluindo maiúscula, minúscula e número.")
    email = normalize_email(str(payload.email))
    if db.scalar(select(Usuario).where(Usuario.email == email)):
        raise HTTPException(status_code=409, detail="Já existe uma conta com este e-mail.")
    user = Usuario(nome=payload.nome, email=email, senha_hash=password_hasher.hash(payload.senha), ativo=True, email_verificado=False)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Já existe uma conta com este e-mail.") from exc
    db.refresh(user)
    raw_token = create_one_time_token(db, user, "confirmacao_email", 24)
    db.commit()
    try:
        send_email(user.email, "Confirme seu e-mail - Projeto Gestão", confirmation_body(f"{settings.app_base_url}/confirmar-email#token={quote(raw_token)}"))
    except EmailDeliveryError:
        raise HTTPException(status_code=503, detail="Não foi possível enviar o e-mail de confirmação. Tente novamente mais tarde.") from None
    _clear_rate_limit(db, key)
    return user


def _verify_email(token: str, db: Session) -> dict[str, str]:
    item = db.scalar(select(TokenAutenticacao).where(TokenAutenticacao.token_hash == hash_token(token), TokenAutenticacao.finalidade == "confirmacao_email").with_for_update())
    now = datetime.now(timezone.utc)
    if item is None:
        raise HTTPException(status_code=400, detail="Este link de confirmação é inválido.")
    if item.usado_em is not None:
        raise HTTPException(status_code=400, detail="Este link de confirmação já foi utilizado.")
    if (item.expira_em.replace(tzinfo=timezone.utc) if item.expira_em.tzinfo is None else item.expira_em) <= now:
        raise HTTPException(status_code=400, detail="Este link de confirmação expirou. Solicite um novo envio.")
    user = db.get(Usuario, item.usuario_id)
    if user is None:
        raise HTTPException(status_code=400, detail="Link de confirmação inválido ou expirado.")
    user.email_verificado = True
    item.usado_em = now
    db.commit()
    return {"message": "E-mail confirmado com sucesso."}


@router.post("/verify-email", response_model=dict[str, str])
def verify_email_post(payload: TokenRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    return _verify_email(payload.token, db)


@router.post("/resend-confirmation", response_model=dict[str, str])
def resend_confirmation(payload: EmailRequest, request: Request, db: Session = Depends(get_db)) -> dict[str, str]:
    key = f"confirm:{normalize_email(str(payload.email))}"
    origin = request.client.host if request.client else "unknown"
    _check_rate_limit(db, key, "Aguarde alguns minutos antes de solicitar novo envio.", origin)
    user = db.scalar(select(Usuario).where(Usuario.email == normalize_email(str(payload.email))))
    if user and not user.email_verificado:
        now = datetime.now(timezone.utc)
        db.query(TokenAutenticacao).filter(TokenAutenticacao.usuario_id == user.id, TokenAutenticacao.finalidade == "confirmacao_email", TokenAutenticacao.usado_em.is_(None)).update({TokenAutenticacao.usado_em: now}, synchronize_session=False)
        raw_token = create_one_time_token(db, user, "confirmacao_email", 24)
        db.commit()
        try:
            send_email(user.email, "Confirme seu e-mail - Projeto Gestão", confirmation_body(f"{settings.app_base_url}/confirmar-email#token={quote(raw_token)}"))
        except EmailDeliveryError:
            raise HTTPException(status_code=503, detail="Não foi possível enviar o e-mail de confirmação. Tente novamente mais tarde.") from None
    return {"message": "Se houver uma conta pendente para este e-mail, enviaremos uma nova confirmação."}


@router.post("/forgot-password", response_model=dict[str, str])
def forgot_password(payload: EmailRequest, request: Request, db: Session = Depends(get_db)) -> dict[str, str]:
    key = f"forgot:{normalize_email(str(payload.email))}"
    origin = request.client.host if request.client else "unknown"
    _check_rate_limit(db, key, "Aguarde alguns minutos antes de tentar novamente.", origin)
    user = db.scalar(select(Usuario).where(Usuario.email == normalize_email(str(payload.email))))
    if user:
        raw_token = create_one_time_token(db, user, "recuperacao_senha", 1)
        db.commit()
        try:
            send_email(user.email, "Recuperação de senha - Projeto Gestão", recovery_body(f"{settings.app_base_url}/redefinir-senha#token={quote(raw_token)}"))
        except EmailDeliveryError:
            raise HTTPException(status_code=503, detail="Não foi possível processar a recuperação agora. Tente novamente mais tarde.") from None
    return {"message": "Se houver uma conta para este e-mail, enviaremos instruções de recuperação."}


@router.post("/reset-password", response_model=dict[str, str])
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    if payload.senha != payload.confirmar_senha:
        raise HTTPException(status_code=422, detail="As senhas não coincidem.")
    if not any(char.isupper() for char in payload.senha) or not any(char.islower() for char in payload.senha) or not any(char.isdigit() for char in payload.senha):
        raise HTTPException(status_code=422, detail="A senha deve ter ao menos 10 caracteres, incluindo maiúscula, minúscula e número.")
    item = db.scalar(select(TokenAutenticacao).where(
        TokenAutenticacao.token_hash == hash_token(payload.token),
        TokenAutenticacao.finalidade == "recuperacao_senha",
    ).with_for_update())
    now = datetime.now(timezone.utc)
    if item is None or item.usado_em is not None or (item.expira_em.replace(tzinfo=timezone.utc) if item.expira_em.tzinfo is None else item.expira_em) <= now:
        raise HTTPException(status_code=400, detail="Link de recuperação inválido ou expirado.")
    user = db.get(Usuario, item.usuario_id)
    if user is None:
        raise HTTPException(status_code=400, detail="Link de recuperação inválido ou expirado.")
    user.senha_hash = password_hasher.hash(payload.senha)
    item.usado_em = now
    db.query(TokenAutenticacao).filter(
        TokenAutenticacao.usuario_id == user.id,
        TokenAutenticacao.finalidade == "recuperacao_senha",
        TokenAutenticacao.id != item.id,
        TokenAutenticacao.usado_em.is_(None),
    ).update({TokenAutenticacao.usado_em: now}, synchronize_session=False)
    db.query(Sessao).filter(Sessao.usuario_id == user.id, Sessao.revogada_em.is_(None)).update({Sessao.revogada_em: now}, synchronize_session=False)
    db.commit()
    return {"message": "Senha redefinida com sucesso. Entre novamente."}


@router.get("/google")
def google_login_real(request: Request, db: Session = Depends(get_db)) -> Response:
    if not settings.google_client_id or not settings.google_client_secret:
        return _google_redirect("not_configured")
    now = datetime.now(timezone.utc)
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    db.query(GoogleOAuthState).filter(GoogleOAuthState.expira_em < now).delete(synchronize_session=False)
    db.add(GoogleOAuthState(state_hash=hash_token(state), nonce_hash=hash_token(nonce), code_verifier=verifier,
                            expira_em=now + timedelta(minutes=10)))
    db.commit()
    params = urlencode({"client_id": settings.google_client_id, "redirect_uri": settings.google_redirect_uri,
                        "response_type": "code", "scope": "openid email profile", "state": state,
                        "nonce": nonce, "code_challenge": _pkce_challenge(verifier), "code_challenge_method": "S256"})
    response = RedirectResponse(f"{settings.google_authorization_endpoint}?{params}", status_code=307)
    _set_oauth_browser_cookie(response, state)
    return response


@router.post("/google/link/start", response_model=dict[str, str])
def start_google_link(request: Request, response: Response, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> dict[str, str]:
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(status_code=503, detail="Login com Google não está configurado neste ambiente.")
    session, _ = current_session(request, db)
    url = _google_authorization_url(db, user.id, session.id)
    state = url.split("state=", 1)[1].split("&", 1)[0]
    _set_oauth_browser_cookie(response, state)
    return {"url": url}


@router.get("/google/callback")
def google_callback_real(request: Request, db: Session = Depends(get_db)) -> Response:
    state_value = request.query_params.get("state")
    if not state_value:
        return _google_redirect("invalid_callback")
    browser_state = request.cookies.get("gestao_oauth_state")
    if not browser_state or not secrets.compare_digest(browser_state, state_value):
        return _google_redirect("invalid_state")
    item = db.scalar(select(GoogleOAuthState).where(GoogleOAuthState.state_hash == hash_token(state_value)).with_for_update())
    now = datetime.now(timezone.utc)
    expires = item.expira_em.replace(tzinfo=timezone.utc) if item and item.expira_em.tzinfo is None else (item.expira_em if item else now)
    if item is None or item.usado_em is not None or expires <= now:
        return _google_redirect("invalid_state")
    if item.usuario_id is not None:
        try:
            original_session, original_user = current_session(request, db)
        except HTTPException:
            return _google_redirect("session_expired")
        if (original_session.usuario_id != item.usuario_id or original_user.id != item.usuario_id
                or original_session.id != item.sessao_id or not original_user.ativo):
            return _google_redirect("session_expired")
    item.usado_em = now
    db.commit()
    provider_error = request.query_params.get("error")
    if provider_error:
        return _google_redirect("cancelled" if provider_error == "access_denied" else "provider_error")
    code = request.query_params.get("code")
    if not code:
        return _google_redirect("invalid_callback")
    try:
        with httpx.Client(timeout=10.0) as http:
            token_response = http.post(settings.google_token_endpoint, data={
                "code": code, "client_id": settings.google_client_id, "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri, "grant_type": "authorization_code",
                "code_verifier": item.code_verifier,
            })
            if token_response.status_code != 200:
                return _google_redirect("token_exchange_failed")
            id_token = token_response.json().get("id_token")
            if not isinstance(id_token, str):
                return _google_redirect("token_invalido")
            jwks_response = http.get(settings.google_jwks_uri)
            if jwks_response.status_code != 200:
                return _google_redirect("provider_unavailable")
            claims, validation_error = _validate_google_token(id_token, jwks_response.json(), item.nonce_hash)
            if validation_error:
                return _google_redirect(validation_error)
    except (httpx.HTTPError, ValueError, KeyError):
        return _google_redirect("provider_unavailable")
    assert claims is not None
    google_sub = claims["sub"]
    email = normalize_email(claims["email"])
    linked_user = db.scalar(select(Usuario).where(Usuario.google_sub == google_sub))
    if item.usuario_id is not None:
        try:
            original_session, owner = current_session(request, db)
        except HTTPException:
            return _google_redirect("session_expired")
        if (owner.id != item.usuario_id or original_session.usuario_id != item.usuario_id
                or original_session.id != item.sessao_id or not owner.ativo):
            return _google_redirect("session_expired")
        if linked_user is not None and linked_user.id != owner.id:
            return _google_redirect("google_already_linked")
        if owner.google_sub is not None and owner.google_sub != google_sub:
            return _google_redirect("account_has_other_google")
        owner.google_sub = google_sub
        db.commit()
        return RedirectResponse(f"{settings.app_base_url}/?google_link=success", status_code=303)
    user = linked_user
    if user is None:
        if db.scalar(select(Usuario).where(Usuario.email == email)):
            return _google_redirect("account_conflict")
        name = claims.get("name") or email.split("@", 1)[0]
        user = Usuario(nome=str(name)[:160], email=email, senha_hash=password_hasher.hash(secrets.token_urlsafe(32)),
                       ativo=True, email_verificado=True, google_sub=google_sub)
        db.add(user)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return _google_redirect("account_conflict")
        db.refresh(user)
    if not user.ativo:
        return _google_redirect("account_disabled")
    _, raw_session, raw_csrf = create_session(db, user)
    redirect = RedirectResponse(f"{settings.app_base_url}/?oauth=success", status_code=303)
    redirect.set_cookie(settings.session_cookie_name, raw_session, httponly=True, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    redirect.set_cookie(settings.csrf_cookie_name, raw_csrf, httponly=False, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    return redirect


@router.get("/google/legacy-callback", status_code=status.HTTP_410_GONE)
def google_callback_legacy_disabled() -> Response:
    """Endpoint legado desativado para não manter um segundo callback OAuth."""
    return Response(status_code=status.HTTP_410_GONE)


@router.get("/google-legacy-placeholder")
def google_login() -> dict[str, str]:
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(status_code=503, detail="Login com Google não está configurado neste ambiente.")
    raise HTTPException(status_code=501, detail="Fluxo Google aguardando configuração do provedor OAuth.")


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: Session = Depends(get_db), _user: Usuario = Depends(require_csrf)) -> Response:
    try:
        session, _ = current_session(request, db)
        session.revogada_em = datetime.now(timezone.utc)
        db.commit()
    except HTTPException:
        pass
    response.delete_cookie(settings.session_cookie_name, path="/")
    response.delete_cookie(settings.csrf_cookie_name, path="/")
    response.status_code = 204
    return response


@router.get("/me", response_model=UsuarioRead)
def me(user: Usuario = Depends(get_current_user)) -> Usuario:
    return user


@router.get("/account", response_model=MinhaContaRead)
def account(user: Usuario = Depends(get_current_user)) -> MinhaContaRead:
    return MinhaContaRead(nome=user.nome, email=user.email, google_vinculado=user.google_sub is not None)
