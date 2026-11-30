"""Real PostgreSQL transaction test; SYNTHETIC rows always rolled back."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from cs2_intelligence.api import create_app
from cs2_intelligence.providers.storage import capture, observations, observations_as_of
from cs2_intelligence.settings import Settings
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, text

engine = create_engine(Settings().database_url.get_secret_value())
try:
    with engine.connect() as conn:
        for table in ("feed_observations", "feed_refresh_requests"):
            assert not conn.scalar(
                text("SELECT has_table_privilege(current_user,:table,'UPDATE')"), {"table": table}
            )
            assert not conn.scalar(
                text("SELECT has_table_privilege(current_user,:table,'DELETE')"), {"table": table}
            )
        original = conn.scalar(select(func.count()).select_from(observations))
        conn.rollback()
        transaction = conn.begin()
        try:
            now = datetime.now(UTC)
            identity = "synthetic-rollback-" + uuid4().hex
            args = dict(
                source_id=identity,
                stream="state",
                payload={"test_fixture": True},
                scheduled_at=now - timedelta(days=1),
                observed_at=now,
                permission_id="synthetic-no-license",
                version="test",
                lifecycle="live",
            )
            assert capture(conn, **args)
            assert not capture(conn, **args)
            assert not any(r["source_id"] == identity for r in observations_as_of(conn, now))
        finally:
            transaction.rollback()
        assert conn.scalar(select(func.count()).select_from(observations)) == original
    settings = Settings()
    with TestClient(create_app(settings), base_url="http://127.0.0.1") as client:
        response = client.get(
            "/v1/data-sources",
            headers={"Authorization": "Bearer " + settings.api_token.get_secret_value()},
        )
        assert response.status_code == 200
        assert response.json()["sources"][0]["observations"] == original
    print(
        "PASS: real PostgreSQL append-only privileges, idempotence, cutoff, rollback; "
        "no test rows retained"
    )
finally:
    engine.dispose()
