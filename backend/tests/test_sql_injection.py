from urllib.parse import unquote


def _criar_venda(client, cliente_id):
    response = client.post("/vendas", json={
        "cliente_id": cliente_id,
        "data_venda": "2026-12-01",
        "itens": [{
            "nome_produto": "Produto seguro", "marca": "Natura", "quantidade": 1,
            "custo_unitario": "10.00", "preco_unitario": "20.00",
        }],
    })
    assert response.status_code == 201
    return response.json()


def test_buscas_e_filtros_maliciosos_sao_parametrizados(client):
    criado = client.post("/clientes", json={"nome": "Cliente normal", "telefone": "(11) 98888-1212"})
    assert criado.status_code == 201
    venda = _criar_venda(client, criado.json()["id"])

    injecao = "' OR 'x'='x' --"
    busca = client.get("/clientes", params={"busca": injecao})
    assert busca.status_code == 200
    assert busca.json() == []
    vendas = client.get("/vendas", params={"cliente_id": injecao})
    assert vendas.status_code == 422
    despesas = client.get("/despesas", params={"categoria": injecao})
    assert despesas.status_code == 200
    assert despesas.json() == []
    contas = client.get("/financeiro/contas-a-receber", params={"data_inicio": injecao})
    assert contas.status_code == 422

    # A entrada não alterou a estrutura da consulta nem os dados legítimos.
    assert client.get("/clientes").json()[0]["id"] == criado.json()["id"]
    assert client.get("/vendas").json()[0]["id"] == venda["id"]


def test_identificadores_de_outra_conta_nao_expoem_dados(client, monkeypatch):
    primeiro_cliente = client.post("/clientes", json={"nome": "Conta A", "telefone": "(11) 98888-1313"}).json()
    primeira_venda = _criar_venda(client, primeiro_cliente["id"])

    enviados = []
    monkeypatch.setattr("app.auth.router.send_email", lambda to, subject, body: enviados.append(body))
    assert client.post("/auth/logout").status_code == 204
    cadastro = client.post("/auth/register", json={
        "nome": "Conta B", "email": "conta-b@example.com",
        "senha": "SenhaSegura1", "confirmar_senha": "SenhaSegura1",
    })
    assert cadastro.status_code == 201
    token = unquote(enviados[0].split("token=", 1)[1].splitlines()[0])
    assert client.post("/auth/verify-email", json={"token": token}).status_code == 200
    assert client.post("/auth/login", json={"email": "conta-b@example.com", "senha": "SenhaSegura1"}).status_code == 200
    client.headers["X-CSRF-Token"] = client.cookies.get("gestao_csrf")

    assert client.get(f"/clientes/{primeiro_cliente['id']}").status_code == 404
    assert client.get(f"/vendas/{primeira_venda['id']}").status_code == 404
    assert client.get(f"/vendas/{primeira_venda['id']}/pagamentos").status_code == 200
    assert client.get(f"/vendas/{primeira_venda['id']}/pagamentos").json() == []
    assert all(item["venda_id"] != primeira_venda["id"] for item in client.get("/financeiro/contas-a-receber").json())
