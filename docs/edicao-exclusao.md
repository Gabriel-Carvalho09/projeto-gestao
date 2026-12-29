# Edição e exclusão de registros

## Endpoints

- `PATCH /clientes/{id}` e `DELETE /clientes/{id}`
- `PATCH /vendas/{id}` e `DELETE /vendas/{id}`
- `PATCH /despesas/{id}` e `DELETE /despesas/{id}`

A edição de venda recebe cliente, data, desconto, observações e a lista completa de itens. O backend recalcula os valores em transação e preserva pagamentos existentes. A exclusão de venda com pagamentos é bloqueada porque o sistema ainda não possui fluxo de estorno.

No frontend, as ações têm confirmação antes da exclusão, exibem mensagens em português e atualizam apenas as listas afetadas.
