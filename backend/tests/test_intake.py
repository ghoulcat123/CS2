"""SYNTHETIC unit fixtures only; not real match records or ingestion acceptance."""

import hashlib
import json
from datetime import UTC, datetime, timedelta

import polars as pl
import pytest
from awpy import InvalidDemoError
from cs2_intelligence.sports.contracts import FeatureSnapshot, Identity, Sport
from cs2_intelligence.sports.cs2 import intake


def frames():
    rounds = pl.DataFrame(
        {
            "round_num": [1, 2],
            "freeze_end_tick": [10, 40],
            "end_tick": [30, 60],
            "is_knife_round": [False, True],
        }
    )
    # enemy, teamkill, suicide, warmup, postround, knife-round kill
    kills = pl.DataFrame(
        {
            "tick": [20, 21, 22, 5, 35, 50],
            "attacker_steamid": [1] * 6,
            "victim_steamid": [2, 3, 1, 2, 2, 2],
            "headshot": [True] * 6,
            "attacker_side": ["terrorist"] * 6,
            "victim_side": [
                "counter-terrorist",
                "terrorist",
                "terrorist",
                "counter-terrorist",
                "counter-terrorist",
                "counter-terrorist",
            ],
        }
    )
    return kills, rounds


@pytest.fixture
def sample(tmp_path):
    demo = tmp_path / "synthetic.dem"
    demo.write_bytes(b"PBDEMS2\x00SYNTHETIC INVALID DEMO")
    evidence = tmp_path / "synthetic-permission.txt"
    evidence.write_text("UNIT TEST ONLY, no real data rights", encoding="utf-8")
    now = datetime.now(UTC) - timedelta(seconds=5)
    manifest = intake.DemoManifest.model_validate(
        {
            "provenance": {
                "provider": "test-only",
                "source_event_id": "synthetic-1",
                "source_reference": "test://unit-fixture",
                "occurred_at": now,
                "retrieved_at": now,
                "sha256": intake.sha256(demo),
            },
            "permission": {
                "permission_id": "test-permission",
                "provider": "test-only",
                "evidence_reference": "test://permission",
                "reviewed_by": "unit-test",
                "evidence_sha256": intake.sha256(evidence),
                "reviewed_at": now,
                "allowed_uses": ["local_parse", "retain_raw", "retain_derived"],
            },
            "map_name": "de_test",
            "map_index": 1,
        }
    )
    return demo, manifest, evidence, tmp_path / "output"


class FakeDemo:
    """Explicit synthetic stand-in to test storage without pretending to parse a match."""

    calls = 0

    def __init__(self, path):
        FakeDemo.calls += 1
        self.header = {"map_name": "de_test"}
        self.kills, self.rounds = frames()
        self.players = pl.DataFrame({"steamid": [1, 2, 3]})
        self.stats = self.players
        self.damages = pl.DataFrame({"tick": [20]})

    def load(self, *names):
        pass


def test_enemy_headshots_exclude_noneligible_events():
    kills, rounds = frames()
    assert intake.candidate_counts(kills, rounds).to_dicts() == [
        {
            "attacker_steamid": 1,
            "candidate_enemy_kills": 1,
            "candidate_headshot_kills": 1,
        }
    ]


def test_overlapping_rounds_rejected():
    kills, rounds = frames()
    rounds = rounds.with_columns(
        pl.lit(False).alias("is_knife_round"), pl.Series("freeze_end_tick", [10, 25])
    )
    with pytest.raises(ValueError, match="Overlapping"):
        intake.candidate_counts(kills, rounds)


def test_unknown_participant_rejected():
    kills, rounds = frames()
    kills = kills.with_columns(pl.lit(None, dtype=pl.Int64).alias("attacker_steamid"))
    with pytest.raises(ValueError, match="Unresolved"):
        intake.candidate_counts(kills, rounds)


def test_idempotent_atomic_quarantine(sample, monkeypatch):
    monkeypatch.setattr(intake, "Demo", FakeDemo)
    before = FakeDemo.calls
    result = intake.ingest(*sample)
    assert intake.ingest(*sample) == result
    assert FakeDemo.calls == before + 1
    report = json.loads((result / "report.json").read_text())
    assert report["training_eligible"] is False
    assert report["status"] == "quarantined"
    assert "historical_availability_unknown" in report["issues"]
    assert pl.read_parquet(result / "candidate_counts.parquet").height == 1
    (result / "kills.parquet").write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="integrity"):
        intake.ingest(*sample)


@pytest.mark.parametrize("change", ["checksum", "evidence", "permission", "sport", "expiry"])
def test_fail_closed_before_parsing(sample, change):
    path, manifest, evidence, root = sample
    if change == "checksum":
        path.write_bytes(b"tampered")
    elif change == "evidence":
        evidence.write_text("changed")
    elif change == "sport":
        manifest = manifest.model_copy(update={"sport": Sport.TABLE_TENNIS})
    else:
        update = (
            {"allowed_uses": frozenset()}
            if change == "permission"
            else {"expires_at": datetime.now(UTC) - timedelta(days=1)}
        )
        manifest = manifest.model_copy(
            update={"permission": manifest.permission.model_copy(update=update)}
        )
    with pytest.raises(ValueError):
        intake.ingest(path, manifest, evidence, root)
    assert not root.exists()


def test_actual_awpy_rejects_corrupt_fixture(sample):
    # Executes the installed parser. This is NOT a real-demo acceptance test.
    with pytest.raises(InvalidDemoError):
        intake.ingest(*sample)
    assert list((sample[3] / "quarantine").iterdir()) == []


def test_map_mismatch_never_publishes(sample, monkeypatch):
    monkeypatch.setattr(intake, "Demo", FakeDemo)
    path, manifest, evidence, root = sample
    manifest = manifest.model_copy(update={"map_name": "de_other"})
    with pytest.raises(ValueError, match="map mismatch"):
        intake.ingest(path, manifest, evidence, root)
    assert list((root / "quarantine").iterdir()) == []


@pytest.mark.parametrize("inventory", [{}, {"../outside": "0" * 64}])
def test_cache_cannot_omit_or_escape_hash_inventory(sample, monkeypatch, inventory):
    monkeypatch.setattr(intake, "Demo", FakeDemo)
    result = intake.ingest(*sample)
    report = json.loads((result / "report.json").read_text())
    report["checksums"] = inventory
    (result / "report.json").write_text(json.dumps(report))
    with pytest.raises(ValueError, match="integrity inventory"):
        intake.ingest(*sample)


def test_bounded_native_worker_rejects_invalid_input(sample, tmp_path):
    from cs2_intelligence.sports.cs2.worker import run_bounded

    demo, manifest, evidence, _ = sample
    manifest_file = tmp_path / "manifest.json"
    manifest_file.write_text(manifest.model_dump_json())
    with pytest.raises(ValueError, match="native_parser_failed_quarantined"):
        run_bounded(demo, manifest_file, evidence, timeout=30)


@pytest.mark.parametrize("offset", [0, 1])
def test_point_in_time_contract_rejects_unavailable_inputs(offset):
    now = datetime.now(UTC)
    with pytest.raises(ValueError, match="strictly before"):
        FeatureSnapshot(
            sport=Sport.CS2,
            event=Identity(sport=Sport.CS2, provider="test", source_id="1"),
            cutoff=now,
            latest_input_available_at=now + timedelta(seconds=offset),
            dataset_sha256=hashlib.sha256(b"synthetic").hexdigest(),
            feature_version="test",
        )
