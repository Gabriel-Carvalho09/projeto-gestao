# Regras de negócio

## Clientes

- Nome completo e telefone/WhatsApp são obrigatórios.
- O telefone deve ser brasileiro, conter DDD e é salvo como `+55` mais os dígitos nacionais.
- Não é permitido repetir o mesmo telefone no escopo atual; a API responde `409` com mensagem clara.
- Observações são opcionais.
- Cada cliente deverá pertencer a uma consultora quando a autenticação existir.

CPF, RG e endereço não fazem parte desta etapa.

## Limitação atual

Autenticação, histórico, auditoria e escopo efetivo por consultora serão implementados na etapa de identidade. Até lá, o ambiente local deve usar somente dados fictícios e não aceita IDs arbitrários de conta enviados pelo frontend.

As regras de produtos, vendas, estoque e finanças permanecem para as próximas etapas.
