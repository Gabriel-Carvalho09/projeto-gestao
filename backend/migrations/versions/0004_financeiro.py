"""add payments, expenses and sale due date

Revision ID: 0004_financeiro
Revises: 0003_data_nascimento_cliente
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_financeiro"
down_revision = "0003_data_nascimento_cliente"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("vendas", sa.Column("vencimento", sa.Date(), nullable=True))
    op.create_index("ix_vendas_vencimento", "vendas", ["vencimento"])
    op.create_table(
        "pagamentos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("venda_id", sa.Integer(), nullable=False),
        sa.Column("valor_recebido", sa.Numeric(12, 2), nullable=False),
        sa.Column("data_pagamento", sa.Date(), nullable=False),
        sa.Column("forma_pagamento", sa.String(length=30), nullable=False),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("chave_idempotencia", sa.String(length=100), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["venda_id"], ["vendas.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("chave_idempotencia"),
    )
    op.create_index("ix_pagamentos_venda_id", "pagamentos", ["venda_id"])
    op.create_index("ix_pagamentos_data_pagamento", "pagamentos", ["data_pagamento"])
    op.create_table(
        "despesas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("descricao", sa.String(length=200), nullable=False),
        sa.Column("categoria", sa.String(length=30), nullable=False),
        sa.Column("valor", sa.Numeric(12, 2), nullable=False),
        sa.Column("data_despesa", sa.Date(), nullable=False),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_despesas_categoria", "despesas", ["categoria"])
    op.create_index("ix_despesas_data_despesa", "despesas", ["data_despesa"])


def downgrade() -> None:
    op.drop_index("ix_despesas_data_despesa", table_name="despesas")
    op.drop_index("ix_despesas_categoria", table_name="despesas")
    op.drop_table("despesas")
    op.drop_index("ix_pagamentos_data_pagamento", table_name="pagamentos")
    op.drop_index("ix_pagamentos_venda_id", table_name="pagamentos")
    op.drop_table("pagamentos")
    op.drop_index("ix_vendas_vencimento", table_name="vendas")
    op.drop_column("vendas", "vencimento")
