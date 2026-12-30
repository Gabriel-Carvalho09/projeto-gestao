import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import Sessao, TokenAutenticacao, Usuario
from app.config import settings
from app.db import get_db

password_hasher = PasswordHasher(type=__import__("argon2").Type.ID)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def hash_token(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def create_session(db: Session, user: Usuario) -> tuple[Sessao, str, str]:
    raw_session = secrets.token_urlsafe(48)
    raw_csrf = secrets.token_urlsafe(32)
    session = Sessao(usuario_id=user.id, token_hash=hash_token(raw_session), csrf_token_hash=hash_token(raw_csrf),
                     expira_em=datetime.now(timezone.utc) + timedelta(hours=settings.session_expire_hours))
    db.add(session)
    db.commit()
    return session, raw_session, raw_csrf


def create_one_time_token(db: Session, user: Usuario, finalidade: str, hours: int) -> str:
    raw = secrets.token_urlsafe(48)
    db.add(TokenAutenticacao(usuario_id=user.id, finalidade=finalidade, token_hash=hash_token(raw), expira_em=datetime.now(timezone.utc) + timedelta(hours=hours)))
    return raw


def current_session(request: Request, db: Session) -> tuple[Sessao, Usuario]:
    raw = request.cookies.get(settings.session_cookie_name)
    if not raw:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticação necessária.")
    session = db.scalar(select(Sessao).where(Sessao.token_hash == hash_token(raw)))
    now = datetime.now(timezone.utc)
    expires = session.expira_em.replace(tzinfo=timezone.utc) if session and session.expira_em.tzinfo is None else (session.expira_em if session else now)
    if session is None or session.revogada_em is not None or expires <= now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sessão expirada ou inválida.")
    user = db.get(Usuario, session.usuario_id)
    if user is None or not user.ativo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticação necessária.")
    return session, user


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Usuario:
    return current_session(request, db)[1]


def require_csrf(request: Request, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> Usuario:
    session, _ = current_session(request, db)
    supplied = request.headers.get("X-CSRF-Token")
    if not supplied or not secrets.compare_digest(hash_token(supplied), session.csrf_token_hash):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token CSRF inválido.")
    return user
