import os
import subprocess
import sys
import time

from dotenv import load_dotenv

load_dotenv()
children: list[subprocess.Popen] = []
try:
    for args in (
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app"],
        [sys.executable, "-m", "services.worker.worker.runner"],
        [
            "node",
            "apps/web/node_modules/next/dist/bin/next",
            "dev",
            "apps/web",
            "--webpack",
            "--port",
            os.getenv("WEB_PORT", "3000"),
            "--hostname",
            "127.0.0.1",
        ],
    ):
        children.append(subprocess.Popen(args))
    while all(child.poll() is None for child in children):
        time.sleep(0.5)
    raise SystemExit("Development process exited")
except KeyboardInterrupt:
    pass
finally:
    for child in children:
        if child.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"], check=False)
            else:
                child.terminate()
