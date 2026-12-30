# Segurança operacional

## Rate limiting

Os limites de login, cadastro, reenvio de confirmação e recuperação de senha usam a tabela `rate_limit_buckets`, no banco compartilhado da aplicação. Cada janela tem uma chave de conta e outra de origem (IP), contador, início e expiração. A linha é bloqueada durante o incremento (`SELECT ... FOR UPDATE`) e chaves expiradas são removidas oportunisticamente, evitando crescimento ilimitado.

Isso mantém o limite consistente entre processos e instâncias que usam o mesmo PostgreSQL. O bucket da conta é limpo após sucesso; o bucket global da origem nunca é limpo por um login/cadastro válido. Assim, conta e origem permanecem limites independentes. A criação concorrente do mesmo bucket trata a violação da chave única com retry e relê a linha criada pelo outro worker. O limite por IP é uma proteção complementar; em produção, o proxy deve fornecer o IP real somente quando estiver configurado para isso. Redis pode substituir a tabela se a escala exigir maior volume de tentativas.

## Produção

Em `APP_ENV=production`, a configuração exige `COOKIE_SECURE=true`, `APP_BASE_URL` e `GOOGLE_REDIRECT_URI` em HTTPS, origens CORS HTTPS explícitas, SMTP autenticado com TLS/SSL e uma `DATABASE_URL` que não seja o default de desenvolvimento. O `.env` local é ignorado pelo Git; use um gerenciador de segredos no ambiente de produção.

O Compose mantém o banco publicado apenas em `127.0.0.1` para facilitar o desenvolvimento local. `CORS_ORIGINS` pode ser fornecido pelo ambiente. Em produção, forneça explicitamente as credenciais, URLs e origens via ambiente/segredos, remova a publicação da porta do banco e execute o backend sem reload:

```sh
APP_ENV=production COOKIE_SECURE=true \
APP_BASE_URL=https://app.exemplo.com \
GOOGLE_REDIRECT_URI=https://api.exemplo.com/auth/google/callback \
CORS_ORIGINS='["https://app.exemplo.com"]' \
docker compose up backend
```

O comando do Compose seleciona `uvicorn --no-access-log` em produção e mantém `--reload` apenas no desenvolvimento local. Isso evita que a linha de requisição registre URLs de callback com `code` ou `state`; o reverse proxy também deve desabilitar logs de query string para esse endpoint e aplicar retenção/redação de logs.
