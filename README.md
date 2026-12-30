# Projeto Gestão

Sistema de gestão comercial para consultoras de venda direta, inicialmente com foco em Natura e Demillus. O objetivo é substituir a agenda de papel por uma agenda digital simples.

## Status

A etapa de vendas está implementada: registro com vários itens, cálculo de subtotal, desconto, custo e lucro bruto, histórico, detalhes, filtros e migração. Clientes continuam disponíveis para cadastro, consulta e edição.

## Tecnologias e estrutura

Frontend: React, TypeScript e Vite. Backend: Python, FastAPI, SQLAlchemy e Alembic. Banco: PostgreSQL. Testes: pytest. Ambiente: Docker Compose.

```text
backend/app/clientes/  # modelo, schemas, serviço e rotas de clientes
backend/app/vendas/   # modelo, schemas, serviço e rotas de vendas
backend/migrations/    # migrações Alembic
backend/tests/         # testes da API
frontend/src/          # tela React de clientes
docs/                  # arquitetura, regras, modelo e roadmap
```

## Executar no Windows com Docker Compose

Pré-requisito: Docker Desktop em execução.

```powershell
Copy-Item .env.example .env
docker compose up
```

Abra `http://localhost:5173`. A API e o Swagger ficam em `http://localhost:8000` e `http://localhost:8000/docs`. Para aplicar a migração em outro terminal:

```powershell
docker compose exec backend alembic upgrade head
```

O serviço backend aplica automaticamente `alembic upgrade head` depois que o PostgreSQL passa no healthcheck e antes de iniciar a API. Sem Docker, execute também `alembic upgrade head` antes do `uvicorn`. O frontend usa Node.js 22+ e `npm install; npm run dev` dentro de `frontend`.

## Testes e build

```powershell
cd backend
python -m pytest -q
cd ..\frontend
npm run build
```

Os testes usam banco SQLite isolado e dados fictícios; cobrem clientes e vendas com vários itens, cálculos, filtros, validações e transação íntegra.

## Próxima etapa planejada

Antes do piloto final, a branch `feat/frontend-ui` será dedicada à experiência visual do frontend: menu lateral, navegação consistente, dashboard com cards e gráficos, página inicial personalizada, aniversariantes do mês, tabelas com filtros e paginação, formulários acessíveis, responsividade mobile, identidade visual consistente, estados de carregamento/sucesso/erro e melhorias de acessibilidade. O redesign não faz parte desta branch.

## Financeiro

O módulo financeiro está disponível na aba Financeiro. Consulte [docs/financeiro.md](docs/financeiro.md) para endpoints, fórmulas e fluxo de teste. A migração `0004_financeiro` é aditiva e preserva vendas existentes.

Despesas podem ser cadastradas sem categoria; categorias antigas continuam armazenadas.

## Documentação

- [Dashboard](docs/dashboard.md)
- [Edição e exclusão](docs/edicao-exclusao.md)

- [Módulo de clientes](docs/clientes.md)
- [Módulo de vendas](docs/vendas.md)
- [Arquitetura](docs/arquitetura.md)
- [Regras de negócio](docs/regras-de-negocio.md)
- [Modelo de dados](docs/modelo-de-dados.md)
- [Descontos e pagamentos](docs/descontos.md)
- [E-mail e Google](docs/email-e-google.md)
- [Segurança operacional](docs/seguranca.md)
- [Envio SMTP](docs/email-smtp.md)
- [Roadmap](docs/roadmap.md)
- [Autenticação e isolamento](docs/autenticacao.md)

## Limitações

Ao trocar de branch com Docker Compose, recrie os serviços backend e frontend para garantir que os containers estejam usando a cópia atual do repositório, sem apagar banco ou volumes:

```powershell
docker compose up -d --force-recreate backend frontend
docker compose logs -f frontend
```

Execute esses comandos na raiz `projeto-gestao`, na branch `feat/dashboard`. Se o navegador mantiver a tela antiga, use `Ctrl+F5` ou uma janela anônima.

A autenticação local e o isolamento por consultora estão implementados na etapa 7. Consulte [docs/autenticacao.md](docs/autenticacao.md) para criar a primeira conta e associar dados legados. Produtos, estoque, metas/projeções e planos pagos continuam fora do escopo desta branch.
