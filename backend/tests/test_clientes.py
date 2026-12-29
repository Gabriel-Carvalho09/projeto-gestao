def dados(nome="Maria da Silva", telefone="(11) 99999-1234"):
    return {"nome": nome, "telefone": telefone, "observacoes": "Cliente de teste"}


def test_cadastrar_cliente(client):
    response = client.post("/clientes", json={**dados(), "data_nascimento": "1990-05-20"})
    assert response.status_code == 201
    assert response.json()["telefone"] == "+5511999991234"
    assert response.json()["nome"] == "Maria da Silva"
    assert response.json()["data_nascimento"] == "1990-05-20"


def test_cadastrar_cliente_sem_data_de_nascimento(client):
    response = client.post("/clientes", json=dados())
    assert response.status_code == 201
    assert response.json()["data_nascimento"] is None


def test_editar_e_remover_data_de_nascimento(client):
    criado = client.post("/clientes", json={**dados(), "data_nascimento": "1990-05-20"}).json()
    atualizado = client.patch(f"/clientes/{criado['id']}", json={"data_nascimento": "1988-01-10"})
    assert atualizado.status_code == 200
    assert atualizado.json()["data_nascimento"] == "1988-01-10"
    removido = client.patch(f"/clientes/{criado['id']}", json={"data_nascimento": None})
    assert removido.status_code == 200
    assert removido.json()["data_nascimento"] is None


def test_rejeitar_data_de_nascimento_futura(client):
    assert client.post("/clientes", json={**dados(), "data_nascimento": "2999-01-01"}).status_code == 422


def test_listar_clientes(client):
    client.post("/clientes", json=dados())
    response = client.get("/clientes")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_consultar_cliente_por_id(client):
    criado = client.post("/clientes", json=dados()).json()
    response = client.get(f"/clientes/{criado['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == criado["id"]


def test_editar_cliente(client):
    criado = client.post("/clientes", json=dados()).json()
    response = client.patch(f"/clientes/{criado['id']}", json={"nome": "Maria Souza"})
    assert response.status_code == 200
    assert response.json()["nome"] == "Maria Souza"


def test_buscar_por_nome_e_telefone(client):
    client.post("/clientes", json=dados())
    assert len(client.get("/clientes", params={"busca": "Maria"}).json()) == 1
    assert len(client.get("/clientes", params={"busca": "999991234"}).json()) == 1


def test_rejeitar_telefone_duplicado(client):
    client.post("/clientes", json=dados())
    response = client.post("/clientes", json=dados(nome="Outra Pessoa"))
    assert response.status_code == 409
    assert "telefone" in response.json()["detail"]


def test_rejeitar_dados_invalidos(client):
    response = client.post("/clientes", json=dados(nome="A", telefone="123"))
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert response.json()["detail"][0]["loc"][-1] in {"nome", "telefone"}


def test_consultar_cliente_inexistente(client):
    response = client.get("/clientes/999")
    assert response.status_code == 404
