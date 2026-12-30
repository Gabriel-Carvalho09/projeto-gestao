"""add users, sessions and tenant ownership columns

Revision ID: 0006_autenticacao_isolamento
Revises: 0005_categoria_despesa_opcional
"""
from alembic import op
import sqlalchemy as sa

revision = "0006_autenticacao_isolamento"
down_revision = "0005_categoria_despesa_opcional"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("usuarios",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("nome", sa.String(160), nullable=False),
        sa.Column("email", sa.String(320), nullable=False), sa.Column("senha_hash", sa.String(512), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_usuarios_email"))
    op.create_index("ix_usuarios_email", "usuarios", ["email"])
    op.create_table("sessoes",
        sa.Column("id", sa.Integer(), primary_key=True), sa.Column("usuario_id", sa.Integer(), sa.ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(128), nullable=False), sa.Column("csrf_token_hash", sa.String(128), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False), sa.Column("revogada_em", sa.DateTime(timezone=True)),
        sa.Column("criada_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("token_hash", name="uq_sessoes_token_hash"))
    op.create_index("ix_sessoes_usuario_id", "sessoes", ["usuario_id"])
    op.create_index("ix_sessoes_token_hash", "sessoes", ["token_hash"])
    op.create_index("ix_sessoes_expira_em", "sessoes", ["expira_em"])
    for table in ("clientes", "vendas", "despesas"):
        op.add_column(table, sa.Column("consultora_id", sa.Integer(), nullable=True))
        op.create_foreign_key(f"fk_{table}_consultora", table, "usuarios", ["consultora_id"], ["id"], ondelete="RESTRICT")
        op.create_index(f"ix_{table}_consultora_id", table, ["consultora_id"])
    op.drop_constraint("uq_clientes_telefone", "clientes", type_="unique")
    op.create_unique_constraint("uq_clientes_consultora_telefone", "clientes", ["consultora_id", "telefone"])


def downgrade() -> None:
    op.drop_constraint("uq_clientes_consultora_telefone", "clientes", type_="unique")
    op.create_unique_constraint("uq_clientes_telefone", "clientes", ["telefone"])
    for table in ("clientes", "vendas", "despesas"):
        op.drop_index(f"ix_{table}_consultora_id", table_name=table)
        op.drop_constraint(f"fk_{table}_consultora", table, type_="foreignkey")
        op.drop_column(table, "consultora_id")
    op.drop_index("ix_sessoes_expira_em", table_name="sessoes")
    op.drop_index("ix_sessoes_token_hash", table_name="sessoes")
    op.drop_index("ix_sessoes_usuario_id", table_name="sessoes")
    op.drop_table("sessoes")
    op.drop_index("ix_usuarios_email", table_name="usuarios")
    op.drop_table("usuarios")
