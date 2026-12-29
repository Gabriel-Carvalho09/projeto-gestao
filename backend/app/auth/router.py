from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.email import EmailDeliveryError, confirmation_body, recovery_body, send_email
from app.auth.models import Sessao, TokenAutenticacao, Usuario
from app.auth.schemas import EmailRequest, LoginRequest, RegisterRequest, ResetPasswordRequest, TokenRequest, UsuarioRead
from app.auth.security import create_one_time_token, create_session, current_session, get_current_user, hash_token, normalize_email, password_hasher, require_csrf, verify_password
from app.config import settings
from app.db import get_db

router = APIRouter(prefix="/auth", tags=["autenticação"])
_attempts: dict[str, list[float]] = {}


def _limited(key: str) -> bool:
    now = datetime.now(timezone.utc).timestamp()
    values = [v for v in _attempts.get(key, []) if now - v < settings.login_rate_limit_window_seconds]
    _attempts[key] = values
    return len(values) >= settings.login_rate_limit_attempts


def _rate_limit_error(key: str, message: str) -> HTTPException:
    now = datetime.now(timezone.utc).timestamp()
    values = _attempts.get(key, [])
    retry_after = max(1, int(settings.login_rate_limit_window_seconds - (now - min(values)))) if values else settings.login_rate_limit_window_seconds
    return HTTPException(status_code=429, detail=message, headers={"Retry-After": str(retry_after)})


@router.post("/login", response_model=UsuarioRead)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> Usuario:
    key = f"{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise _rate_limit_error(key, "Muitas tentativas. Tente novamente mais tarde.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
    user = db.scalar(select(Usuario).where(Usuario.email == normalize_email(str(payload.email))))
    if user is None or not user.ativo or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos.")
    if not user.email_verificado:
        raise HTTPException(status_code=403, detail="Confirme seu e-mail antes de entrar.")
    _attempts.pop(key, None)
    _, raw_session, raw_csrf = create_session(db, user)
    response.set_cookie(settings.session_cookie_name, raw_session, httponly=True, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    response.set_cookie(settings.csrf_cookie_name, raw_csrf, httponly=False, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    return user


@router.post("/register", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)) -> Usuario:
    key = f"register:{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise _rate_limit_error(key, "Muitas tentativas. Tente novamente mais tarde.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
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
    _attempts.pop(key, None)
    return user


@router.get("/verify-email", response_model=dict[str, str])
def verify_email(token: str, db: Session = Depends(get_db)) -> dict[str, str]:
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
    return verify_email(payload.token, db)


@router.post("/resend-confirmation", response_model=dict[str, str])
def resend_confirmation(payload: EmailRequest, request: Request, db: Session = Depends(get_db)) -> dict[str, str]:
    key = f"confirm:{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise _rate_limit_error(key, "Aguarde alguns minutos antes de solicitar novo envio.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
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
    key = f"forgot:{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise _rate_limit_error(key, "Aguarde alguns minutos antes de tentar novamente.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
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
    item = db.scalar(select(TokenAutenticacao).where(TokenAutenticacao.token_hash == hash_token(payload.token), TokenAutenticacao.finalidade == "recuperacao_senha"))
    now = datetime.now(timezone.utc)
    if item is None or item.usado_em is not None or (item.expira_em.replace(tzinfo=timezone.utc) if item.expira_em.tzinfo is None else item.expira_em) <= now:
        raise HTTPException(status_code=400, detail="Link de recuperação inválido ou expirado.")
    user = db.get(Usuario, item.usuario_id)
    if user is None:
        raise HTTPException(status_code=400, detail="Link de recuperação inválido ou expirado.")
    user.senha_hash = password_hasher.hash(payload.senha)
    item.usado_em = now
    db.query(Sessao).filter(Sessao.usuario_id == user.id, Sessao.revogada_em.is_(None)).update({Sessao.revogada_em: now})
    db.commit()
    return {"message": "Senha redefinida com sucesso. Entre novamente."}


@router.get("/google")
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
