"""store short-lived Google OAuth state, nonce and PKCE verifier"""

from alembic import op
import sqlalchemy as sa

revision = "0009_google_oauth_state"
down_revision = "0008_auth_email"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "google_oauth_states",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("state_hash", sa.String(length=128), nullable=False),
        sa.Column("nonce_hash", sa.String(length=128), nullable=False),
        sa.Column("code_verifier", sa.String(length=128), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usado_em", sa.DateTime(timezone=True), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("state_hash", name="uq_google_oauth_states_state_hash"),
    )
    op.create_index("ix_google_oauth_states_state_hash", "google_oauth_states", ["state_hash"])
    op.create_index("ix_google_oauth_states_expira_em", "google_oauth_states", ["expira_em"])


def downgrade() -> None:
    op.drop_index("ix_google_oauth_states_expira_em", table_name="google_oauth_states")
    op.drop_index("ix_google_oauth_states_state_hash", table_name="google_oauth_states")
    op.drop_table("google_oauth_states")
