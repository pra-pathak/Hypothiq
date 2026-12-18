import json
from pathlib import Path

from services.api.app.main import app

Path("apps/web/openapi.json").write_bytes(
    (json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n").encode()
)
