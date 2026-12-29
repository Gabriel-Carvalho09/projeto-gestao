# Dashboard

## Endpoint

`GET /dashboard/resumo` aceita `data_inicio` e `data_fim`. Sem parâmetros, o backend usa o mês atual. O retorno inclui indicadores, comparação com o período anterior equivalente, evolução das vendas, marcas, produtos, vendas recentes e aniversariantes do mês do início do período.

## Cálculos

- Total vendido, custo e lucro bruto usam a data da venda e os valores persistidos em `vendas`.
- Ticket médio é `total_vendido / quantidade_vendas`; períodos sem vendas retornam `0,00`.
- Despesas usam `data_despesa`.
- Total recebido usa `data_pagamento` e somente pagamentos dentro do filtro.
- Saldo a receber é restrito às vendas do período: valor da venda menos todos os pagamentos já registrados para essa venda.
- Desconto da venda é distribuído proporcionalmente ao valor bruto dos itens nas agregações por marca e produto.

Os valores monetários são calculados com `Decimal`. Pagamentos são agregados por venda antes dos indicadores para evitar duplicação por joins.
