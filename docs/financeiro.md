# Financeiro

## Endpoints

- `POST /vendas/{id}/pagamentos` registra um recebimento; `GET` no mesmo caminho lista pagamentos.
- `GET /financeiro/contas-a-receber` lista vendas e saldo, com `data_inicio`/`data_fim`.
- `POST /despesas`, `GET /despesas`, `PATCH /despesas/{id}` e `DELETE /despesas/{id}` administram despesas. Categoria é opcional nesta etapa; registros antigos com categoria são preservados.
- `GET /financeiro/resumo` retorna indicadores do período.

Formas: `pix`, `dinheiro`, `cartao_credito`, `cartao_debito`, `outro`. Categorias: `frete`, `transporte`, `embalagens`, `divulgacao`, `outros`.

## Fórmulas e fluxo

`saldo_pendente = valor_total - soma dos pagamentos`. As situações são `pendente`, `parcialmente_paga`, `paga` e `atrasada`. Custos dos itens não são contabilizados novamente como despesas.

O formulário React envia JSON para o endpoint de pagamentos. O serviço busca a venda, soma os recebimentos, valida contra o saldo e persiste `pagamentos` com `Decimal`/`NUMERIC(12,2)`. O resumo usa data da venda para vendas/custos/lucro, data do pagamento para recebimentos e data da despesa para saídas.

Como ainda não há pagamentos de compras/estoque, o fluxo de caixa apresentado não é completo: ele cobre recebimentos registrados e despesas operacionais cadastradas.

Para testar pelo navegador: suba o Compose, cadastre um cliente, registre uma venda com vencimento, abra Financeiro, registre um pagamento parcial e depois o restante. Cadastre também uma despesa e confira os cards.
