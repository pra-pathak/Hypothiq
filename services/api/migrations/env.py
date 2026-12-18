from alembic import context

from services.api.app.db import database

with database("MIGRATION_DATABASE_URL").connect() as conn:
    context.configure(connection=conn)
    with context.begin_transaction():
        context.run_migrations()
