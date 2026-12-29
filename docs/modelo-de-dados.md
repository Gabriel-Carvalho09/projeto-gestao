# Modelo de dados

O esquema combina o que já foi implementado com o desenho das próximas etapas.

## Entidades

- `consultoras`: conta/tenant da operação.
- `clientes`: dados de contato, pertencentes a uma consultora quando a identidade existir.
- `marcas`, `produtos`, `vendas`, `venda_itens`, `movimentacoes_estoque` e `contas_financeiras`: próximas etapas.

## Clientes implementados

`clientes` possui `id`, `nome`, `telefone`, `observacoes`, `criado_em` e `atualizado_em`. Nome e telefone são obrigatórios. O telefone é normalizado em E.164 brasileiro (`+55...`) e único no ambiente atual. As datas usam timezone e preenchimento automático.

A migração `backend/migrations/versions/0001_clientes.py` cria a tabela e a restrição de unicidade.

## Relacionamentos e isolamento

O desenho futuro é `consultoras 1:N clientes`. Autenticação e tabela de consultoras ainda não foram implementadas; por isso, o módulo não recebe `consultora_id` livre do navegador. O escopo por consultora será aplicado no backend quando a identidade for criada.

Datas devem ser armazenadas com timezone; valores monetários futuros devem usar `NUMERIC`.
