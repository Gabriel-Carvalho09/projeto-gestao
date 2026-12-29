def test_acesso_sem_autenticacao_e_login_invalido(client):
    client.cookies.clear()
    assert client.get("/auth/me").status_code == 401
    response = client.post("/auth/login", json={"email": "nao-existe@example.com", "senha": "senha-errada"})
    assert response.status_code == 401
    assert response.json()["detail"] == "E-mail ou senha inválidos."


def test_csrf_e_logout_invalidam_sessao(client):
    token = client.headers.pop("X-CSRF-Token")
    assert client.post("/clientes", json={"nome": "Sem CSRF", "telefone": "(11) 99999-1111"}).status_code == 403
    client.headers["X-CSRF-Token"] = token
    assert client.post("/auth/logout").status_code == 204
    assert client.get("/auth/me").status_code == 401


def test_limitacao_de_tentativas_de_login(client):
    client.cookies.clear()
    for _ in range(5):
        assert client.post("/auth/login", json={"email": "limite@example.com", "senha": "errada"}).status_code == 401
    assert client.post("/auth/login", json={"email": "limite@example.com", "senha": "errada"}).status_code == 429
