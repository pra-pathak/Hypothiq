from sqlalchemy import Connection


def process_probe(conn: Connection):
    """One transaction owns the lock and completion. Disconnect rolls both back."""
    return conn.exec_driver_sql("""
        UPDATE worker_probes SET completed_at=clock_timestamp()
        WHERE id = (SELECT id FROM worker_probes WHERE completed_at IS NULL
                    ORDER BY created_at,id LIMIT 1 FOR UPDATE SKIP LOCKED)
        RETURNING id
    """).scalar()
