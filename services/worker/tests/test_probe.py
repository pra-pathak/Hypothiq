from uuid import uuid4

from services.api.app.db import database
from services.worker.worker.job_store import process_probe


def test_rollback_and_skip_locked():
    engine = database()
    schema = "test_" + uuid4().hex
    with engine.begin() as c:
        c.exec_driver_sql(f"CREATE SCHEMA {schema}")
        c.exec_driver_sql(
            f"CREATE TABLE {schema}.worker_probes (LIKE public.worker_probes INCLUDING ALL)"
        )
        key = c.exec_driver_sql(
            f"INSERT INTO {schema}.worker_probes DEFAULT VALUES RETURNING id"
        ).scalar_one()
    try:
        with engine.connect() as a, engine.connect() as b:
            for conn in (a, b):
                conn.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
            assert process_probe(a) == key
            assert process_probe(b) is None
            a.rollback()
            assert process_probe(b) == key
            assert process_probe(b) is None
    finally:
        with engine.begin() as c:
            c.exec_driver_sql(f"DROP TABLE {schema}.worker_probes")
            c.exec_driver_sql(f"DROP SCHEMA {schema}")
