# Módulo de clientes

O módulo substitui a parte de cadastro e consulta da agenda de papel. Nesta etapa, o cadastro pede nome, telefone/WhatsApp, data de nascimento opcional e observações opcionais.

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
{"nome": "Maria da Silva", "telefone": "(11) 99999-1234", "data_nascimento": "1990-05-20", "observacoes": "Prefere contato pelo WhatsApp"}
```

O telefone é salvo normalizado como `+5511999991234`. O sistema aceita telefones brasileiros com DDD, com 10 dígitos para fixo ou 11 para celular. O mesmo telefone não pode ser cadastrado duas vezes; nesse caso a API retorna `409 Conflict`. Campos inválidos retornam `422 Unprocessable Entity` e um cliente inexistente retorna `404 Not Found`.

## Dados e consultora

A tabela `clientes` possui `id`, `nome`, `telefone`, `data_nascimento` opcional, `observacoes`, `criado_em` e `atualizado_em`, com unicidade no telefone. A data usa `DATE` e não pode ser futura; pode ser removida durante a edição. A autenticação e a tabela de consultoras ainda não existem. Este ambiente local não recebe `consultora_id` do frontend; os dados devem ser fictícios.

## Teste pelo navegador

1. Execute `docker compose up` na raiz.
2. Abra `http://localhost:5173`.
3. Preencha nome, telefone e, se desejar, a data de nascimento e clique em **Cadastrar cliente**.
4. Use a busca para localizar pelo nome ou telefone e clique em **Editar**.
5. Confirme a data exibida em **Nascimento** no formato `DD/MM/AAAA`; tente informar uma data futura para conferir a mensagem de erro.
