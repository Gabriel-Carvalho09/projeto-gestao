# Projeto Gestão

Sistema de gestão comercial para consultoras de venda direta, inicialmente com foco em Natura e Demillus. O objetivo é centralizar clientes, catálogo, vendas, estoque, finanças e indicadores em uma aplicação preparada para separar os dados por consultora.

## Status atual

Estrutura inicial concluída. Há uma API FastAPI com `GET /health`, uma tela React que consulta esse endpoint, configuração de PostgreSQL/SQLAlchemy/Alembic e ambiente local em Docker Compose. Os módulos de clientes, vendas e financeiro ainda não foram implementados.

## Funcionalidades previstas

- Cadastro e relacionamento de clientes e consultoras.
- Catálogo de produtos e marcas.
- Pedidos/vendas, pagamentos e acompanhamento de status.
- Controle de estoque com histórico.
- Contas a receber, despesas e fluxo de caixa.
- Relatórios e projeções de lucro.

## Tecnologias

Frontend: React, TypeScript e Vite. Backend: Python, FastAPI, SQLAlchemy e Alembic. Banco: PostgreSQL. Testes: pytest. Ambiente local: Docker Compose.

## Estrutura de diretórios

```text
backend/
  app/                 # aplicação FastAPI, configuração e acesso a dados
  migrations/          # Alembic
  tests/               # testes backend
frontend/
  src/                 # aplicação React
docs/                  # roadmap, arquitetura, regras e modelo de dados
docker-compose.yml
.env.example
```

## Pré-requisitos

Para execução local sem Docker: Python 3.12+, Node.js 22+ e PostgreSQL 16+. Para a execução recomendada, Docker Desktop com Compose já é suficiente.

## Instalação e execução

```powershell
Copy-Item .env.example .env
docker compose up
```

Na primeira execução, os containers instalam as dependências. Acesse o frontend em `http://localhost:5173` e a documentação interativa da API em `http://localhost:8000/docs`. O banco fica em `localhost:5432`.

Para executar sem Docker:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload
```

Em outro terminal, com Node.js instalado:

```powershell
cd frontend
npm install
npm run dev
```

## Variáveis de ambiente

Copie `.env.example` para `.env` e ajuste os valores locais. `DATABASE_URL` define a conexão usada pelo backend/Alembic; `POSTGRES_*` configura o container do PostgreSQL; `VITE_API_URL` define a URL da API usada pelo frontend. O arquivo `.env` é ignorado pelo Git e o exemplo não contém credenciais reais.

## Migrações

Com o PostgreSQL disponível e a partir de `backend/`:

```powershell
alembic upgrade head
alembic revision -m "descreva a alteração"
```

Ainda não existe uma revisão de domínio, pois nenhuma tabela de negócio foi implementada.

## Testes

```powershell
cd backend
pip install -r requirements.txt
pytest
```

O teste atual usa dados fictícios e valida o contrato do endpoint `/health`; não depende de uma instância real do PostgreSQL.

## Endereços locais

- Frontend: `http://localhost:5173`
- API: `http://localhost:8000`
- Health check: `http://localhost:8000/health`
- Swagger: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

## Roadmap e documentação técnica

- [Roadmap](docs/roadmap.md)
- [Arquitetura](docs/arquitetura.md)
- [Regras de negócio](docs/regras-de-negocio.md)
- [Modelo de dados](docs/modelo-de-dados.md)
- [OpenAPI da API](http://localhost:8000/docs) quando o backend estiver em execução

## Limitações atuais

Não há autenticação, entidades de negócio, CRUDs, persistência de dados de domínio ou migrações aplicáveis. O Compose instala dependências ao iniciar os containers, portanto a primeira inicialização exige acesso à internet.

