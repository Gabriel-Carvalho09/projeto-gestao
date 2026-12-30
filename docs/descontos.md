# Descontos e pagamentos

Vendas antigas continuam usando `tipo_desconto = valor`, preservando o valor monetário já armazenado. Novas vendas podem usar `valor` ou `percentual`. Percentuais aceitam de 0 a 100 e são convertidos no servidor com `Decimal` e arredondamento de centavos; o resultado convertido é salvo em `desconto_total` e aplicado uma única vez.

O detalhe de uma venda consulta `GET /vendas/{venda_id}/pagamentos`, sempre sob a sessão da consultora. A janela mostra cada recebimento, o total recebido, o saldo pendente e a situação, sem criar ou alterar pagamentos.
