"""scope payment idempotency and persist rate-limit buckets"""

from alembic import op
import sqlalchemy as sa

revision = "0011_security_hardening"
down_revision = "0010_google_link_owner"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("pagamentos") as batch:
        batch.drop_constraint("pagamentos_chave_idempotencia_key", type_="unique")
    op.create_index(
        "uq_pagamentos_venda_id_chave_idempotencia", "pagamentos",
        ["venda_id", "chave_idempotencia"], unique=True,
        postgresql_where=sa.text("chave_idempotencia IS NOT NULL"),
        sqlite_where=sa.text("chave_idempotencia IS NOT NULL"),
    )
    op.create_table(
        "rate_limit_buckets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("chave_hash", sa.String(length=128), nullable=False),
        sa.Column("contador", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("janela_inicia_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("chave_hash", name="uq_rate_limit_buckets_chave_hash"),
    )
    op.create_index("ix_rate_limit_buckets_chave_hash", "rate_limit_buckets", ["chave_hash"])
    op.create_index("ix_rate_limit_buckets_expira_em", "rate_limit_buckets", ["expira_em"])


def downgrade() -> None:
    op.drop_index("ix_rate_limit_buckets_expira_em", table_name="rate_limit_buckets")
    op.drop_index("ix_rate_limit_buckets_chave_hash", table_name="rate_limit_buckets")
    op.drop_table("rate_limit_buckets")
    op.drop_index("uq_pagamentos_venda_id_chave_idempotencia", table_name="pagamentos")
    with op.batch_alter_table("pagamentos") as batch:
        batch.create_unique_constraint("uq_pagamentos_chave_idempotencia", ["chave_idempotencia"])
