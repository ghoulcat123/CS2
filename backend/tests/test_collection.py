"""Synthetic adapter/scheduler/security regressions. No real provider requests."""

import hashlib
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from cs2_intelligence.api import create_app
from cs2_intelligence.providers.budget import Budget, Deferred
from cs2_intelligence.providers.cito import CitoAdapter, endpoint, validate_body
from cs2_intelligence.providers.collection_store import accounts, cache, queue, requests
from cs2_intelligence.providers.coordinator import (
    CitoWorker,
    diagnostics,
    enqueue,
    step,
    worker_lock,
)
from cs2_intelligence.providers.grid import GridAdapter, ProviderError
from cs2_intelligence.providers.safety import read_response, retry_seconds, strict_json
from cs2_intelligence.providers.storage import capture, metadata, observations, source_health
from cs2_intelligence.settings import Settings
from cs2_intelligence.sports.contracts import PermissionRecord
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine, func, select, update
from sqlalchemy.exc import IntegrityError

T = datetime(2026, 11, 1, tzinfo=UTC)


class Clock:
    value = T

    def __call__(self):
        return self.value

    def sleep(self, seconds):
        self.value += timedelta(seconds=seconds)


@pytest.fixture
def system():
    engine = create_engine("sqlite://")
    metadata.create_all(engine)
    clock = Clock()
    budget = Budget(engine, "synthetic-account", clock)
    budget.configure("cito", 500, T + timedelta(days=30))
    yield engine, clock, budget
    engine.dispose()


def grant():
    return PermissionRecord(
        permission_id="synthetic",
        provider="cito",
        reviewed_by="test",
        evidence_reference="test://not-a-license",
        evidence_sha256=hashlib.sha256(b"test").hexdigest(),
        reviewed_at=T - timedelta(days=1),
        allowed_uses={"automatic_api", "retain_raw", "retain_derived"},
    )


def adapter(system, responses, permission=None):
    _, clock, budget = system
    iterator = iter(responses)

    def handle(request):
        assert request.url.host == "api.citoapi.com"
        assert request.url.scheme == "https"
        assert request.method == "GET"
        return next(iterator)

    return CitoAdapter(
        SecretStr("synthetic-private-key"),
        permission or grant(),
        b"test",
        budget,
        enabled=True,
        client=httpx.Client(transport=httpx.MockTransport(handle)),
        sleep=clock.sleep,
    )


def match():
    return {
        "id": "cs2-match-1",
        "eventId": "cs2-event-1",
        "startsAt": T.isoformat(),
        "status": "completed",
        "lastSyncedAt": T.isoformat(),
    }


def envelope(rows=None, more=False):
    return {"success": True, "data": [match()] if rows is None else rows, "meta": {"hasNext": more}}


def seed(engine, now=T, kind="today", stream="match_status"):
    with engine.begin() as conn:
        return enqueue(
            conn,
            provider="cito",
            sport="cs2",
            account="synthetic-account",
            kind=kind,
            stream=stream,
            scope="cs2-event-1",
            arguments={"eventId": "cs2-event-1"},
            bucket="baseline",
            priority=0,
            now=now,
        )


def test_crashed_reservation_persists_after_restart(system):
    engine, clock, budget = system
    budget.reserve("baseline")
    clock.sleep(7)
    Budget(engine, "synthetic-account", clock).reserve("baseline")
    with engine.connect() as conn:
        assert conn.scalar(select(accounts.c.remaining)) == 498
        assert conn.scalar(select(func.count()).select_from(requests)) == 2
    with pytest.raises(IntegrityError):
        budget.configure("cito", 500, T + timedelta(days=30))


def test_priority_allocation_and_safety_reserve(system):
    engine, _, budget = system
    with engine.begin() as conn:
        conn.execute(update(accounts).values(used={"backfill": 80}))
    with pytest.raises(Deferred, match="allocation"):
        budget.reserve("backfill")
    budget.reserve("baseline")
    with engine.begin() as conn:
        conn.execute(update(accounts).values(remaining=50, not_before=T))
    with pytest.raises(Deferred, match="reserve"):
        budget.reserve("detail")


def test_no_calendar_reset_or_clock_rollback(system):
    _, clock, budget = system
    budget.reserve("baseline")
    clock.value = T - timedelta(seconds=1)
    with pytest.raises(Deferred, match="clock"):
        budget.reserve("baseline")
    clock.value = T + timedelta(days=30)
    with pytest.raises(Deferred, match="confirmation"):
        budget.reserve("baseline")
    budget.confirm_reset(499, clock.value + timedelta(days=30))
    budget.reserve("baseline")


def test_health_headers_confirm_quota_and_reset(system):
    engine, clock, _ = system
    clock.value = T + timedelta(days=30)
    api = adapter(
        system,
        [
            httpx.Response(
                200,
                json={"key": {"valid": True}},
                headers={
                    "X-RateLimit-Monthly-Remaining": "480",
                    "X-RateLimit-Monthly-Reset": str(
                        int((clock.value + timedelta(days=30)).timestamp())
                    ),
                },
            )
        ],
    )
    assert api.fetch("health", {}, "health")["quota_confirmed"]
    with engine.connect() as conn:
        assert conn.scalar(select(accounts.c.remaining)) == 480
        assert conn.scalar(select(requests.c.cost)) == 0


@pytest.mark.parametrize("status", [401, 403])
def test_access_failure_suspends_account(system, status):
    api = adapter(system, [httpx.Response(status, text="synthetic-private-key")])
    with pytest.raises(Deferred, match="suspended"):
        api.fetch("today", {}, "baseline")
    with pytest.raises(Deferred, match="suspended"):
        api.fetch("today", {}, "baseline")


def test_429_persists_retry_after_and_consumes_reservation(system):
    engine, clock, _ = system
    api = adapter(system, [httpx.Response(429, headers={"Retry-After": "600"})])
    with pytest.raises(Deferred) as error:
        api.fetch("today", {}, "baseline")
    assert error.value.until == clock.value + timedelta(seconds=600)
    with engine.connect() as conn:
        assert conn.scalar(select(accounts.c.remaining)) == 499
    with pytest.raises(Deferred, match="rate_wait"):
        api.fetch("today", {}, "baseline")


def test_304_only_refunds_verified_cache_and_never_backdates(system):
    engine, clock, budget = system
    api = adapter(
        system,
        [httpx.Response(200, json=envelope(), headers={"ETag": 'W/"test"'}), httpx.Response(304)],
    )
    first = api.fetch("today", {}, "baseline")
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(cache)) == 0
    with engine.begin() as conn:
        api.accept_cache(conn, first)
    clock.sleep(10)
    second = api.fetch("today", {}, "baseline")
    assert second["unchanged"] and second["observed_at"] == first["observed_at"]
    with engine.connect() as conn:
        assert conn.scalar(select(accounts.c.remaining)) == 499
        ticket = (
            conn.execute(select(requests).order_by(requests.c.reserved_at.desc()))
            .mappings()
            .first()
        )
    budget.settle(ticket["id"], 304, {}, unchanged=True)
    with engine.connect() as conn:
        assert conn.scalar(select(accounts.c.remaining)) == 499  # no double refund


def test_304_without_cache_is_rejected(system):
    with pytest.raises(ValueError, match="304_without"):
        adapter(system, [httpx.Response(304)]).fetch("today", {}, "baseline")


@pytest.mark.parametrize(
    "args",
    [
        ("match", {"id": "../health"}),
        ("match", {"id": "https://evil.invalid"}),
        ("today", {"include": "player_props"}),
        ("today", {"page": 0}),
        ("today", {"eventId": "unknown"}),
        ("live", {"page": 1}),
        ("stream", {}),
    ],
)
def test_endpoint_allowlist_and_known_cost_only(args):
    with pytest.raises(ValueError):
        endpoint(*args)


@pytest.mark.parametrize(
    "raw",
    [
        b'{"kills":1,"kills":9}',
        b'{"kills":NaN}',
        b'{"kills":1e999}',
        b"[" * 33 + b"]" * 33,
        b'{"x":}',
        b"x" * 2_000_001,
    ],
)
def test_untrusted_json_rejected(raw):
    with pytest.raises(ValueError):
        strict_json(raw)


def test_compressed_body_rejected_before_decoding():
    with pytest.raises(ValueError, match="compressed"):
        read_response(httpx.Response(200, headers={"content-encoding": "gzip"}, content=b""))


@pytest.mark.parametrize("value", ["NaN", "inf", "-1", "invalid"])
def test_bad_retry_after_rejected(value):
    with pytest.raises(ValueError):
        retry_seconds(value, T)


def test_date_retry_after():
    assert retry_seconds("Sun, 01 Nov 2026 00:01:00 GMT", T) == 60


def test_grid_size_bound_preserves_redaction():
    api = GridAdapter(
        SecretStr("synthetic"),
        "test",
        sleep=lambda _: None,
        client=httpx.Client(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, content=b"x" * 2_000_001))
        ),
    )
    with pytest.raises(ProviderError, match="response_too_large"):
        api.query("central", "{}")


def test_false_envelope_and_counter_poisoning():
    with pytest.raises(ValueError):
        validate_body({"success": "true", "data": []}, "today")
    with pytest.raises(ValueError, match="headshots"):
        validate_body(
            {
                "success": True,
                "data": [{"mapId": "map", "playerId": "player", "kills": 2, "headshots": 3}],
            },
            "players",
        )
    result = validate_body(
        {
            "success": True,
            "data": [{"mapId": "map", "playerId": "player", "kills": 0, "headshots": None}],
        },
        "players",
    )
    assert result["data"][0]["kills"] == 0
    assert result["data"][0]["headshots"] is None
    assert "assists" not in result["data"][0]


def test_six_hour_schedule_missed_windows_and_stream_freshness(system):
    engine, clock, _ = system
    identity = seed(engine, T - timedelta(hours=18))
    api = adapter(system, [httpx.Response(200, json=envelope())])
    result = step(engine, {("cito", "cs2"): CitoWorker(api, {"cs2-event-1"})}, now=clock)
    assert result[0]["status"] == "complete"
    with engine.connect() as conn:
        row = conn.execute(select(queue).where(queue.c.id == identity)).mappings().one()
        assert row["missed_windows"] == 3
        assert row["next_due"].replace(tzinfo=UTC) == T + timedelta(hours=6)
        status = diagnostics(conn, T + timedelta(hours=12, seconds=1))
        selected = next(x for x in status["streams"] if x["id"] == identity)
        assert selected["stale"]
        stats = [x for x in status["streams"] if x["stream"] == "player_statistics"]
        assert all(x["last_successful_check"] is None for x in stats)
        assert not conn.scalar(select(observations.c.training_eligible))


def test_failed_page_does_not_advance_cache_or_checkpoint(system):
    engine, clock, _ = system
    identity = seed(engine)
    wrong = match() | {"eventId": "cs2-event-999"}
    api = adapter(system, [httpx.Response(200, json=envelope([wrong]), headers={"ETag": "test"})])
    step(engine, {("cito", "cs2"): CitoWorker(api, {"cs2-event-1"})}, now=clock)
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(observations)) == 0
        assert conn.scalar(select(func.count()).select_from(cache)) == 0
        row = conn.execute(select(queue).where(queue.c.id == identity)).mappings().one()
        assert row["checkpoint"] == {} and row["last_success"] is None


def test_pagination_resume_and_repeated_page_rejected(system):
    engine, clock, _ = system
    identity = seed(engine)
    api = adapter(
        system,
        [
            httpx.Response(200, json=envelope(more=True)),
            httpx.Response(200, json=envelope(more=True)),
        ],
    )
    worker = CitoWorker(api, {"cs2-event-1"})
    step(engine, {("cito", "cs2"): worker}, now=clock, max_jobs=1)
    with engine.begin() as conn:
        row = conn.execute(select(queue).where(queue.c.id == identity)).mappings().one()
        assert row["checkpoint"]["page"] == 2 and row["last_success"] is None
        # Simulate restart during page 2 without touching other watchlist jobs.
        conn.execute(update(queue).where(queue.c.id != identity).values(state="paused"))
        conn.execute(update(queue).where(queue.c.id == identity).values(state="running"))
    clock.sleep(61)
    result = step(engine, {("cito", "cs2"): worker}, now=clock, max_jobs=1)
    assert result[0]["status"] == "deferred"
    with engine.connect() as conn:
        assert conn.scalar(select(queue.c.checkpoint).where(queue.c.id == identity))["page"] == 2


def test_source_health_is_provider_scoped(system):
    engine, _, _ = system
    with engine.begin() as conn:
        capture(
            conn,
            provider="cito",
            sport="cs2",
            source_id="synthetic",
            stream="maps",
            payload={},
            scheduled_at=T,
            observed_at=T,
            permission_id="test",
            version="test",
            lifecycle="live",
        )
        assert source_health(conn, T, provider="grid")["observations"] == 0
        assert source_health(conn, T, provider="cito")["observations"] == 1


def test_worker_does_not_fake_postgres_concurrency(system):
    with pytest.raises(ValueError, match="postgresql"):
        with worker_lock(system[0]):
            pass


def test_local_api_boundary_and_no_key_echo():
    config = Settings(
        _env_file=None,
        api_token="synthetic-" + "x" * 40,
        database_url="postgresql+psycopg://test:secret@127.0.0.1:1/test",
    )
    with TestClient(create_app(config), base_url="http://127.0.0.1") as client:
        assert client.get("/health/live", headers={"host": "evil.invalid"}).status_code == 400
        assert (
            client.get("/health/live", headers={"origin": "https://evil.invalid"}).status_code
            == 403
        )
        assert client.request("GET", "/health/live", content=b"unexpected").status_code == 413
        assert client.get("/health/live?extra=1").status_code == 422
        response = client.get("/v1/system", headers={"Authorization": "Bearer " + "s" * 2000})
        assert response.status_code == 401 and "sss" not in response.text
        assert client.get("/health/live").headers["cache-control"] == "no-store"


def test_settings_validation_hides_input():
    with pytest.raises(ValueError) as error:
        Settings(_env_file=None, api_token="secret-not-to-print", database_url="secret-url")
    assert "secret-not-to-print" not in str(error.value)


def test_budget_cannot_use_another_provider_account(system):
    with pytest.raises(Deferred, match="provider_mismatch"):
        system[2].reserve("baseline", provider="grid")


def test_unconfigured_provider_cannot_starve_configured_work(system):
    from cs2_intelligence.providers.collection_store import events

    engine, clock, _ = system
    with engine.begin() as conn:
        enqueue(
            conn,
            provider="future_tt",
            sport="table_tennis",
            account="other",
            kind="matches",
            stream="match_status",
            scope="test",
            arguments={},
            bucket="baseline",
            priority=0,
            now=T - timedelta(days=1),
        )
    seed(engine)
    api = adapter(system, [httpx.Response(200, json=envelope())])
    result = step(
        engine, {("cito", "cs2"): CitoWorker(api, {"cs2-event-1"})}, now=clock, max_jobs=1
    )
    assert result[0]["status"] == "complete"
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(events)) == 1


def test_asof_reader_fails_instead_of_returning_truncated_dataset(system):
    from cs2_intelligence.providers.storage import observations_as_of

    with system[0].begin() as conn:
        for identity in ("first", "second"):
            capture(
                conn,
                source_id=identity,
                stream="test",
                payload={},
                scheduled_at=T,
                observed_at=T,
                permission_id="test",
                version="test",
                lifecycle="live",
            )
        with pytest.raises(ValueError, match="no_partial_training_dataset"):
            observations_as_of(conn, T + timedelta(seconds=1), limit=1)


def test_grid_permission_is_rechecked_before_network():
    def deny():
        raise ValueError("expired")

    def unexpected(_):
        raise AssertionError("request sent after permission expired")

    api = GridAdapter(
        SecretStr("test"),
        "test",
        client=httpx.Client(transport=httpx.MockTransport(unexpected)),
        sleep=lambda _: None,
        authorize=deny,
    )
    with pytest.raises(ValueError, match="expired"):
        api.query("central", "test")


def test_backfill_completion_is_not_polled_again(system):
    engine, clock, _ = system
    identity = seed(engine, kind="past", stream="historical_records")
    api = adapter(system, [httpx.Response(200, json=envelope([]))])
    step(engine, {("cito", "cs2"): CitoWorker(api, {"cs2-event-1"})}, now=clock)
    with engine.connect() as conn:
        assert conn.scalar(select(queue.c.state).where(queue.c.id == identity)) == "complete"
        assert conn.scalar(select(queue.c.last_record).where(queue.c.id == identity)) is None


def test_access_denial_pauses_grid_job(system):
    engine, clock, _ = system

    class Denied:
        def collect(self, job, now):
            raise ProviderError("access_denied")

    with engine.begin() as conn:
        identity = enqueue(
            conn,
            provider="grid",
            sport="cs2",
            account="grid",
            kind="window",
            stream="match_status",
            scope="test",
            arguments={},
            bucket="baseline",
            priority=0,
            now=T,
        )
    step(engine, {("grid", "cs2"): Denied()}, now=clock)
    with engine.connect() as conn:
        assert conn.scalar(select(queue.c.state).where(queue.c.id == identity)) == "paused"


def test_unbounded_retry_after_is_rejected(system):
    api = adapter(system, [httpx.Response(429, headers={"Retry-After": "1e300"})])
    with pytest.raises(ValueError, match="invalid_retry_horizon"):
        api.fetch("today", {"eventId": "cs2-event-1"}, "baseline")


def test_malformed_health_key_is_rejected(system):
    api = adapter(system, [httpx.Response(200, json={"key": []})])
    with pytest.raises(ValueError, match="invalid_authenticated_health"):
        api.fetch("health", {}, "health")


def test_slow_small_chunks_cannot_hide_response_deadline(monkeypatch):
    from cs2_intelligence.providers import safety

    times = iter([0, 1, 99])
    monkeypatch.setattr(safety.time, "monotonic", lambda: next(times))

    class Slow(httpx.SyncByteStream):
        def __iter__(self):
            yield b"a"
            yield b"b"

    with pytest.raises(ValueError, match="response_deadline"):
        read_response(httpx.Response(200, stream=Slow()), seconds=35)
