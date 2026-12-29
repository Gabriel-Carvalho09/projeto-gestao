# Roadmap

## Estrutura inicial — concluída

- API FastAPI com `GET /health`.
- Frontend React + TypeScript + Vite consumindo o health check.
- Configuração de PostgreSQL, SQLAlchemy e Alembic.
- Ambiente local com Docker Compose.
- Documentação base e teste automatizado do endpoint.

## Próximas etapas

1. **Identidade e consultoras**: autenticação, autorização e `consultora_id` no escopo das entidades. Conclusão: um usuário só acessa os dados da própria consultora.
2. **Clientes e catálogo**: CRUD de clientes, marcas, produtos e preços. Conclusão: validações, paginação, testes de API e migrações versionadas.
3. **Vendas e pedidos**: carrinho, itens, status e formas de pagamento. Conclusão: totais calculados no backend e estoque reservado corretamente.
4. **Estoque**: entradas, saídas e ajustes com histórico. Conclusão: saldo consistente e operação auditável.
5. **Financeiro**: contas a receber, despesas e fluxo de caixa. Conclusão: lançamentos vinculados às vendas e relatórios básicos.
6. **Relatórios e operação**: dashboard, filtros e exportações. Conclusão: indicadores validados com dados fictícios e documentação atualizada.

Cada etapa deve incluir modelo/migração, regras de domínio, endpoints, interface, testes e atualização desta documentação.

