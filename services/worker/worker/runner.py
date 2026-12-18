import time

from sqlalchemy.exc import OperationalError

from services.api.app.db import database

from .job_store import process_probe
from .queue import tick
from .stages import process


def run():
    engine = database()
    print("Hypothiq worker polling for development probes", flush=True)
    while True:
        try:
            if tick(engine, process):
                continue
            with engine.begin() as conn:
                if process_probe(conn):
                    continue
        except OperationalError:
            print("Database unavailable, retrying", flush=True)
            time.sleep(4)
        time.sleep(1)


if __name__ == "__main__":
    run()
