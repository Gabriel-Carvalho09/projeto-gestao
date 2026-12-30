# Segurança operacional

## Rate limiting

Os limites de login, cadastro, reenvio de confirmação e recuperação de senha usam a tabela `rate_limit_buckets`, no banco compartilhado da aplicação. Cada janela tem uma chave de conta e outra de origem (IP), contador, início e expiração. A linha é bloqueada durante o incremento (`SELECT ... FOR UPDATE`) e chaves expiradas são removidas oportunisticamente, evitando crescimento ilimitado.

Isso mantém o limite consistente entre processos e instâncias que usam o mesmo PostgreSQL. O limite por IP é uma proteção complementar; em produção, o proxy deve fornecer o IP real somente quando estiver configurado para isso. Redis pode substituir a tabela se a escala exigir maior volume de tentativas.

## Produção

Em `APP_ENV=production`, a configuração exige `COOKIE_SECURE=true`, `APP_BASE_URL` e `GOOGLE_REDIRECT_URI` em HTTPS, origens CORS HTTPS explícitas, SMTP autenticado com TLS/SSL e uma `DATABASE_URL` que não seja o default de desenvolvimento. O `.env` local é ignorado pelo Git; use um gerenciador de segredos no ambiente de produção.

O Compose mantém o banco publicado apenas em `127.0.0.1` para facilitar o desenvolvimento local. Em produção, remova a publicação da porta e forneça explicitamente as credenciais, URLs e origens via ambiente/segredos.
