"""add client birth date

Revision ID: 0003_data_nascimento_cliente
Revises: 0002_vendas
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_data_nascimento_cliente"
down_revision = "0002_vendas"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("clientes", sa.Column("data_nascimento", sa.Date(), nullable=True))


def downgrade() -> None:
    op.drop_column("clientes", "data_nascimento")
