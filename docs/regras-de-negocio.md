# Regras de negócio

## Clientes

- Nome completo e telefone/WhatsApp são obrigatórios.
- O telefone deve ser brasileiro, conter DDD e é salvo como `+55` mais os dígitos nacionais.
- Não é permitido repetir o mesmo telefone no escopo atual; a API responde `409` com mensagem clara.
- Observações são opcionais.
- Cada cliente deverá pertencer a uma consultora quando a autenticação existir.

CPF, RG e endereço não fazem parte desta etapa.

## Financeiro

- `saldo_pendente = valor_total - soma dos pagamentos`; pagamentos são positivos e não podem superar o saldo.
- Venda sem pagamento é pendente; com pagamento parcial é parcialmente paga; saldo zero é paga; saldo positivo vencido é atrasada.
- O resumo usa data da venda para resultado e custos, data do pagamento para recebimentos e data da despesa para saídas.
- Custos dos produtos já registrados nos itens não entram novamente como despesas. Sem pagamentos de compras/estoque, o fluxo de caixa é parcial.

## Dashboard

- O período padrão é o mês atual.
- Recebimentos respeitam a data do pagamento; vendas, custos e lucro respeitam a data da venda; despesas respeitam a data da despesa.
- O saldo a receber é o saldo atual das vendas incluídas no período, mesmo que o pagamento tenha ocorrido fora dele.
- Descontos são distribuídos proporcionalmente entre os itens nas agregações por marca e produto.

## Edição e exclusão

- Clientes sem vendas podem ser excluídos; clientes com vendas são preservados e a exclusão retorna `409`.
- Vendas podem ser editadas com recálculo de subtotal, desconto, custo e lucro. O novo total não pode ficar abaixo do valor já recebido.
- Vendas sem pagamentos podem ser excluídas. Vendas com pagamentos retornam `409` e exigem estorno explícito, que ainda não existe nesta etapa.
- Despesas podem ser editadas e excluídas; o resumo financeiro é recalculado nas consultas seguintes.

## Limitação atual

Autenticação, histórico, auditoria e escopo efetivo por consultora serão implementados na etapa de identidade. Até lá, o ambiente local deve usar somente dados fictícios e não aceita IDs arbitrários de conta enviados pelo frontend.

## Vendas

- Uma venda pertence a um cliente existente e possui pelo menos um item.
- Nome do produto e marca são informados diretamente na venda; Natura e Demillus são sugestões, sem catálogo ou estoque.
- Quantidade deve ser positiva. Custo e preço unitários não podem ser negativos.
- `subtotal = soma(quantidade × preço unitário)`; `valor_total = subtotal - desconto`.
- O desconto não pode superar o subtotal; `custo_total = soma(quantidade × custo unitário)` e `lucro_bruto = valor_total - custo_total`.
- Venda e itens são persistidos em uma única transação.
