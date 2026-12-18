import json
from contextlib import contextmanager
from threading import Event, Thread

from sqlalchemy import text


@contextmanager
def worker_transaction(engine):
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE hypothiq_worker"))
        yield conn


@contextmanager
def heartbeat(engine, params):
    done = Event()

    def renew():
        while not done.wait(60):
            with worker_transaction(engine) as conn:
                update = conn.execute(
                    text("""UPDATE jobs SET lease_until=now()+interval '5 minutes'
                    WHERE workspace_id=:w AND id=:id AND attempt=:attempt AND state='running'"""),
                    params,
                )
                if not update.rowcount:
                    break

    thread = Thread(target=renew, daemon=True)
    thread.start()
    try:
        yield
    finally:
        done.set()
        thread.join(timeout=5)


def tick(engine, process):
    with worker_transaction(engine) as conn:
        job = (
            conn.execute(
                text("""UPDATE jobs SET state=CASE WHEN attempt>=3 THEN 'failed' ELSE 'running' END,
            attempt=attempt+1,lease_until=now()+interval '5 minutes'
            WHERE id=(SELECT id FROM jobs WHERE state='queued' OR (state='running' AND lease_until<now())
            ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING *""")
            )
            .mappings()
            .first()
        )
        if not job or job.state == "failed":
            return False
        spec = conn.execute(
            text("SELECT spec FROM plans WHERE workspace_id=:w AND id=:p"),
            {"w": job.workspace_id, "p": job.plan_id},
        ).scalar_one()
    params = {"w": job.workspace_id, "id": job.id, "attempt": job.attempt}
    try:
        with heartbeat(engine, params):
            snapshot, result = process(spec, job.payload, str(job.workspace_id))
        with worker_transaction(engine) as conn:
            if conn.execute(
                text("""UPDATE jobs SET state='done',payload='{}',lease_until=NULL
                WHERE workspace_id=:w AND id=:id AND attempt=:attempt AND state='running' RETURNING id"""),
                params,
            ).first():
                conn.execute(
                    text("""INSERT INTO runs(workspace_id,id,snapshot,result)
                    VALUES(:w,:id,cast(:s as jsonb),cast(:r as jsonb))"""),
                    dict(
                        **params,
                        s=json.dumps(snapshot, allow_nan=False),
                        r=json.dumps(result, allow_nan=False),
                    ),
                )
    except Exception:  # noqa: BLE001 - transaction boundary, redact payload and retry
        with worker_transaction(engine) as conn:
            conn.execute(
                text("""UPDATE jobs SET state=CASE WHEN attempt>=3 THEN 'failed' ELSE 'queued' END
                WHERE workspace_id=:w AND id=:id AND attempt=:attempt"""),
                params,
            )
    return True
