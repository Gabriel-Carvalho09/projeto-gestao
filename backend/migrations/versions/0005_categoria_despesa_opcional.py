"""make expense category optional

Revision ID: 0005_categoria_despesa_opcional
Revises: 0004_financeiro
"""
from alembic import op

revision = "0005_categoria_despesa_opcional"
down_revision = "0004_financeiro"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("despesas", "categoria", nullable=True)


def downgrade() -> None:
    # Existing NULL values must be classified before restoring NOT NULL.
    op.execute("UPDATE despesas SET categoria = 'outros' WHERE categoria IS NULL")
    op.alter_column("despesas", "categoria", nullable=False)
