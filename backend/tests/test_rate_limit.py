import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth.models import RateLimitBucket
from app.auth.rate_limit import clear_account, consume
from app.auth.security import hash_token


def test_limpar_conta_nao_remove_bucket_da_origem():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    RateLimitBucket.__table__.create(engine)
    now = datetime.now(timezone.utc)
    with Session(engine) as db:
        db.add_all([
            RateLimitBucket(chave_hash=hash_token("login:user@example.com"), contador=1,
                            janela_inicia_em=now, expira_em=now.replace(year=now.year + 1)),
            RateLimitBucket(chave_hash=hash_token("origin:127.0.0.1"), contador=3,
                            janela_inicia_em=now, expira_em=now.replace(year=now.year + 1)),
        ])
        db.commit()
        clear_account(db, "login:user@example.com")
        assert db.scalar(select(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token("login:user@example.com"))) is None
        assert db.scalar(select(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token("origin:127.0.0.1"))) is not None
    engine.dispose()


@pytest.mark.skipif(not os.getenv("RATE_LIMIT_TEST_DATABASE_URL"), reason="requer PostgreSQL descartável")
def test_criacao_concorrente_de_bucket_no_postgresql():
    engine = create_engine(os.environ["RATE_LIMIT_TEST_DATABASE_URL"], pool_size=8, max_overflow=2)
    RateLimitBucket.__table__.create(engine, checkfirst=True)
    with Session(engine) as db:
        db.execute(delete(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token("concurrent-key")))
        db.commit()

    def worker():
        with Session(engine) as db:
            return consume(db, "concurrent-key", 20, 300)[0]

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: worker(), range(8)))
    assert all(results)
    with Session(engine) as db:
        bucket = db.scalar(select(RateLimitBucket).where(RateLimitBucket.chave_hash == hash_token("concurrent-key")))
        assert bucket is not None and bucket.contador == 8
    engine.dispose()
