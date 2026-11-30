"""Synthetic failure cases; these fixtures are not historical sports data."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
from cs2_intelligence.providers.free_samples import (
    EO_BASE,
    SampleReader,
    digest,
    inspect_cs2,
    inspect_tt,
    inventory,
)
from cs2_intelligence.sports.contracts import PermissionRecord


def permission(**changes):
    values = dict(
        permission_id="synthetic-test-only",
        provider="esportsodds_sample",
        evidence_reference="https://example.invalid/test",
        evidence_sha256=digest(b"synthetic evidence"),
        reviewed_by="test",
        reviewed_at=datetime.now(UTC) - timedelta(minutes=1),
        allowed_uses={"automatic_api", "evaluate", "retain_raw", "retain_derived"},
    )
    return PermissionRecord(**(values | changes))


def reader(tmp_path, handler, grant=None):
    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)
    return SampleReader(
        "esportsodds_sample",
        grant or permission(),
        b"synthetic evidence",
        tmp_path / "run",
        client,
        sleep=lambda _: None,
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"provider": "tt_elo_sample"},
        {"allowed_uses": {"evaluate"}},
        {"evidence_sha256": "0" * 64},
        {"expires_at": datetime.now(UTC) - timedelta(seconds=1)},
    ],
)
def test_permission_failures_before_network(tmp_path, changes):
    with pytest.raises(ValueError):
        reader(tmp_path, lambda _: pytest.fail("network forbidden"), permission(**changes))
    assert not (tmp_path / "run").exists()


@pytest.mark.parametrize(
    "url",
    [
        "http://api.esportsodds.gg/v1/cs2/coverage",
        "https://api.esportsodds.gg.evil.invalid/v1/cs2/coverage",
        f"{EO_BASE}/matches/upcoming",
        f"{EO_BASE}/matches/00000000-0000-0000-0000-000000000000/stats",
    ],
)
def test_scope_never_expands(tmp_path, url):
    item = reader(tmp_path, lambda _: pytest.fail("network forbidden"))
    with pytest.raises(ValueError, match="scope"):
        item.get(url)


@pytest.mark.parametrize("status", [301, 401, 403])
def test_access_or_redirect_stops(tmp_path, status):
    item = reader(
        tmp_path, lambda _: httpx.Response(status, headers={"Location": "https://evil.invalid"})
    )
    with pytest.raises(ValueError, match="stopped"):
        item.get(f"{EO_BASE}/coverage")
    assert item.requests == 1
    assert item.observations == []


def test_retry_after_long_wait_defers(tmp_path):
    item = reader(tmp_path, lambda _: httpx.Response(429, headers={"Retry-After": "86400"}))
    with pytest.raises(ValueError, match="deferral"):
        item.get(f"{EO_BASE}/coverage")
    assert item.requests == 1


def test_rate_retry_bounded_and_hash_captured(tmp_path):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(503) if len(calls) < 3 else httpx.Response(200, content=b"{}")

    item = reader(tmp_path, handler)
    raw = item.get(f"{EO_BASE}/coverage")
    assert item.requests == 3
    assert all(r.method == "GET" for r in calls)
    observation = item.observations[0]
    assert observation["sha256"] == digest(raw)
    assert observation["first_observed_at"] == observation["retrieved_at"]
    assert observation["training_eligible"] is False
    assert (item.output / observation["file"]).read_bytes() == raw


def test_size_bound(tmp_path):
    item = reader(tmp_path, lambda _: httpx.Response(200, content=b"x" * 2_000_001))
    with pytest.raises(ValueError, match="size limit"):
        item.get(f"{EO_BASE}/coverage")
    assert item.observations == []


def test_null_is_not_zero_and_missing_is_not_present():
    result = inventory([{"kills": None}, {"kills": 0}, {}])
    assert result["$[].kills"]["observed"] == 2
    assert result["$[].kills"]["null"] == 1


def test_tt_corruption_stays_explicit():
    raw = (
        b"match_id,date,league,player_a,player_b,winner,sets_a,sets_b\n"
        b"test,2020-01-01,test,a,b,A,0,3\n"
        b"test,bad,test,a,a,B,,3\n"
    )
    result = inspect_tt(raw)
    assert result["integrity_issues"]["duplicate_match_id"] == 1
    assert result["integrity_issues"]["score_winner_mismatch"] == 1
    assert result["integrity_issues"]["self_match"] == 1
    assert "best_of" in result["missing_fields"]


def test_cs2_partial_pages_bad_counts_and_wrong_identity():
    row = {
        "match_id": "wrong",
        "map_number": 1,
        "player_id": "test",
        "kills": 1,
        "headshots": 2,
        "assists": None,
    }
    resources = {
        "/maps": {"data": [{"match_id": "test", "map_number": 1, "score_a": 13, "score_b": 0}]},
        "/stats": {"data": [row, row], "meta": {"next_cursor": "more"}},
        "/rounds": {"data": []},
    }
    result = inspect_cs2({"id": "test"}, resources)
    assert result["issues"]["incomplete_page:/stats"] == 1
    assert result["issues"]["duplicate_stat_scope"] == 1
    assert result["issues"]["headshots_exceed_kills"] == 2
    assert result["issues"]["round_score_mismatch"] == 1
    assert result["official_finality"] == "unverified"
