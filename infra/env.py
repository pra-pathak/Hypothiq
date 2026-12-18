import os
from pathlib import Path
from secrets import token_hex

path = Path(".env")
if not path.exists():
    password = token_hex(24)
    port = int(os.getenv("HYPOTHIQ_DB_PORT", "56437"))
    url = f"postgresql+psycopg://hypothiq:{password}@127.0.0.1:{port}/hypothiq"
    with path.open("x") as f:
        f.write(
            Path(".env.example")
            .read_text()
            .replace("POSTGRES_PASSWORD=", "POSTGRES_PASSWORD=" + password)
            .replace("DATABASE_URL=", "DATABASE_URL=" + url)
            .replace("UNIT_HASH_SECRET=", "UNIT_HASH_SECRET=" + token_hex(32))
            .replace("HYPOTHIQ_DB_PORT=56437", f"HYPOTHIQ_DB_PORT={port}")
        )
