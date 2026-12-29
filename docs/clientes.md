# Módulo de clientes

O módulo substitui a parte de cadastro e consulta da agenda de papel. Nesta etapa, o cadastro pede apenas nome, telefone/WhatsApp e observações opcionais.

## Endpoints

Todos os endpoints usam JSON e estão disponíveis em `http://localhost:8000`:

| Método | Caminho | Uso | Sucesso |
| --- | --- | --- | --- |
| POST | `/clientes` | Cadastra um cliente | `201 Created` |
| GET | `/clientes` | Lista clientes | `200 OK` |
| GET | `/clientes/{id}` | Consulta um cliente | `200 OK` |
| PATCH | `/clientes/{id}` | Atualiza um ou mais campos | `200 OK` |

`GET /clientes?busca=maria` procura por nome. O mesmo parâmetro também aceita parte do telefone, com ou sem formatação.

Exemplo de cadastro:

```json
{"nome": "Maria da Silva", "telefone": "(11) 99999-1234", "observacoes": "Prefere contato pelo WhatsApp"}
```

O telefone é salvo normalizado como `+5511999991234`. O sistema aceita telefones brasileiros com DDD, com 10 dígitos para fixo ou 11 para celular. O mesmo telefone não pode ser cadastrado duas vezes; nesse caso a API retorna `409 Conflict`. Campos inválidos retornam `422 Unprocessable Entity` e um cliente inexistente retorna `404 Not Found`.

## Dados e consultora

A tabela `clientes` possui `id`, `nome`, `telefone`, `observacoes`, `criado_em` e `atualizado_em`, com unicidade no telefone. A autenticação e a tabela de consultoras ainda não existem. Este ambiente local não recebe `consultora_id` do frontend nem aceita IDs arbitrários de outra conta; os dados devem ser fictícios. Quando a identidade for implementada, o serviço deve receber a consultora autenticada no backend e aplicar esse escopo em todas as consultas, inclusive na unicidade do telefone.

## Teste pelo navegador

1. Execute `docker compose up` na raiz.
2. Abra `http://localhost:5173`.
3. Preencha nome e telefone e clique em **Cadastrar cliente**.
4. Use a busca para localizar pelo nome ou telefone e clique em **Editar**.
5. Tente repetir um telefone já usado ou desligue a API para conferir as mensagens de erro.
