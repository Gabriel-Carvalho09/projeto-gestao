"""bind Google account-link attempts to the originating session"""

from alembic import op
import sqlalchemy as sa

revision = "0012_google_state_session"
down_revision = "0011_security_hardening"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("google_oauth_states", sa.Column("sessao_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_google_oauth_states_sessao_id", "google_oauth_states", "sessoes",
        ["sessao_id"], ["id"], ondelete="CASCADE",
    )
    op.create_index("ix_google_oauth_states_sessao_id", "google_oauth_states", ["sessao_id"])


def downgrade() -> None:
    op.drop_index("ix_google_oauth_states_sessao_id", table_name="google_oauth_states")
    op.drop_constraint("fk_google_oauth_states_sessao_id", "google_oauth_states", type_="foreignkey")
    op.drop_column("google_oauth_states", "sessao_id")
