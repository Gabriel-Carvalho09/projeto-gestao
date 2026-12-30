from datetime import date


def cliente(client):
    return client.post("/clientes", json={"nome": "Maria Financeiro", "telefone": "(11) 98888-1000"}).json()


def venda(client, cliente_id, vencimento="2026-12-01"):
    return client.post("/vendas", json={"cliente_id": cliente_id, "data_venda": "2026-12-01", "vencimento": vencimento,
        "itens": [{"nome_produto": "Perfume", "marca": "Natura", "quantidade": 1, "custo_unitario": "40.00", "preco_unitario": "200.00"}]}).json()


def pagamento(client, venda_id, valor, chave=None):
    return client.post(f"/vendas/{venda_id}/pagamentos", json={"valor_recebido": valor, "data_pagamento": "2026-12-29", "forma_pagamento": "pix", "chave_idempotencia": chave})


def test_pagamentos_parciais_integral_e_idempotencia(client):
    sale = venda(client, cliente(client)["id"])
    assert pagamento(client, sale["id"], "80.00", "clique-1").status_code == 201
    assert pagamento(client, sale["id"], "80.00", "clique-1").status_code == 201
    assert pagamento(client, sale["id"], "120.00").status_code == 201
    contas = client.get("/financeiro/contas-a-receber").json()[0]
    assert contas["valor_recebido"] == "200.00"
    assert contas["saldo_pendente"] == "0.00"
    assert contas["situacao"] == "paga"


def test_chave_idempotencia_e_isolada_por_venda(client):
    cliente_id = cliente(client)["id"]
    primeira = venda(client, cliente_id)
    segunda = venda(client, cliente_id)
    assert pagamento(client, primeira["id"], "10.00", "mesma-chave").status_code == 201
    repetido_em_outra_venda = pagamento(client, segunda["id"], "10.00", "mesma-chave")
    assert repetido_em_outra_venda.status_code == 201
    assert repetido_em_outra_venda.json()["venda_id"] == segunda["id"]


def test_rejeitar_pagamento_invalido_e_venda_inexistente(client):
    assert pagamento(client, 999, "10.00").status_code == 404
    sale = venda(client, cliente(client)["id"], vencimento="2099-12-01")
    assert pagamento(client, sale["id"], "0").status_code == 422
    assert pagamento(client, sale["id"], "201.00").status_code == 400


def test_atraso_despesa_e_resumo_sem_duplicar_custo(client):
    sale = venda(client, cliente(client)["id"])
    assert pagamento(client, sale["id"], "50.00").status_code == 201
    despesa = client.post("/despesas", json={"descricao": "Frete", "categoria": "frete", "valor": "10.00", "data_despesa": "2026-12-02"})
    assert despesa.status_code == 201
    editada = client.patch(f"/despesas/{despesa.json()['id']}", json={"valor": "12.00"})
    assert editada.status_code == 200
    resumo = client.get("/financeiro/resumo", params={"data_inicio": "2026-12-01", "data_fim": "2026-12-31"}).json()
    assert resumo["total_vendido"] == "200.00"
    assert resumo["total_recebido"] == "50.00"
    assert resumo["total_pendente"] == "150.00"
    assert resumo["custo_produtos_vendidos"] == "40.00"
    assert resumo["despesas_operacionais"] == "12.00"
    assert resumo["resultado_apos_despesas"] == "148.00"


def test_cadastrar_despesa_sem_categoria(client):
    response = client.post("/despesas", json={"descricao": "Pequena saída", "valor": "5.00", "data_despesa": "2026-12-03"})
    assert response.status_code == 201
    assert response.json()["categoria"] is None
