"""Rate limiting persistido: funciona entre processos/instâncias que compartilham o banco."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth.models import RateLimitBucket
from app.auth.security import hash_token


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def consume(db: Session, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(seconds=window_seconds)
    # A limpeza oportunística impede que chaves abandonadas acumulem indefinidamente.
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
    if bucket.contador >= limit:
        return False, max(1, int((_utc(bucket.expira_em) - now).total_seconds()))
    bucket.contador += 1
    db.commit()
    return True, max(1, int((_utc(bucket.expira_em) - now).total_seconds()))


def clear(db: Session, key: str) -> None:
    db.execute(delete(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token(key)))
    db.commit()


def purge_expired(db: Session) -> None:
    db.execute(delete(RateLimitBucket).where(RateLimitBucket.expira_em <= datetime.now(timezone.utc)))
    db.commit()
