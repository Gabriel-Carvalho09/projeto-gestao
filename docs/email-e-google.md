# E-mail, confirmação e Google

O cadastro cria a conta com `email_verificado=false`. O login é recusado até o link de confirmação ser usado. Tokens de confirmação e recuperação são aleatórios, expiram, são de uso único e somente seus hashes ficam no banco. O sistema não valida a existência da caixa por domínio ou SMTP; Gmail, Hotmail, Outlook, Yahoo e domínios corporativos são aceitos quando o formato é válido, mas a posse só é comprovada pelo link recebido.

## Mailpit no Windows

Com Docker Compose, o Mailpit fica disponível em `http://localhost:8025` e SMTP em `localhost:1025`. Defina `MAIL_ENABLED=true` (já configurado no serviço local), suba com `docker compose up` e abra a interface do Mailpit para copiar o link de confirmação ou recuperação. Sem Docker, use um SMTP de desenvolvimento equivalente e configure `MAIL_HOST`, `MAIL_PORT` e `MAIL_FROM` no `.env`.

## Produção

Use um provedor SMTP transacional, TLS, remetente verificado e `MAIL_ENABLED=true`. Nunca coloque credenciais SMTP no Git. O Google permanece atrás de `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e `GOOGLE_REDIRECT_URI`; sem essas credenciais o botão informa que a integração não está configurada e o login por senha continua disponível. A validação OIDC real depende da configuração das credenciais e permanece pendente para a integração externa.
