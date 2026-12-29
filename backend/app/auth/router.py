from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.models import Sessao, Usuario
from app.auth.schemas import LoginRequest, RegisterRequest, UsuarioRead
from app.auth.security import create_session, current_session, get_current_user, hash_token, normalize_email, password_hasher, require_csrf, verify_password
from app.config import settings
from app.db import get_db

router = APIRouter(prefix="/auth", tags=["autenticação"])
_attempts: dict[str, list[float]] = {}


def _limited(key: str) -> bool:
    now = datetime.now(timezone.utc).timestamp()
    values = [v for v in _attempts.get(key, []) if now - v < settings.login_rate_limit_window_seconds]
    _attempts[key] = values
    return len(values) >= settings.login_rate_limit_attempts


@router.post("/login", response_model=UsuarioRead)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> Usuario:
    key = f"{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise HTTPException(status_code=429, detail="Tente novamente mais tarde.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
    user = db.scalar(select(Usuario).where(Usuario.email == normalize_email(str(payload.email))))
    if user is None or not user.ativo or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos.")
    _attempts.pop(key, None)
    _, raw_session, raw_csrf = create_session(db, user)
    response.set_cookie(settings.session_cookie_name, raw_session, httponly=True, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    response.set_cookie(settings.csrf_cookie_name, raw_csrf, httponly=False, secure=settings.cookie_secure, samesite="lax", max_age=settings.session_expire_hours * 3600, path="/")
    return user


@router.post("/register", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)) -> Usuario:
    key = f"register:{request.client.host if request.client else 'unknown'}:{normalize_email(str(payload.email))}"
    if _limited(key):
        raise HTTPException(status_code=429, detail="Tente novamente mais tarde.")
    _attempts.setdefault(key, []).append(datetime.now(timezone.utc).timestamp())
    if payload.senha != payload.confirmar_senha:
        raise HTTPException(status_code=422, detail="As senhas não coincidem.")
    if not any(char.isupper() for char in payload.senha) or not any(char.islower() for char in payload.senha) or not any(char.isdigit() for char in payload.senha):
        raise HTTPException(status_code=422, detail="A senha deve ter ao menos 10 caracteres, incluindo maiúscula, minúscula e número.")
    email = normalize_email(str(payload.email))
    if db.scalar(select(Usuario).where(Usuario.email == email)):
        raise HTTPException(status_code=409, detail="Já existe uma conta com este e-mail.")
    user = Usuario(nome=payload.nome, email=email, senha_hash=password_hasher.hash(payload.senha), ativo=True)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Já existe uma conta com este e-mail.") from exc
    db.refresh(user)
    _attempts.pop(key, None)
    return user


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
