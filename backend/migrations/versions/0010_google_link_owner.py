"""associate Google OAuth state with the authenticated account when linking"""

from alembic import op
import sqlalchemy as sa

revision = "0010_google_link_owner"
down_revision = "0009_google_oauth_state"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("google_oauth_states", sa.Column("usuario_id", sa.Integer(), nullable=True))
    op.create_foreign_key("fk_google_oauth_states_usuario_id", "google_oauth_states", "usuarios", ["usuario_id"], ["id"], ondelete="CASCADE")
    op.create_index("ix_google_oauth_states_usuario_id", "google_oauth_states", ["usuario_id"])


def downgrade() -> None:
    op.drop_index("ix_google_oauth_states_usuario_id", table_name="google_oauth_states")
    op.drop_constraint("fk_google_oauth_states_usuario_id", "google_oauth_states", type_="foreignkey")
    op.drop_column("google_oauth_states", "usuario_id")
