# Modelo de dados

O esquema combina o que já foi implementado com o desenho das próximas etapas.

## Entidades

- `usuarios`: consultora autenticável, com e-mail único e hash Argon2id.
- `sessoes`: sessão revogável com hash do token, hash CSRF, expiração e revogação.

- `consultoras`: conta/tenant da operação.
- `clientes`: dados de contato, pertencentes a uma consultora quando a identidade existir.
- `marcas`, `produtos`, `movimentacoes_estoque` e `contas_financeiras`: próximas etapas; `vendas` e `venda_itens` foram implementadas nesta etapa.

## Vendas implementadas

`vendas` possui `id`, `cliente_id`, `data_venda`, `desconto_total`, `valor_total`, `custo_total`, `lucro_bruto`, `observacoes` e `criado_em`. `venda_itens` possui `id`, `venda_id`, `nome_produto`, `marca`, `quantidade`, `custo_unitario` e `preco_unitario`. Valores monetários usam `NUMERIC(12, 2)` e `Decimal`; custos e preços são copiados para cada item para preservar o histórico.

A migração `backend/migrations/versions/0002_vendas.py` cria as duas tabelas, índices e relacionamentos.

## Clientes implementados

`clientes` possui `id`, `nome`, `telefone`, `data_nascimento` opcional, `observacoes`, `criado_em` e `atualizado_em`. Nome e telefone são obrigatórios. O telefone é normalizado em E.164 brasileiro (`+55...`) e único no ambiente atual. `data_nascimento` usa `DATE` e não pode ser futura.

A migração `backend/migrations/versions/0001_clientes.py` cria a tabela e a restrição de unicidade.
A migração `backend/migrations/versions/0003_data_nascimento_cliente.py` adiciona a data de nascimento sem alterar ou apagar dados existentes.

## Financeiro

`vendas.vencimento` é opcional. `pagamentos` guarda venda, valor, data efetiva, forma, observações e chave de idempotência. `despesas` guarda descrição, categoria, valor e data efetiva. Todos os valores monetários usam `NUMERIC(12,2)`.

## Relacionamentos e isolamento

Na etapa 7, `usuarios 1:N clientes`, `usuarios 1:N vendas` e `usuarios 1:N despesas`; itens e pagamentos herdam o escopo da venda. Linhas legadas permanecem sem proprietário até `assign_legacy_data.py` ser executado explicitamente.

O desenho futuro é `consultoras 1:N clientes`. Autenticação e tabela de consultoras ainda não foram implementadas; por isso, o módulo não recebe `consultora_id` livre do navegador. O escopo por consultora será aplicado no backend quando a identidade for criada.

Datas devem ser armazenadas com timezone; valores monetários futuros devem usar `NUMERIC`.
