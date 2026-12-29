# Projeto Gestão

Sistema de gestão comercial para consultoras de venda direta, inicialmente com foco em Natura e Demillus. O objetivo é substituir a agenda de papel por uma agenda digital simples.

## Status

A etapa de clientes está implementada: cadastro, consulta, edição, busca por nome/telefone, validação de telefone brasileiro, prevenção de duplicidade, migração e tela responsiva.

## Tecnologias e estrutura

Frontend: React, TypeScript e Vite. Backend: Python, FastAPI, SQLAlchemy e Alembic. Banco: PostgreSQL. Testes: pytest. Ambiente: Docker Compose.

```text
backend/app/clientes/  # modelo, schemas, serviço e rotas de clientes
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

O backend também pode ser iniciado sem Docker com Python 3.12+, PostgreSQL disponível, `pip install -r backend/requirements.txt` e `uvicorn app.main:app --app-dir backend --reload`. O frontend usa Node.js 22+ e `npm install; npm run dev` dentro de `frontend`.

## Testes e build

```powershell
cd backend
python -m pytest -q
cd ..\frontend
npm run build
```

Os testes usam banco SQLite isolado e dados fictícios; cobrem cadastro, listagem, consulta, edição, buscas, duplicidade, dados inválidos e inexistência.

## Documentação

- [Módulo de clientes](docs/clientes.md)
- [Arquitetura](docs/arquitetura.md)
- [Regras de negócio](docs/regras-de-negocio.md)
- [Modelo de dados](docs/modelo-de-dados.md)
- [Roadmap](docs/roadmap.md)

## Limitações

Ainda não há autenticação nem tabela de consultoras. Portanto, não existe isolamento real por conta nesta etapa: o backend não aceita `consultora_id` livre do navegador e o ambiente local deve usar somente dados fictícios. Produtos, estoque, vendas, pagamentos, financeiro e planos pagos estão fora do escopo.
