def cliente(client, nome, telefone, nascimento=None):
    dados = {"nome": nome, "telefone": telefone}
    if nascimento:
        dados["data_nascimento"] = nascimento
    return client.post("/clientes", json=dados).json()


def venda(client, cliente_id, data, itens, desconto="0.00"):
    return client.post("/vendas", json={"cliente_id": cliente_id, "data_venda": data, "desconto_total": desconto, "itens": itens}).json()


def item(nome, marca, quantidade, custo, preco):
    return {"nome_produto": nome, "marca": marca, "quantidade": quantidade, "custo_unitario": custo, "preco_unitario": preco}


def test_dashboard_agrega_indicadores_marcas_produtos_e_recebimentos(client):
    maria = cliente(client, "Maria Dashboard", "(11) 97777-1000", "1990-12-10")
    cliente(client, "Sem aniversario", "(11) 97777-1001")
    sale = venda(client, maria["id"], "2026-12-10", [item("Perfume", "Natura", 2, "20.00", "50.00"), item("Batom", "Demillus", 1, "10.00", "30.00")], "10.00")
    client.post("/vendas/%s/pagamentos" % sale["id"], json={"valor_recebido": "40.00", "data_pagamento": "2026-12-12", "forma_pagamento": "pix"})
    client.post("/despesas", json={"descricao": "Frete", "valor": "5.00", "data_despesa": "2026-12-13"})

    response = client.get("/dashboard/resumo", params={"data_inicio": "2026-12-01", "data_fim": "2026-12-31"})
    assert response.status_code == 200
    body = response.json()
    assert body["total_vendido"] == "120.00"
    assert body["quantidade_vendas"] == 1
    assert body["ticket_medio"] == "120.00"
    assert body["custo_produtos_vendidos"] == "50.00"
    assert body["lucro_bruto"] == "70.00"
    assert body["despesas_operacionais"] == "5.00"
    assert body["resultado_apos_despesas"] == "65.00"
    assert body["total_recebido"] == "40.00"
    assert body["saldo_a_receber"] == "80.00"
    assert {item["marca"] for item in body["vendas_por_marca"]} == {"Natura", "Demillus"}
    assert body["vendas_recentes"][0]["situacao_pagamento"] == "parcialmente_paga"
    assert body["aniversariantes"] == [{"id": maria["id"], "nome": "Maria Dashboard", "telefone": "+5511977771000", "dia": 10}]


def test_dashboard_periodo_vazio_e_filtro_de_pagamento_por_data(client):
    pessoa = cliente(client, "Pessoa Sem Movimento", "(11) 97777-1002")
    sale = venda(client, pessoa["id"], "2026-11-30", [item("Creme", "Natura", 1, "10.00", "30.00")])
    client.post("/vendas/%s/pagamentos" % sale["id"], json={"valor_recebido": "30.00", "data_pagamento": "2026-12-02", "forma_pagamento": "pix"})
    body = client.get("/dashboard/resumo", params={"data_inicio": "2026-12-01", "data_fim": "2026-12-31"}).json()
    assert body["total_vendido"] == "0.00"
    assert body["ticket_medio"] == "0.00"
    assert body["total_recebido"] == "0.00"
    assert body["aniversariantes"] == []
    assert body["periodo_anterior_inicio"] == "2026-11-01"
