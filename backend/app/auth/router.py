from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import Sessao, Usuario
from app.auth.schemas import LoginRequest, UsuarioRead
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
