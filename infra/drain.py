"""Drain bounded local jobs for browser acceptance tests."""

from services.api.app.workspace import db
from services.worker.worker.queue import tick
from services.worker.worker.stages import process

if __name__ == "__main__":
    for _ in range(10):
        if not tick(db, process):
            break
