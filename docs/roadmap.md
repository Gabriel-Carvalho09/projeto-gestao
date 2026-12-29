# Roadmap

## Etapas concluídas

- Estrutura inicial: FastAPI, React, PostgreSQL, SQLAlchemy, Alembic e Docker Compose.
- Clientes: cadastro, edição, busca, validação de telefone e data de nascimento.
- Vendas: itens, cálculos, histórico e filtros.
- Financeiro: contas a receber, pagamentos parciais, vencimentos, despesas e resumo por período.

## Dashboard concluído

O Dashboard comercial está disponível na página inicial, com resumo por período, comparação, gráficos agregados, vendas recentes e aniversariantes.

## Próximas etapas

1. Identidade e consultoras: autenticação, autorização e escopo por consultora.
2. Catálogo: marcas, produtos e preços.
3. Estoque: entradas, saídas e ajustes com histórico.
4. Relatórios e operação: dashboard, filtros e exportações.
5. **Frontend UI — planejada** (`feat/frontend-ui`): menu lateral, navegação consistente, dashboard, responsividade, acessibilidade e melhorias visuais. Esta etapa não será implementada na branch atual.
6. Piloto final: validação integrada do produto antes do uso com dados reais.

Cada etapa deve incluir modelo/migração, regras de domínio, endpoints, interface, testes e documentação.\n\n## Próxima etapa planejada: auditoria de segurança\n\n**Branch:** `security/auditoria`\n\nRevisão completa de autenticação/autorização, isolamento entre contas, sessões, CSRF/XSS, entradas, CORS, rate limiting, segredos, dependências, dados pessoais, logs, backup/recuperação, testes de segurança e configuração de produção. As proteções essenciais permanecem ativas desde as etapas atuais.
