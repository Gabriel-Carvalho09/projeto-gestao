"""add discount type to sales

Revision ID: 0007_tipo_desconto_venda
Revises: 0006_autenticacao_isolamento
"""
from alembic import op
import sqlalchemy as sa

revision = "0007_tipo_desconto_venda"
down_revision = "0006_autenticacao_isolamento"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("vendas", sa.Column("tipo_desconto", sa.String(length=12), nullable=False, server_default="valor"))


def downgrade() -> None:
    op.drop_column("vendas", "tipo_desconto")
