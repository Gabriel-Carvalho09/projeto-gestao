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
    # O login válido do fixture já consumiu uma unidade do bucket global da origem.
    for _ in range(4):
        assert client.post("/auth/login", json={"email": "limite@example.com", "senha": "errada"}).status_code == 401
    response = client.post("/auth/login", json={"email": "limite@example.com", "senha": "errada"})
    assert response.status_code == 429
    assert response.headers["Retry-After"].isdigit()


def test_criar_conta_valida_e_fazer_login(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    client.cookies.clear()
    response = client.post("/auth/register", json={"nome": "Ana Consultora", "email": "ana@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    assert response.status_code == 201
    assert "senha_hash" not in response.json()
    token = sent[0].split("token=", 1)[1].splitlines()[0]
    assert client.get("/auth/verify-email", params={"token": token}).status_code == 405
    assert client.post("/auth/verify-email", json={"token": token}).status_code == 200
    login = client.post("/auth/login", json={"email": "ana@example.com", "senha": "SenhaSegura1"})
    assert login.status_code == 200
    assert login.json()["nome"] == "Ana Consultora"


def test_cadastro_rejeita_duplicado_senha_invalida_e_senhas_diferentes(client):
    duplicate = client.post("/auth/register", json={"nome": "Outra", "email": "teste@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    assert duplicate.status_code == 409
    different = client.post("/auth/register", json={"nome": "Outra", "email": "outra@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura2"})
    assert different.status_code == 422
    weak = client.post("/auth/register", json={"nome": "Outra", "email": "fraca@example.com", "senha": "senhafraca", "confirmar_senha": "senhafraca"})
    assert weak.status_code == 422


def test_contas_novas_comecam_sem_dados_da_conta_anterior(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    criado = client.post("/clientes", json={"nome": "Cliente A", "telefone": "(11) 99999-2222"}).json()
    assert criado["nome"] == "Cliente A"
    client.post("/auth/register", json={"nome": "Consultora B", "email": "b@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    token = sent[0].split("token=", 1)[1].splitlines()[0]
    client.post("/auth/verify-email", json={"token": token})
    assert client.post("/auth/login", json={"email": "b@example.com", "senha": "SenhaSegura1"}).status_code == 200
    assert client.get("/clientes").json() == []
    assert client.get(f"/clientes/{criado['id']}").status_code == 404


def test_conta_nao_verificada_nao_entra_e_token_e_de_uso_unico(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    client.cookies.clear()
    client.post("/auth/register", json={"nome": "Pendente", "email": "pendente@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    assert client.post("/auth/login", json={"email": "pendente@example.com", "senha": "SenhaSegura1"}).status_code == 403
    token = sent[0].split("token=", 1)[1].splitlines()[0]
    assert client.post("/auth/verify-email", json={"token": token}).status_code == 200
    reused = client.post("/auth/verify-email", json={"token": token})
    assert reused.status_code == 400
    assert "já foi utilizado" in reused.json()["detail"]
    assert client.post("/auth/login", json={"email": "pendente@example.com", "senha": "SenhaSegura1"}).status_code == 200


def test_recuperacao_redefine_senha_e_invalida_sessoes(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    response = client.post("/auth/forgot-password", json={"email": "teste@example.com"})
    assert response.status_code == 200
    token = sent[0].split("token=", 1)[1].splitlines()[0]
    assert client.post("/auth/reset-password", json={"token": token, "senha": "NovaSenha1", "confirmar_senha": "NovaSenha1"}).status_code == 200
    assert client.get("/auth/me").status_code == 401
    assert client.post("/auth/reset-password", json={"token": token, "senha": "NovaSenha1", "confirmar_senha": "NovaSenha1"}).status_code == 400


def test_redefinicao_invalida_tokens_de_recuperacao_anteriores(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    client.post("/auth/forgot-password", json={"email": "teste@example.com"})
    antigo = sent[0].split("token=", 1)[1].splitlines()[0]
    client.post("/auth/forgot-password", json={"email": "teste@example.com"})
    novo = sent[1].split("token=", 1)[1].splitlines()[0]
    assert client.post("/auth/reset-password", json={"token": novo, "senha": "OutraSenha1", "confirmar_senha": "OutraSenha1"}).status_code == 200
    assert client.post("/auth/reset-password", json={"token": antigo, "senha": "OutraSenha1", "confirmar_senha": "OutraSenha1"}).status_code == 400


def test_reenvio_invalida_token_anterior_e_confirma_com_o_novo(client, monkeypatch):
    sent = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: sent.append(body))
    client.cookies.clear()
    client.post("/auth/register", json={"nome": "Reenvio", "email": "reenvio@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    primeiro = sent[0].split("token=", 1)[1].splitlines()[0]
    response = client.post("/auth/resend-confirmation", json={"email": "reenvio@example.com"})
    assert response.status_code == 200
    segundo = sent[1].split("token=", 1)[1].splitlines()[0]
    assert primeiro != segundo
    assert client.post("/auth/verify-email", json={"token": primeiro}).status_code == 400
    assert client.post("/auth/verify-email", json={"token": segundo}).status_code == 200
