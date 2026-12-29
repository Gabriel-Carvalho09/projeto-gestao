def cliente(client, nome="Cliente Edição", telefone="(11) 96666-1000"):
    return client.post("/clientes", json={"nome": nome, "telefone": telefone}).json()


def venda(client, cliente_id, preco="100.00"):
    return client.post("/vendas", json={"cliente_id": cliente_id, "data_venda": "2026-12-10", "itens": [{"nome_produto": "Perfume", "marca": "Natura", "quantidade": 1, "custo_unitario": "30.00", "preco_unitario": preco}]}).json()


def test_editar_venda_recalcula_e_atualiza_itens(client):
    pessoa = cliente(client)
    sale = venda(client, pessoa["id"])
    response = client.patch(f"/vendas/{sale['id']}", json={"cliente_id": pessoa["id"], "data_venda": "2026-12-11", "desconto_total": "10.00", "itens": [{"nome_produto": "Batom", "marca": "Demillus", "quantidade": 2, "custo_unitario": "10.00", "preco_unitario": "80.00"}]})
    assert response.status_code == 200
    body = response.json()
    assert body["valor_total"] == "150.00"
    assert body["custo_total"] == "20.00"
    assert body["lucro_bruto"] == "130.00"
    assert body["itens"][0]["nome_produto"] == "Batom"


def test_bloquear_edicao_abaixo_do_recebido_e_exclusao_com_pagamento(client):
    pessoa = cliente(client, telefone="(11) 96666-1001")
    sale = venda(client, pessoa["id"])
    client.post(f"/vendas/{sale['id']}/pagamentos", json={"valor_recebido": "60.00", "data_pagamento": "2026-12-10", "forma_pagamento": "pix"})
    update = client.patch(f"/vendas/{sale['id']}", json={"cliente_id": pessoa["id"], "data_venda": "2026-12-10", "itens": [{"nome_produto": "Perfume", "marca": "Natura", "quantidade": 1, "custo_unitario": "30.00", "preco_unitario": "50.00"}]})
    assert update.status_code == 400
    delete = client.delete(f"/vendas/{sale['id']}")
    assert delete.status_code == 409
    assert "estornar" in delete.json()["detail"]


def test_excluir_venda_sem_pagamento_e_cliente_sem_vendas(client):
    pessoa = cliente(client, telefone="(11) 96666-1002")
    sale = venda(client, pessoa["id"])
    assert client.delete(f"/vendas/{sale['id']}").status_code == 204
    assert client.get(f"/vendas/{sale['id']}").status_code == 404
    assert client.delete(f"/clientes/{pessoa['id']}").status_code == 204
    assert client.delete(f"/clientes/{pessoa['id']}").status_code == 404


def test_bloquear_exclusao_de_cliente_com_venda(client):
    pessoa = cliente(client, telefone="(11) 96666-1003")
    venda(client, pessoa["id"])
    response = client.delete(f"/clientes/{pessoa['id']}")
    assert response.status_code == 409
    assert "possui vendas" in response.json()["detail"]


def test_editar_e_excluir_despesa_atualiza_resumo(client):
    criada = client.post("/despesas", json={"descricao": "Frete", "valor": "10.00", "data_despesa": "2026-12-10"}).json()
    editada = client.patch(f"/despesas/{criada['id']}", json={"descricao": "Frete ajustado", "valor": "25.00"})
    assert editada.status_code == 200
    assert client.get("/financeiro/resumo", params={"data_inicio": "2026-12-01", "data_fim": "2026-12-31"}).json()["despesas_operacionais"] == "25.00"
    assert client.delete(f"/despesas/{criada['id']}").status_code == 204
    assert client.delete(f"/despesas/{criada['id']}").status_code == 404
