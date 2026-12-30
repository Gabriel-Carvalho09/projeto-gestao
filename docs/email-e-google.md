# E-mail, confirmação e Google

O cadastro cria a conta com `email_verificado=false`. O login é recusado até o link de confirmação ser usado. Tokens de confirmação e recuperação são aleatórios, expiram, são de uso único e somente seus hashes ficam no banco. A posse do e-mail é comprovada pelo link recebido; não há consulta a servidores SMTP para descobrir caixas existentes.

## Login com Google

O fluxo usa Authorization Code, PKCE (S256), `state`, `nonce` e validação do ID token. O backend valida assinatura usando as chaves públicas do Google, emissor, audiência, expiração, nonce, `sub` e `email_verified`. `google_sub` é o identificador estável. Uma conta local com o mesmo e-mail não é vinculada automaticamente.

No Google Cloud, crie um cliente OAuth do tipo aplicação Web e cadastre:

- Origem JavaScript autorizada: `http://localhost:5173`.
- URI de redirecionamento autorizado: `http://localhost:8000/auth/google/callback`.

Preencha somente no `.env` local, nunca no frontend ou no Git:

```dotenv
GOOGLE_CLIENT_ID=seu-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=seu-segredo-do-google
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

O Compose encaminha essas variáveis exclusivamente ao backend. Sem configuração, o botão informa que o Google não está configurado e o login por senha continua disponível. A URL de callback local é `http://localhost:8000/auth/google/callback` e a origem autorizada é `http://localhost:5173`.

Para testar no Windows:

```powershell
docker compose up -d db backend frontend
Start-Process http://localhost:5173
```

Os testes automatizados usam mocks para as chamadas ao Google; um login real exige credenciais OAuth válidas e um navegador. Erros de cancelamento, configuração ausente, state/nonce inválido, conflito de conta e falha de validação são convertidos em mensagens em português. Tokens, códigos, client secret e links com credenciais não são registrados.

## Mailpit no Windows

O Mailpit é opcional e fica disponível com o perfil `mailpit`:

```powershell
docker compose --profile mailpit up -d db mailpit backend frontend
Start-Process http://localhost:8025
```

O SMTP fica em `localhost:1025`. Para desenvolvimento, defina `EMAIL_ENABLED=true`, `SMTP_HOST=mailpit`, `SMTP_PORT=1025` e um remetente fictício no `.env`.

## Produção

Use um provedor SMTP transacional, remetente verificado e HTTPS. Configure SPF, DKIM e DMARC conforme o provedor. O backend usa `EMAIL_ENABLED`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS`, `SMTP_USE_SSL`, `EMAIL_FROM`, `EMAIL_FROM_NAME` e `APP_BASE_URL`. TLS e SSL não podem ser ativados juntos; em produção a URL pública deve ser HTTPS e o Mailpit não deve ser iniciado.

## Vincular Google a uma conta existente

O login Google não vincula automaticamente uma conta apenas porque os e-mails são iguais. Entre primeiro com e-mail e senha, abra `Minha conta` e clique em `Vincular Google`. Essa operação exige sessão autenticada e proteção CSRF; somente depois da autenticação oficial do Google o `google_sub` é gravado na mesma conta. Clientes, vendas, pagamentos, despesas, metas e demais dados permanecem no mesmo usuário.

Se o Google mostrar um e-mail já cadastrado, a mensagem orienta a entrar com a senha e concluir o vínculo em `Minha conta`. A tentativa não cria uma conta duplicada.
