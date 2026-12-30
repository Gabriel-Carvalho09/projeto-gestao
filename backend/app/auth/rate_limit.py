"""Rate limiting persistido e seguro para concorrência entre instâncias."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.models import RateLimitBucket
from app.auth.security import hash_token


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def consume(db: Session, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
    """Incrementa um bucket; retry cobre duas instâncias criando a mesma linha."""
    for _ in range(3):
        now = datetime.now(timezone.utc)
        expires = now + timedelta(seconds=window_seconds)
        try:
            # Limpeza oportunística impede acúmulo ilimitado de chaves expiradas.
            db.execute(delete(RateLimitBucket).where(RateLimitBucket.expira_em <= now))
            bucket = db.scalar(
                select(RateLimitBucket)
                .where(RateLimitBucket.chave_hash == hash_token(key))
                .with_for_update()
            )
            if bucket is None or _utc(bucket.expira_em) <= now:
                if bucket is not None:
                    db.delete(bucket)
                    db.flush()
                bucket = RateLimitBucket(chave_hash=hash_token(key), contador=0,
                                         janela_inicia_em=now, expira_em=expires)
                db.add(bucket)
                db.flush()
            retry_after = max(1, int((_utc(bucket.expira_em) - now).total_seconds()))
            if bucket.contador >= limit:
                db.rollback()
                return False, retry_after
            bucket.contador += 1
            db.commit()
            return True, retry_after
        except IntegrityError:
            db.rollback()
    raise RuntimeError("Não foi possível atualizar o bucket após concorrência.")


def clear_account(db: Session, key: str) -> None:
    """Limpa somente a conta após sucesso; o bucket global da origem permanece."""
    db.execute(delete(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token(key)))
    db.commit()


def purge_expired(db: Session) -> None:
    db.execute(delete(RateLimitBucket).where(RateLimitBucket.expira_em <= datetime.now(timezone.utc)))
    db.commit()
