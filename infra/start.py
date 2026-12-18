"""Bootstrap a local checkout with uv, Docker Compose and Node. No global make needed."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])


def command(*args):
    exe = shutil.which(args[0])
    if not exe:
        raise SystemExit(f"Install {args[0]} and ensure it is on PATH.")
    subprocess.run([exe, *args[1:]], check=True)


if __name__ == "__main__":
    command("uv", "run", "--no-project", "--python", "3.12", "infra/env.py")
    command("uv", "sync", "--locked")
    command("docker", "compose", "up", "-d", "--wait")
    command("uv", "run", "--locked", "alembic", "upgrade", "head")
    command("uv", "run", "--locked", "python", "-m", "evals.scripts.seed")
    command("npm", "--prefix", "apps/web", "ci")
    if "--setup-only" not in sys.argv:
        command("uv", "run", "--locked", "python", "-m", "infra.dev")
