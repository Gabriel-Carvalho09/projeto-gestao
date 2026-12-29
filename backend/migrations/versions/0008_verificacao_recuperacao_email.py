"""add email verification, password recovery and Google identity fields

Revision ID: 0008_verificacao_recuperacao_email
Revises: 0007_tipo_desconto_venda
"""
from alembic import op
import sqlalchemy as sa

revision = "0008_verificacao_recuperacao_email"
down_revision = "0007_tipo_desconto_venda"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("usuarios", sa.Column("email_verificado", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("usuarios", sa.Column("google_sub", sa.String(length=255), nullable=True))
    op.create_unique_constraint("uq_usuarios_google_sub", "usuarios", ["google_sub"])
    op.create_table("tokens_autenticacao",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("usuario_id", sa.Integer(), sa.ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False),
        sa.Column("finalidade", sa.String(30), nullable=False),
        sa.Column("token_hash", sa.String(128), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usado_em", sa.DateTime(timezone=True)),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("token_hash", name="uq_tokens_autenticacao_hash"))
    op.create_index("ix_tokens_autenticacao_usuario_id", "tokens_autenticacao", ["usuario_id"])
    op.create_index("ix_tokens_autenticacao_finalidade", "tokens_autenticacao", ["finalidade"])
    op.create_index("ix_tokens_autenticacao_token_hash", "tokens_autenticacao", ["token_hash"])


def downgrade() -> None:
    op.drop_index("ix_tokens_autenticacao_token_hash", table_name="tokens_autenticacao")
    op.drop_index("ix_tokens_autenticacao_finalidade", table_name="tokens_autenticacao")
    op.drop_index("ix_tokens_autenticacao_usuario_id", table_name="tokens_autenticacao")
    op.drop_table("tokens_autenticacao")
    op.drop_constraint("uq_usuarios_google_sub", "usuarios", type_="unique")
    op.drop_column("usuarios", "google_sub")
    op.drop_column("usuarios", "email_verificado")
