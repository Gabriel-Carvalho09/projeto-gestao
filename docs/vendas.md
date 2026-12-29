# Módulo de vendas

## Endpoints

| Método | Caminho | Uso |
| --- | --- | --- |
| POST | `/vendas` | Registra uma venda e seus itens |
| GET | `/vendas` | Lista vendas; aceita `cliente_id`, `data_inicio` e `data_fim` |
| GET | `/vendas/{id}` | Consulta uma venda com seus itens |
| GET | `/clientes/{id}/vendas` | Lista vendas de um cliente |

Exemplo de criação:

```json
{
  "cliente_id": 1,
  "data_venda": "2026-12-29",
  "desconto_total": "10.00",
  "observacoes": "Entrega no sábado",
  "itens": [
    {"nome_produto": "Hidratante", "marca": "Natura", "quantidade": 2, "custo_unitario": "20.00", "preco_unitario": "35.00"},
    {"nome_produto": "Batom", "marca": "Demillus", "quantidade": 1, "custo_unitario": "12.00", "preco_unitario": "25.00"}
  ]
}
```

O resultado tem total de `R$ 85,00`, custo de `R$ 52,00` e lucro bruto de `R$ 33,00` nesse exemplo. O subtotal é a soma de quantidade × preço; o total subtrai o desconto; o custo soma quantidade × custo; e o lucro é total menos custo.

## Fluxo pelo navegador

1. Execute `docker compose up` na raiz e abra `http://localhost:5173`.
2. Cadastre um cliente na aba **Clientes**.
3. Abra **Vendas**, selecione cliente, data e itens. Natura e Demillus aparecem como sugestões de marca.
4. A prévia calcula subtotal, desconto, total e lucro bruto enquanto os campos são preenchidos.
5. O React envia JSON para `POST /vendas`; o FastAPI valida o cliente e itens, recalcula com `Decimal`, cria venda e itens na mesma transação SQLAlchemy, e o PostgreSQL persiste as tabelas da migração `0002_vendas`.
6. O histórico permite consultar os detalhes da venda.

Custos e preços ficam registrados nos itens da venda para preservar o histórico. O ambiente ainda é local e usa dados fictícios; autenticação e autorização serão implementadas antes de dados reais.
