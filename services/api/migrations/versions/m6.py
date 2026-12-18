"""Restrict work claims and completion to a queue role."""

from alembic import op

revision = "m6"
down_revision = "m1"


def upgrade():
    op.execute("""
    CREATE ROLE hypothiq_worker NOLOGIN;
    GRANT SELECT ON jobs TO hypothiq_worker;
    GRANT UPDATE(state,attempt,lease_until,payload) ON jobs TO hypothiq_worker;
    GRANT SELECT(workspace_id,id,spec) ON plans TO hypothiq_worker;
    GRANT INSERT ON runs TO hypothiq_worker;
    CREATE POLICY worker_jobs ON jobs TO hypothiq_worker USING(true);
    CREATE POLICY worker_plans ON plans FOR SELECT TO hypothiq_worker USING(true);
    CREATE POLICY worker_output ON runs FOR INSERT TO hypothiq_worker WITH CHECK(true);
    """)
    for table in ("plans", "jobs", "runs", "reviews"):
        op.execute(f"ALTER POLICY scoped ON {table} TO hypothiq_app")


def downgrade():
    for table in ("plans", "jobs", "runs", "reviews"):
        op.execute(f"ALTER POLICY scoped ON {table} TO PUBLIC")
    op.execute("""
    DROP POLICY worker_jobs ON jobs;
    DROP POLICY worker_plans ON plans;
    DROP POLICY worker_output ON runs;
    REVOKE ALL ON jobs,plans,runs FROM hypothiq_worker;
    DROP ROLE hypothiq_worker;
    """)
