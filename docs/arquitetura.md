# Arquitetura

O projeto usa uma separação por aplicação:

- `frontend/`: interface React. Faz chamadas HTTP à API e concentra apresentação e interação.
- `backend/app/`: API FastAPI. `main.py` registra a aplicação e rotas; `config.py` lê configuração; `db.py` fornece engine, sessão e `Base` do SQLAlchemy.
- `backend/migrations/`: configuração e versões de migração do Alembic.
- `backend/tests/`: testes automatizados da API.
- PostgreSQL: persistência relacional, acessada pelo backend através de SQLAlchemy e psycopg.

As futuras funcionalidades devem ser organizadas por domínio (clientes, catálogo, vendas, estoque e financeiro), mantendo rotas, schemas, modelos e serviços separados. A camada HTTP não deve conter regras complexas de negócio.

## Isolamento por consultora

Na etapa 7, `get_current_user` resolve o usuário pela sessão persistida e `require_csrf` protege alterações. Serviços filtram todas as queries pelo usuário derivado da sessão; o frontend não é autoridade. Sessões usam cookie HttpOnly/SameSite e hash no banco; senhas usam Argon2id.

As entidades de negócio deverão possuir `consultora_id` (ou uma relação equivalente a uma conta/tenant). A autenticação deve identificar a consultora no backend, e os repositórios/serviços devem aplicar esse escopo em toda consulta e alteração. O frontend não será a fonte de autorização. Esse mecanismo ainda não está implementado nesta etapa.

