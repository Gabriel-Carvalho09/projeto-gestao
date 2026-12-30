# Cadastro de contas

O endpoint `POST /auth/register` recebe `nome`, `email`, `senha` e `confirmar_senha`. O backend valida nome, e-mail, senha com pelo menos 10 caracteres contendo maiúscula, minúscula e número, e confirmação. E-mails já cadastrados retornam HTTP 409 com mensagem clara.

Senhas são armazenadas exclusivamente com Argon2id. A resposta retorna apenas os dados públicos do usuário. Uma conta nova não recebe registros existentes: clientes, vendas, pagamentos, despesas e agregações permanecem isolados pelo usuário da sessão. O cadastro aplica o mesmo limitador de tentativas do fluxo de autenticação.
