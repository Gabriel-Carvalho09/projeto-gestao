"""create sales and sale items

Revision ID: 0002_vendas
Revises: 0001_clientes
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_vendas"
down_revision = "0001_clientes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "vendas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("data_venda", sa.Date(), nullable=False),
        sa.Column("desconto_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("valor_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("custo_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("lucro_bruto", sa.Numeric(12, 2), nullable=False),
        sa.Column("observacoes", sa.Text(), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["cliente_id"], ["clientes.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_vendas_cliente_id", "vendas", ["cliente_id"])
    op.create_index("ix_vendas_data_venda", "vendas", ["data_venda"])
    op.create_table(
        "venda_itens",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("venda_id", sa.Integer(), nullable=False),
        sa.Column("nome_produto", sa.String(length=160), nullable=False),
        sa.Column("marca", sa.String(length=100), nullable=False),
        sa.Column("quantidade", sa.Integer(), nullable=False),
        sa.Column("custo_unitario", sa.Numeric(12, 2), nullable=False),
        sa.Column("preco_unitario", sa.Numeric(12, 2), nullable=False),
        sa.ForeignKeyConstraint(["venda_id"], ["vendas.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_venda_itens_venda_id", "venda_itens", ["venda_id"])


def downgrade() -> None:
    op.drop_index("ix_venda_itens_venda_id", table_name="venda_itens")
    op.drop_table("venda_itens")
    op.drop_index("ix_vendas_data_venda", table_name="vendas")
    op.drop_index("ix_vendas_cliente_id", table_name="vendas")
    op.drop_table("vendas")
