"""Check real isolated DB connectivity and runtime-role restrictions."""

from cs2_intelligence.api import create_app
from cs2_intelligence.settings import Settings
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

settings = Settings()
engine = create_engine(settings.database_url.get_secret_value())
with engine.connect() as connection:
    role = connection.execute(
        text("SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname=current_user")
    ).one()
    assert tuple(role) == (False, False, False)
    assert not connection.scalar(
        text("SELECT has_schema_privilege(current_user,'public','CREATE')")
    )
engine.dispose()
with TestClient(create_app(settings), base_url="http://127.0.0.1") as client:
    response = client.get(
        "/health/ready",
        headers={"Authorization": f"Bearer {settings.api_token.get_secret_value()}"},
    )
    assert response.status_code == 200, response.status_code
print("PASS: real PostgreSQL connectivity, restricted runtime role, authenticated readiness")
