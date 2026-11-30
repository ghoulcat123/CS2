"""Permission-gated local demo parsing into unreconciled Parquet artifacts.

Never downloads demos, declares settlement equivalence, or promotes training data.
"""

import hashlib
import json
import shutil
import tempfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import polars as pl
from awpy import Demo
from pydantic import Field

from cs2_intelligence.providers.safety import safe_path, strict_json
from cs2_intelligence.sports.contracts import Contract, PermissionRecord, Provenance, Sport

PIPELINE_VERSION = "cs2-intake-v1"


class DemoManifest(Contract):
    sport: Sport = Sport.CS2
    provenance: Provenance
    permission: PermissionRecord
    map_name: str = Field(pattern=r"^de_[a-z0-9_]+$")
    map_index: int = Field(ge=1, le=9)


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def candidate_counts(kills: pl.DataFrame, rounds: pl.DataFrame) -> pl.DataFrame:
    """Provisional live-round enemy counts, NOT official scoreboard/settlement stats."""
    if not rounds.height or not kills.height:
        raise ValueError("Empty rounds or kills")
    valid_rounds = rounds.filter(~pl.col("is_knife_round")).sort("freeze_end_tick")
    if not valid_rounds.height or valid_rounds["freeze_end_tick"].null_count():
        raise ValueError("Missing playable round boundaries")
    boundaries = valid_rounds.select("round_num", "freeze_end_tick", "end_tick").to_dicts()
    previous_end = -1
    seen = set()
    for row in boundaries:
        if (
            row["round_num"] in seen
            or row["freeze_end_tick"] > row["end_tick"]
            or row["freeze_end_tick"] <= previous_end
        ):
            raise ValueError("Overlapping or invalid rounds")
        seen.add(row["round_num"])
        previous_end = row["end_tick"]
    events = (
        kills.sort("tick")
        .join_asof(
            valid_rounds.select("round_num", "freeze_end_tick", "end_tick"),
            left_on="tick",
            right_on="freeze_end_tick",
            strategy="backward",
        )
        .filter(pl.col("tick") <= pl.col("end_tick"))
    )
    fields = ["attacker_steamid", "victim_steamid", "attacker_side", "victim_side", "headshot"]
    if any(events[name].null_count() for name in fields):
        raise ValueError("Unresolved participant or headshot flag")
    enemy = events.filter(
        (pl.col("attacker_steamid") > 0)
        & (pl.col("victim_steamid") > 0)
        & (pl.col("attacker_steamid") != pl.col("victim_steamid"))
        & pl.col("attacker_side").is_in(["terrorist", "counter-terrorist"])
        & pl.col("victim_side").is_in(["terrorist", "counter-terrorist"])
        & (pl.col("attacker_side") != pl.col("victim_side"))
    )
    return (
        enemy.group_by("attacker_steamid")
        .agg(
            pl.len().alias("candidate_enemy_kills"),
            pl.col("headshot").sum().alias("candidate_headshot_kills"),
        )
        .sort("attacker_steamid")
    )


def ingest(demo_path: Path, manifest: DemoManifest, evidence: Path, root: Path) -> Path:
    demo_path = safe_path(demo_path, max_bytes=2 * 1024**3)
    evidence = safe_path(evidence, max_bytes=2_000_000)
    root = safe_path(root)
    if manifest.sport != Sport.CS2:
        raise ValueError("CS2 adapter cannot ingest another sport")
    now = datetime.now(UTC)
    manifest.permission.require(now, "local_parse", "retain_raw", "retain_derived")
    if manifest.permission.provider != manifest.provenance.provider:
        raise ValueError("Permission/provider mismatch")
    if manifest.provenance.retrieved_at > now:
        raise ValueError("Future retrieval timestamp")
    if sha256(evidence) != manifest.permission.evidence_sha256:
        raise ValueError("Permission evidence checksum mismatch")
    if demo_path.stat().st_size > 2 * 1024**3:
        raise ValueError("Prototype limit: 2 GiB per demo; bulk ingestion not enabled")
    if sha256(demo_path) != manifest.provenance.sha256:
        raise ValueError("Demo checksum mismatch")
    with demo_path.open("rb") as stream:
        if stream.read(8) != b"PBDEMS2\x00":
            raise ValueError("Expected Source 2 demo header")
    metadata = {
        "manifest": manifest.model_dump(mode="json"),
        "pipeline_version": PIPELINE_VERSION,
        "awpy_version": version("awpy"),
        "polars_version": version("polars"),
    }
    metadata["manifest"]["permission"]["allowed_uses"] = sorted(manifest.permission.allowed_uses)
    key = hashlib.sha256(json.dumps(metadata, sort_keys=True).encode()).hexdigest()
    quarantine = safe_path(root / "quarantine")
    quarantine.mkdir(parents=True, exist_ok=True)
    target = safe_path(quarantine / key)
    if target.exists():
        report = strict_json(safe_path(target / "report.json", max_bytes=2_000_000).read_bytes())
        if any(report.get(name) != value for name, value in metadata.items()):
            raise ValueError("Cached provenance mismatch")
        if report.get("training_eligible") is not False or report.get("status") != "quarantined":
            raise ValueError("Invalid cached validation status")
        required = {
            "source.dem",
            "rounds.parquet",
            "kills.parquet",
            "damages.parquet",
            "players.parquet",
            "stats.parquet",
        }
        checksums = report.get("checksums")
        if (
            not isinstance(checksums, dict)
            or not required.issubset(checksums)
            or set(checksums) - required - {"candidate_counts.parquet"}
        ):
            raise ValueError("Cached artifact integrity inventory failure")
        for name, checksum in checksums.items():
            artifact = safe_path(target / name, max_bytes=2 * 1024**3)
            if Path(name).name != name or sha256(artifact) != checksum:
                raise ValueError("Cached artifact integrity failure")
        return target
    # Copy and rehash so parser consumes the captured bytes, not a changing external file.
    with tempfile.TemporaryDirectory(prefix="intake-", dir=quarantine) as temporary:
        staging = Path(temporary)
        raw = staging / "source.dem"
        shutil.copyfile(demo_path, raw)
        if sha256(raw) != manifest.provenance.sha256:
            raise ValueError("Demo changed during capture")
        demo = Demo(raw)
        try:
            if demo.header["map_name"] != manifest.map_name:
                raise ValueError("Manifest/demo map mismatch")
            demo.load("rounds", "kills", "damages", "players", "stats")
            tables = {
                name: getattr(demo, name)
                for name in ("rounds", "kills", "damages", "players", "stats")
            }
        finally:
            del demo
        issues = ["independent_official_reconciliation_missing", "settlement_definition_unverified"]
        if manifest.provenance.available_at is None:
            issues.append("historical_availability_unknown")
        try:
            tables["candidate_counts"] = candidate_counts(tables["kills"], tables["rounds"])
        except (ValueError, pl.exceptions.PolarsError):
            issues.append("candidate_aggregation_failed")
        for name, table in tables.items():
            if table.height > 20_000_000 or table.estimated_size() > 512 * 1024**2:
                raise ValueError("Parsed table exceeds resource limit")
            table.write_parquet(staging / f"{name}.parquet")
        report = {
            **metadata,
            "status": "quarantined",
            "training_eligible": False,
            "parsed_at": now.isoformat(),
            "issues": issues,
            "rows": {name: table.height for name, table in tables.items()},
            "checksums": {p.name: sha256(p) for p in staging.iterdir() if p.is_file()},
        }
        (staging / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        staging.rename(target)
    return target
