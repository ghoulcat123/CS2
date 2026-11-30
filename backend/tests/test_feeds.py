"""All responses and matches here are SYNTHETIC fixtures, never provider evidence."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
from cs2_intelligence.providers.grid import GridAdapter, ProviderError, select_fields
from cs2_intelligence.providers.storage import (
    capture,
    field_paths,
    jobs,
    metadata,
    observations,
    observations_as_of,
    source_health,
)
from cs2_intelligence.providers.sync import lifecycle, sync_window, validate_counters
from cs2_intelligence.sports.contracts import PermissionRecord
from pydantic import SecretStr
from sqlalchemy import create_engine, func, select

T = datetime(2026, 1, 1, tzinfo=UTC)


def client_for(responses, sleeps):
    iterator = iter(responses)

    def handle(request):
        assert request.headers["x-api-key"] == "synthetic-secret"
        assert request.url.host == "api-op.grid.gg"
        return next(iterator)

    return GridAdapter(
        SecretStr("synthetic-secret"),
        "fixture-title",
        client=httpx.Client(transport=httpx.MockTransport(handle)),
        sleep=sleeps.append,
    )


@pytest.mark.parametrize("status", [401, 403, 302, 400])
def test_transport_never_retries_access_or_redirects(status):
    adapter = client_for([httpx.Response(status, text="synthetic-secret")], [])
    with pytest.raises(ProviderError) as exc:
        adapter.query("central", "{}")
    assert "synthetic-secret" not in str(exc.value)


def test_retries_rate_limit_and_server_failure():
    sleeps = []
    adapter = client_for(
        [
            httpx.Response(429, headers={"Retry-After": "20"}),
            httpx.Response(503),
            httpx.Response(200, json={"data": {"ok": True}}),
        ],
        sleeps,
    )
    assert adapter.query("central", "{}") == {"ok": True}
    assert 20 in sleeps and sleeps.count(11) == 3


def test_long_retry_after_defers_instead_of_violating_limit():
    adapter = client_for([httpx.Response(429, headers={"Retry-After": "120"})], [])
    with pytest.raises(ProviderError, match="retry_deferred"):
        adapter.query("central", "{}")


@pytest.mark.parametrize("body", [{"data": {}, "errors": [{"message": "secret"}]}, [], {}])
def test_partial_graphql_rejected(body):
    adapter = client_for([httpx.Response(200, json=body)], [])
    with pytest.raises(ProviderError, match="graphql_failed_or_partial"):
        adapter.query("central", "{}")


def test_schema_selection_does_not_guess_fields():
    schema = {
        "types": [
            {"name": "Boolean", "kind": "SCALAR"},
            {
                "name": "State",
                "fields": [
                    {"name": "started", "args": [], "type": {"kind": "SCALAR", "name": "Boolean"}},
                    {
                        "name": "finished",
                        "args": [
                            {"name": "needed", "defaultValue": None, "type": {"kind": "NON_NULL"}}
                        ],
                        "type": {"name": "Boolean"},
                    },
                ],
            },
        ]
    }
    assert (
        select_fields(schema, "State", {"started": None, "finished": None, "secret": None})
        == "started"
    )


@pytest.fixture
def engine():
    engine = create_engine("sqlite://")
    metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def grant():
    return PermissionRecord(
        permission_id="synthetic",
        provider="grid",
        evidence_reference="test://fixture",
        evidence_sha256="a" * 64,
        reviewed_by="test",
        reviewed_at=T,
        allowed_uses=frozenset({"automatic_api", "retain_raw", "retain_derived"}),
    )


def page(cursor=None):
    return {
        "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
        "edges": [
            {
                "node": {
                    "id": "synthetic-series",
                    "startTimeScheduled": T.isoformat(),
                    "title": {"id": "fixture-title", "nameShortened": "cs2"},
                    "tournament": {"id": "fixture-tournament"},
                }
            }
        ],
    }


class FakeAdapter:
    def __init__(self, pages, fail=False):
        self.pages, self.fail, self.cursors = iter(pages), fail, []

    def page(self, start, end, cursor):
        self.cursors.append(cursor)
        return next(self.pages)

    def state(self, series_id):
        if self.fail:
            raise ProviderError("state_unavailable")
        return {"started": True, "finished": False, "teams": [{"kills": 1}]}


def run(engine, adapter, grant, **kwargs):
    return sync_window(
        engine,
        adapter,
        T,
        T + timedelta(hours=1),
        grant,
        {"fixture-tournament"},
        "fixture-title",
        **kwargs,
    )


def test_resume_commits_page_and_skips_duplicate_payload(engine, grant):
    first = run(engine, FakeAdapter([page("next")]), grant, max_pages=1)
    assert first["status"] == "partial_resume_required"
    second_adapter = FakeAdapter([page()])
    second = run(engine, second_adapter, grant)
    assert second_adapter.cursors == ["next"]
    assert second["new_observations"] == 0
    with engine.connect() as c:
        assert c.scalar(select(func.count()).select_from(observations)) == 2
        assert source_health(c)["training_ready"] is False


def test_failed_page_does_not_advance_or_publish_partial_data(engine, grant):
    with pytest.raises(ProviderError):
        run(engine, FakeAdapter([page("next")], fail=True), grant)
    with engine.connect() as c:
        assert c.scalar(select(func.count()).select_from(observations)) == 0
        job = c.execute(select(jobs)).mappings().one()
        assert job["cursor"] is None and job["last_error"] == "state_unavailable"


def test_cursor_cycle_rejected(engine, grant):
    with pytest.raises(ProviderError, match="cursor"):
        run(engine, FakeAdapter([page("same"), page("same")]), grant)


def test_other_sport_rejected(engine, grant):
    other = page()
    other["edges"][0]["node"]["title"]["nameShortened"] = "dota2"
    with pytest.raises(ProviderError, match="sport_mismatch"):
        run(engine, FakeAdapter([other]), grant)


def test_unknown_competition_not_labeled_professional(engine, grant):
    other = page()
    other["edges"][0]["node"]["tournament"]["id"] = "unknown"
    assert run(engine, FakeAdapter([other]), grant)["new_observations"] == 0


def test_revision_reversion_and_point_in_time_availability(engine):
    with engine.begin() as c:
        for day, kills in [(1, 1), (2, 2), (3, 1)]:
            capture(
                c,
                source_id="fixture",
                stream="state",
                payload={"kills": kills},
                scheduled_at=T,
                observed_at=T + timedelta(days=day),
                permission_id="test",
                version="test",
                lifecycle="provider_finished",
            )
        before = observations_as_of(c, T + timedelta(days=1))
        assert before == []  # strict cutoff, never backdated to match date
        assert observations_as_of(c, T + timedelta(days=2, seconds=1))[0]["payload"] == {"kills": 2}
        assert observations_as_of(c, T + timedelta(days=3, seconds=1))[0]["payload"] == {"kills": 1}
        assert c.scalar(select(func.count()).select_from(observations)) == 3
        assert not any(
            row["training_eligible"] for row in observations_as_of(c, T + timedelta(days=4))
        )


@pytest.mark.parametrize(
    "state", [{}, {"started": False, "finished": True}, {"started": "true", "finished": False}]
)
def test_live_state_validation(state):
    with pytest.raises(ProviderError):
        lifecycle(state)


def test_finished_does_not_mean_validated():
    assert lifecycle({"started": True, "finished": True}) == "provider_finished"


@pytest.mark.parametrize("value", [-1, True, "1", 1.5])
def test_stat_counter_types(value):
    with pytest.raises(ProviderError, match="invalid_stat"):
        validate_counters({"teams": [{"players": [{"kills": value}]}]})


def test_empty_database_never_claims_connected(engine):
    with engine.connect() as c:
        status = source_health(c)
    assert status["status"] == "never_retrieved" and status["stale"]
    assert status["last_success_at"] is None
    assert field_paths({"players": [{"headshots": None}]}) == {
        "players",
        "players[].headshots (null)",
    }


def test_feed_status_endpoint_is_authenticated_and_redacts_database_error():
    from cs2_intelligence.api import create_app
    from cs2_intelligence.settings import Settings
    from fastapi.testclient import TestClient

    token = "synthetic-test-token-" + "x" * 32
    settings = Settings(
        _env_file=None,
        api_token=token,
        database_url="postgresql+psycopg://test:secret@127.0.0.1:1/test",
    )
    with TestClient(create_app(settings), base_url="http://127.0.0.1") as client:
        assert client.get("/v1/data-sources").status_code == 401
        response = client.get("/v1/data-sources", headers={"Authorization": "Bearer " + token})
        assert response.status_code == 503
        assert "secret" not in response.text
