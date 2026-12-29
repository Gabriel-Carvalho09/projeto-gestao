from datetime import date
from decimal import Decimal


def cliente(client):
    return client.post("/clientes", json={"nome": "Maria da Silva", "telefone": "(11) 99999-1234"}).json()


def venda(cliente_id, **overrides):
    dados = {
        "cliente_id": cliente_id,
        "data_venda": "2026-12-29",
        "desconto_total": "10.00",
        "observacoes": "Entrega no sábado",
        "itens": [
            {"nome_produto": "Hidratante", "marca": "Natura", "quantidade": 2, "custo_unitario": "20.00", "preco_unitario": "35.00"},
            {"nome_produto": "Batom", "marca": "Demillus", "quantidade": 1, "custo_unitario": "12.00", "preco_unitario": "25.00"},
        ],
    }
    dados.update(overrides)
    return dados


def test_criar_venda_com_varios_itens_e_calcular_valores(client):
    criado = cliente(client)
    response = client.post("/vendas", json=venda(criado["id"]))
    assert response.status_code == 201
    body = response.json()
    assert len(body["itens"]) == 2
    assert body["valor_total"] == "85.00"
    assert body["custo_total"] == "52.00"
    assert body["lucro_bruto"] == "33.00"


def test_rejeitar_cliente_inexistente_e_dados_invalidos(client):
    assert client.post("/vendas", json=venda(999)).status_code == 404
    dados = venda(999)
    dados["itens"][0]["quantidade"] = 0
    assert client.post("/vendas", json=dados).status_code == 422


def test_rejeitar_desconto_maior_e_manter_transacao_integra(client):
    criado = cliente(client)
    response = client.post("/vendas", json=venda(criado["id"], desconto_total="1000.00"))
    assert response.status_code == 400
    assert client.get("/vendas").json() == []


def test_consultar_filtrar_e_listar_vendas_do_cliente(client):
    criado = cliente(client)
    client.post("/vendas", json=venda(criado["id"]))
    assert len(client.get("/vendas", params={"cliente_id": criado["id"], "data_inicio": "2026-12-01", "data_fim": "2026-12-31"}).json()) == 1
    assert len(client.get(f"/clientes/{criado['id']}/vendas").json()) == 1
    assert client.get("/vendas/1").status_code == 200
    assert client.get("/vendas/999").status_code == 404
