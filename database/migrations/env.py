from alembic import context

# Connection supplied in memory by scripts/migrate.py, never written into alembic.ini.
connection = context.config.attributes.get("connection")
if connection is None:
    raise RuntimeError("Run scripts/migrate.py with the isolated project admin connection")
context.configure(connection=connection)
with context.begin_transaction():
    context.run_migrations()
