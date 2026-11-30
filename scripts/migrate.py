"""Apply additive migrations to the existing CS2 database only."""

from alembic import command
from alembic.config import Config
from cs2_intelligence.settings import ROOT, Settings
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

url = make_url(Settings().database_url.get_secret_value())
if (url.host, url.port, url.database, url.username) != ("127.0.0.1", 55432, "cs2", "cs2_app"):
    raise SystemExit("Refusing migration outside the isolated CS2 database")
url = url.set(username="cs2_admin", password=(ROOT / ".secrets/database-admin.txt").read_text())
engine = create_engine(url)
try:
    with engine.begin() as connection:
        config = Config(str(ROOT / "alembic.ini"))
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    print("CS2 additive feed migration is at head")
finally:
    engine.dispose()
