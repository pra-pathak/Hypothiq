"""Internal development probes only. No tenant data or executable payloads."""

from alembic import op

revision = "m0"
down_revision = None


def upgrade():
    op.execute("""CREATE TABLE worker_probes (
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        created_at timestamptz NOT NULL DEFAULT now(),
        completed_at timestamptz
    )""")


def downgrade():
    op.drop_table("worker_probes")
