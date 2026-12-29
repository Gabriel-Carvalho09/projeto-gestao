import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import Session

from app.db import Base, get_db
from app.main import app
from app.clientes import models  # noqa: F401
from app.vendas import models as vendas_models  # noqa: F401
from app.financeiro import models as financeiro_models  # noqa: F401
from app.auth import models as auth_models  # noqa: F401
from app.auth.security import password_hasher
from app.auth import router as auth_router


@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        auth_router._attempts.clear()
        with Session(engine) as session:
            session.add(auth_models.Usuario(nome="Consultora de teste", email="teste@example.com", senha_hash=password_hasher.hash("senha-segura"), ativo=True, email_verificado=True))
            session.commit()
        login = test_client.post("/auth/login", json={"email": "teste@example.com", "senha": "senha-segura"})
        assert login.status_code == 200
        test_client.headers.update({"X-CSRF-Token": test_client.cookies.get("gestao_csrf")})
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()
