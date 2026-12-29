# Modelo de dados proposto

O esquema abaixo é conceitual. Nesta etapa não há tabelas de domínio nem migrações de negócio.

## Entidades

- `consultoras`: conta/tenant da operação, com dados de acesso e configuração.
- `clientes`: dados de contato; pertence a uma consultora.
- `marcas`: Natura, Demillus e futuras marcas.
- `produtos`: catálogo e preços; pertence a uma marca e é escopado pela consultora quando houver catálogo próprio.
- `vendas`: cabeçalho do pedido, cliente, status, descontos e totais.
- `venda_itens`: produto, quantidade e preço congelado no momento da venda.
- `movimentacoes_estoque`: entradas, saídas e ajustes por produto.
- `contas_financeiras`: receitas e despesas vinculadas opcionalmente a uma venda.

## Relacionamentos

`consultoras 1:N clientes`, `consultoras 1:N vendas`, `vendas 1:N venda_itens`, `produtos 1:N venda_itens`, `marcas 1:N produtos`, `produtos 1:N movimentacoes_estoque` e `vendas 1:N contas_financeiras`.

Todas as entidades de negócio devem ter `consultora_id` direta ou herdada por uma relação que permita filtrar e autorizar os dados no backend. Datas devem ser armazenadas com timezone; valores monetários, em `NUMERIC`.

## Estado atual

SQLAlchemy já está preparado com `Base`, engine e sessões, e o Alembic está configurado para receber as próximas revisões. Nenhuma entidade de negócio ou tabela foi criada ainda.

