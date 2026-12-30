# Envio de e-mails por SMTP

## Variáveis

Configure no ambiente do backend:

```env
APP_ENV=development
APP_BASE_URL=http://localhost:5173
EMAIL_ENABLED=true
SMTP_HOST=smtp.exemplo.com
SMTP_PORT=587
SMTP_USERNAME=usuario@suaempresa.com
SMTP_PASSWORD=senha-de-aplicativo-ou-token
SMTP_USE_TLS=true
SMTP_USE_SSL=false
EMAIL_FROM=no-reply@suaempresa.com
EMAIL_FROM_NAME=Projeto Gestão
```

`SMTP_USE_TLS` e `SMTP_USE_SSL` são mutuamente exclusivos. Em produção, o backend exige envio habilitado, credenciais SMTP, TLS/SSL ativo e `APP_BASE_URL` com HTTPS. Credenciais ficam somente no backend e nunca em variáveis `VITE_*`.

Para Gmail, use uma senha de aplicativo ou provedor transacional; nunca use a senha normal da conta. Para Gmail, Outlook, Hotmail, Yahoo ou um domínio corporativo, confirme o remetente e siga o provedor escolhido.

## Mailpit local

O Mailpit é opcional e usa o perfil `mailpit`:

```powershell
$env:EMAIL_ENABLED = "true"
docker compose --profile mailpit up
```

Abra `http://localhost:8025`. Sem o perfil, o Mailpit não inicia e o backend não faz fallback silencioso. Para desenvolver apenas a API sem e-mail, mantenha `EMAIL_ENABLED=false`.

## Provedor real

No Windows, copie `.env.example` para `.env`, preencha as variáveis SMTP fictícias de exemplo com os valores fornecidos pelo provedor e inicie somente o backend/frontend. Use `APP_BASE_URL` com a URL pública HTTPS da aplicação. Confirme no provedor o remetente, SPF, DKIM e DMARC do domínio; esses registros melhoram autenticação e entregabilidade, mas variam conforme o provedor.

O cadastro e a recuperação criam tokens temporários de uso único e armazenam apenas hashes. Os links completos não são registrados em logs. Falhas de conexão, autenticação ou timeout retornam erro operacional sem afirmar que a mensagem foi enviada; o reenvio continua disponível e limitado por frequência.

Para testar no Gmail, use uma caixa de teste, confirme o remetente/domínio no provedor, crie a conta, abra o link recebido e verifique também spam. Nunca cole tokens ou credenciais em issues, logs ou commits.
