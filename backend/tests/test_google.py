from urllib.parse import parse_qs, urlparse

from app.auth import router as auth_router
from app.config import settings


def configure_google(monkeypatch):
    monkeypatch.setattr(settings, "google_client_id", "client-id")
    monkeypatch.setattr(settings, "google_client_secret", "client-secret")
    monkeypatch.setattr(settings, "google_redirect_uri", "http://localhost:8000/auth/google/callback")


def test_google_inicio_gera_redirect_com_state_nonce_e_pkce(client, monkeypatch):
    configure_google(monkeypatch)
    response = client.get("/auth/google", follow_redirects=False)
    assert response.status_code == 307
    query = parse_qs(urlparse(response.headers["location"]).query)
    assert query["client_id"] == ["client-id"]
    assert query["code_challenge_method"] == ["S256"]
    assert len(query["state"][0]) > 20
    assert len(query["nonce"][0]) > 20


def test_google_sem_configuracao_redireciona_com_mensagem_segura(client, monkeypatch):
    monkeypatch.setattr(settings, "google_client_id", None)
    monkeypatch.setattr(settings, "google_client_secret", None)
    response = client.get("/auth/google", follow_redirects=False)
    assert response.status_code == 303
    assert "oauth_error=not_configured" in response.headers["location"]


def test_google_callback_valido_cria_usuario_e_sessao(client, monkeypatch):
    configure_google(monkeypatch)
    start = client.get("/auth/google", follow_redirects=False)
    query = parse_qs(urlparse(start.headers["location"]).query)
    state = query["state"][0]

    class FakeResponse:
        status_code = 200
        def json(self):
            return {"id_token": "fake-id-token"}

    class FakeClient:
        def __init__(self, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def post(self, *args, **kwargs): return FakeResponse()
        def get(self, *args, **kwargs): return FakeResponse()

    class FakeJWT:
        def __init__(self, algorithms): pass
        def decode(self, token, jwks):
            class Claims(dict):
                def validate(self, **kwargs): pass
            return Claims({"iss": "https://accounts.google.com", "aud": "client-id", "sub": "google-123",
                    "email": "google@example.com", "email_verified": True, "name": "Google Consultora",
                    "nonce": query["nonce"][0], "exp": 9999999999})

    monkeypatch.setattr(auth_router.httpx, "Client", FakeClient)
    monkeypatch.setattr(auth_router, "JsonWebToken", FakeJWT)
    response = client.get(f"/auth/google/callback?code=code-1&state={state}", follow_redirects=False)
    assert response.status_code == 303
    assert "oauth=success" in response.headers["location"]
    assert client.get("/auth/me").json()["email"] == "google@example.com"


def test_google_state_invalido_e_callback_reutilizado(client, monkeypatch):
    configure_google(monkeypatch)
    invalid = client.get("/auth/google/callback?code=code&state=invalid", follow_redirects=False)
    assert "invalid_state" in invalid.headers["location"]
    start = client.get("/auth/google", follow_redirects=False)
    state = parse_qs(urlparse(start.headers["location"]).query)["state"][0]
    first = client.get(f"/auth/google/callback?error=access_denied&state={state}", follow_redirects=False)
    assert "cancelled" in first.headers["location"]
    reused = client.get(f"/auth/google/callback?error=access_denied&state={state}", follow_redirects=False)
    assert "invalid_state" in reused.headers["location"]


def test_google_callback_exige_o_mesmo_navegador(client, monkeypatch):
    configure_google(monkeypatch)
    start = client.get("/auth/google", follow_redirects=False)
    state = parse_qs(urlparse(start.headers["location"]).query)["state"][0]
    client.cookies.pop("gestao_oauth_state", None)
    response = client.get(f"/auth/google/callback?code=code&state={state}", follow_redirects=False)
    assert "invalid_state" in response.headers["location"]


def test_google_link_exige_sessao_original_ainda_valida(client, monkeypatch):
    configure_google(monkeypatch)
    started = client.post("/auth/google/link/start")
    assert started.status_code == 200
    state = parse_qs(urlparse(started.json()["url"]).query)["state"][0]
    client.post("/auth/logout")
    response = client.get(f"/auth/google/callback?error=access_denied&state={state}", follow_redirects=False)
    assert "session_expired" in response.headers["location"]


def test_google_link_rejeita_login_novo_na_mesma_conta(client, monkeypatch):
    configure_google(monkeypatch)
    started = client.post("/auth/google/link/start")
    state = parse_qs(urlparse(started.json()["url"]).query)["state"][0]
    client.post("/auth/logout")
    assert client.post("/auth/login", json={"email": "teste@example.com", "senha": "senha-segura"}).status_code == 200
    response = client.get(f"/auth/google/callback?error=access_denied&state={state}", follow_redirects=False)
    assert "session_expired" in response.headers["location"]


def test_email_google_ja_cadastrado_com_senha_nao_vincula_automaticamente(client, monkeypatch):
    configure_google(monkeypatch)
    monkeypatch.setattr(auth_router, "_validate_google_token", lambda *args: ({
        "iss": "https://accounts.google.com", "aud": "client-id", "sub": "new-google-sub",
        "email": "teste@example.com", "email_verified": True, "name": "Outra identidade",
    }, None))
    class FakeResponse:
        status_code = 200
        def json(self): return {"id_token": "fake"}
    class FakeClient:
        def __init__(self, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def post(self, *args, **kwargs): return FakeResponse()
        def get(self, *args, **kwargs): return FakeResponse()
    monkeypatch.setattr(auth_router.httpx, "Client", FakeClient)
    start = client.get("/auth/google", follow_redirects=False)
    state = parse_qs(urlparse(start.headers["location"]).query)["state"][0]
    response = client.get(f"/auth/google/callback?code=code&state={state}", follow_redirects=False)
    assert "account_conflict" in response.headers["location"]
    assert client.get("/auth/account").json()["google_vinculado"] is False


def test_vinculacao_google_autenticada_preserva_conta_e_permite_login(client, monkeypatch):
    configure_google(monkeypatch)
    monkeypatch.setattr(auth_router, "_validate_google_token", lambda *args: ({
        "iss": "https://accounts.google.com", "aud": "client-id", "sub": "linked-google-sub",
        "email": "google-linked@example.com", "email_verified": True, "name": "Google Vinculado",
    }, None))

    class FakeResponse:
        status_code = 200
        def json(self): return {"id_token": "fake"}

    class FakeClient:
        def __init__(self, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def post(self, *args, **kwargs): return FakeResponse()
        def get(self, *args, **kwargs): return FakeResponse()

    monkeypatch.setattr(auth_router.httpx, "Client", FakeClient)
    started = client.post("/auth/google/link/start")
    assert started.status_code == 200
    query = parse_qs(urlparse(started.json()["url"]).query)
    callback = client.get(f"/auth/google/callback?code=code&state={query['state'][0]}", follow_redirects=False)
    assert "google_link=success" in callback.headers["location"]
    assert client.get("/auth/account").json()["google_vinculado"] is True
    client.post("/auth/logout")
    assert client.post("/auth/login", json={"email": "teste@example.com", "senha": "senha-segura"}).status_code == 200
