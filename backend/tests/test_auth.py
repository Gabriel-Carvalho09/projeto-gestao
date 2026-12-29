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


def test_criar_conta_valida_e_fazer_login(client):
    client.cookies.clear()
    response = client.post("/auth/register", json={"nome": "Ana Consultora", "email": "ana@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    assert response.status_code == 201
    assert "senha_hash" not in response.json()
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


def test_contas_novas_comecam_sem_dados_da_conta_anterior(client):
    criado = client.post("/clientes", json={"nome": "Cliente A", "telefone": "(11) 99999-2222"}).json()
    assert criado["nome"] == "Cliente A"
    client.post("/auth/register", json={"nome": "Consultora B", "email": "b@example.com", "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1"})
    assert client.post("/auth/login", json={"email": "b@example.com", "senha": "SenhaSegura1"}).status_code == 200
    assert client.get("/clientes").json() == []
    assert client.get(f"/clientes/{criado['id']}").status_code == 404
