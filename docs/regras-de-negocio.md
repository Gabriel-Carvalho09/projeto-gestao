# Regras de negócio propostas

Estas regras são propostas para orientar as próximas etapas; os módulos ainda não foram implementados.

## Clientes

- Cada cliente pertence a uma consultora.
- Nome é obrigatório; telefone e endereço são dados de contato.
- CPF, quando informado, deve ser único dentro da consultora.
- Clientes podem ficar ativos ou inativos sem apagar o histórico de vendas.

## Produtos

- Produto possui nome, marca, código opcional, preço de venda e custo.
- Natura e Demillus serão marcas/catálogos iniciais, sem limitar futuras marcas.
- Preços devem ser armazenados como valores monetários exatos, nunca como `float`.
- Produto inativo não pode entrar em novos pedidos.

## Vendas

- Venda pertence a uma consultora e a um cliente, podendo ter cliente eventual.
- Uma venda possui itens, quantidade, preço praticado, desconto e total calculado no backend.
- Status propostos: rascunho, confirmada, cancelada e concluída.
- Cancelamento deve preservar o registro e reverter movimentações de estoque quando aplicável.

## Estoque

- O saldo é resultado de entradas, saídas e ajustes registrados.
- Não permitir saldo negativo sem uma regra explícita de exceção.
- Toda movimentação deve registrar origem, quantidade, data e consultora.

## Finanças

- Receitas e despesas devem ter valor, vencimento, status e categoria.
- Uma venda pode gerar contas a receber; baixa deve registrar data e meio de pagamento.
- Relatórios devem considerar apenas lançamentos da consultora autenticada.

Autenticação, CRUDs, validações, histórico, auditoria e regras transacionais serão implementados nas etapas do roadmap.

