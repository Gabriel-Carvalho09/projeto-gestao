def cliente(client):
    return client.post("/clientes", json={"nome": "Cliente Desconto", "telefone": "(11) 95555-0101"}).json()


def venda(client, cliente_id, **overrides):
    dados = {"cliente_id": cliente_id, "data_venda": "2026-12-29", "itens": [{"nome_produto": "Perfume", "marca": "Natura", "quantidade": 1, "custo_unitario": "50.00", "preco_unitario": "200.00"}]}
    dados.update(overrides)
    return client.post("/vendas", json=dados)


def test_desconto_percentual_calcula_no_servidor(client):
    response = venda(client, cliente(client)["id"], desconto_total="10", tipo_desconto="percentual")
    assert response.status_code == 201
    body = response.json()
    assert body["desconto_total"] == "20.00"
    assert body["valor_total"] == "180.00"
    assert body["tipo_desconto"] == "percentual"


def test_desconto_percentual_zero_cem_e_limites(client):
    cid = cliente(client)["id"]
    assert venda(client, cid, desconto_total="0", tipo_desconto="percentual").json()["valor_total"] == "200.00"
    assert venda(client, cid, desconto_total="100", tipo_desconto="percentual").json()["valor_total"] == "0.00"
    assert venda(client, cid, desconto_total="101", tipo_desconto="percentual").status_code == 400
    assert venda(client, cid, desconto_total="-1", tipo_desconto="percentual").status_code == 422


def test_pagamentos_sao_listados_sem_registrar_ao_abrir_detalhes(client):
    sale = venda(client, cliente(client)["id"]).json()
    assert client.get(f"/vendas/{sale['id']}/pagamentos").json() == []
    client.post(f"/vendas/{sale['id']}/pagamentos", json={"valor_recebido": "50.00", "data_pagamento": "2026-12-29", "forma_pagamento": "pix"})
    client.post(f"/vendas/{sale['id']}/pagamentos", json={"valor_recebido": "30.00", "data_pagamento": "2026-12-29", "forma_pagamento": "dinheiro"})
    payments = client.get(f"/vendas/{sale['id']}/pagamentos").json()
    assert len(payments) == 2
    assert [payment["forma_pagamento"] for payment in payments] == ["pix", "dinheiro"]
