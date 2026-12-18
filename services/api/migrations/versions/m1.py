"""Workspace isolation, immutable plans, durable work and immutable results."""

from alembic import op

revision = "m1"
down_revision = "m0"


def upgrade():
    op.execute("""
    CREATE ROLE hypothiq_app NOLOGIN;
    CREATE TABLE spaces(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),subject text NOT NULL UNIQUE, created_at timestamptz DEFAULT now());
    CREATE TABLE plans(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), workspace_id uuid NOT NULL REFERENCES spaces ON DELETE CASCADE, experiment uuid NOT NULL, version integer NOT NULL, spec jsonb NOT NULL, digest text NOT NULL, created_at timestamptz DEFAULT now(), UNIQUE(workspace_id,id), UNIQUE(workspace_id,experiment,version));
    CREATE TABLE jobs(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), workspace_id uuid NOT NULL, plan_id uuid NOT NULL, key text NOT NULL, payload jsonb NOT NULL, state text NOT NULL DEFAULT 'queued',attempt int NOT NULL DEFAULT 0, lease_until timestamptz, created_at timestamptz DEFAULT now(), UNIQUE(workspace_id,id), UNIQUE(workspace_id,key), FOREIGN KEY(workspace_id,plan_id) REFERENCES plans(workspace_id,id) ON DELETE CASCADE);
    CREATE INDEX pending ON jobs(state,lease_until);
    CREATE TABLE runs(id uuid PRIMARY KEY, workspace_id uuid NOT NULL, snapshot jsonb NOT NULL, result jsonb NOT NULL, created_at timestamptz DEFAULT now(), UNIQUE(workspace_id,id), FOREIGN KEY(workspace_id,id) REFERENCES jobs(workspace_id,id) ON DELETE CASCADE);
    CREATE TABLE reviews(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), workspace_id uuid NOT NULL,run_id uuid NOT NULL, decision jsonb NOT NULL, created_at timestamptz DEFAULT now(), FOREIGN KEY(workspace_id,run_id) REFERENCES runs(workspace_id,id) ON DELETE CASCADE);
    ALTER TABLE spaces ENABLE ROW LEVEL SECURITY;
    CREATE POLICY self ON spaces USING(subject=current_setting('app.subject',true));
    GRANT SELECT,INSERT,DELETE ON spaces TO hypothiq_app;
    """)
    for table in ("plans", "jobs", "runs", "reviews"):
        op.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
        CREATE POLICY scoped ON {table} USING(workspace_id IN (SELECT id FROM spaces));
        GRANT SELECT,INSERT ON {table} TO hypothiq_app;""")
    op.execute("REVOKE INSERT ON runs FROM hypothiq_app")


def downgrade():
    op.execute("DROP TABLE reviews,runs,jobs,plans,spaces; DROP ROLE hypothiq_app")
