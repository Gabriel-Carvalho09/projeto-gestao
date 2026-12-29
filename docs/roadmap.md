# Roadmap

## Estrutura inicial — concluída

- API FastAPI com `GET /health`.
- Frontend React + TypeScript + Vite.
- PostgreSQL, SQLAlchemy, Alembic e Docker Compose.

## Etapa 2 — Clientes — concluída

- Entidade, migração e persistência PostgreSQL.
- Cadastro, listagem, consulta por ID, edição e busca por nome/telefone.
- Normalização, validação de telefones brasileiros e unicidade.
- Tela responsiva em português, com carregamento, feedback e edição.
- Testes automatizados do contrato da API.

Limitação: ainda não há autenticação nem tabela de consultoras. O módulo não aceita identificadores de conta enviados pelo frontend; usa telefone único no ambiente local e deve receber somente dados fictícios. A associação por consultora será ativada na etapa de identidade.

## Próximas etapas

1. **Identidade e consultoras**: autenticação, autorização e escopo de dados por consultora.
2. **Catálogo**: marcas, produtos e preços.
3. **Vendas e pedidos — concluída nesta etapa**: venda com cliente, data, itens, desconto, custo, preço e lucro bruto; histórico, detalhes e filtros.
4. **Estoque**: entradas, saídas e ajustes com histórico.
5. **Financeiro**: contas a receber, despesas e fluxo de caixa.
6. **Relatórios e operação**: dashboard, filtros e exportações.

Cada etapa deve continuar incluindo modelo/migração, regras de domínio, endpoints, interface, testes e documentação. O objetivo permanece substituir gradualmente a agenda de papel da consultora.
