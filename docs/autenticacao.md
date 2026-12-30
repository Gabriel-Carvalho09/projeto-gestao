# Autenticação e isolamento de dados

## Fluxo

1. Execute `alembic upgrade head` (o Docker Compose já faz isso antes da API).
2. Crie a primeira conta com `python scripts/create_first_user.py`. O nome, e-mail e senha são digitados no terminal; a senha nunca é salva em arquivo.
3. Se houver dados anteriores, confira a conta e execute `python scripts/assign_legacy_data.py --email consultora@example.com --confirm`. A migração nunca atribui dados automaticamente a quem fizer login.
4. Entre pela tela web. `POST /auth/login` valida Argon2id, cria uma sessão no banco e devolve cookie HttpOnly de sessão e cookie CSRF. `GET /auth/me` fornece o nome para a saudação. `POST /auth/logout` revoga a sessão e remove os cookies.

## Segurança

O token de sessão é aleatório e só seu hash é persistido. A sessão expira, pode ser revogada no servidor e não é colocada em localStorage. Operações de alteração exigem o header `X-CSRF-Token` correspondente ao cookie CSRF. Em produção use HTTPS e `COOKIE_SECURE=true`; em HTTP local o cookie Secure fica desligado somente por configuração explícita do ambiente local. CORS aceita apenas as origens listadas em `CORS_ORIGINS`.

Tentativas inválidas de login retornam uma mensagem genérica e são limitadas por IP/e-mail. Todos os endpoints de negócio exigem sessão e filtram pelo usuário resolvido no backend. `consultora_id` não é aceito como autoridade no corpo da requisição. Vendas validam que o cliente informado pertence à mesma conta; pagamentos herdam a conta da venda; dashboard e financeiro agregam somente linhas do usuário.

## Migração

A migração `0006_autenticacao_isolamento` é aditiva. Ela cria `usuarios` e `sessoes` e adiciona `consultora_id` nullable a `clientes`, `vendas` e `despesas`. Não altera migrações antigas, não apaga dados e não atribui registros legados. O script de associação atualiza somente linhas ainda sem proprietário e exige `--confirm`.

## Testes no Windows

```powershell
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
cd ..\frontend
npm.cmd run build
```

Com Docker Desktop: `docker compose up`; o backend executa as migrações antes do Uvicorn. Metas e projeções ainda não existem no código desta branch e permanecem pendentes da etapa correspondente.
