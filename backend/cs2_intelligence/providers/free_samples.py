"""Bounded public-sample evaluation. No production ingestion or training promotion."""

import csv
import hashlib
import io
import json
import time
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from uuid import UUID

import httpx

from cs2_intelligence.providers.safety import read_response, safe_path, strict_json

TT_COMMIT = "9eba2ade435ce27b4f3dcbd5aafc6bfbcd52d534"
TT_BASE = f"https://raw.githubusercontent.com/lathise2025/table-tennis-elo-dataset/{TT_COMMIT}"
EO_BASE = "https://api.esportsodds.gg/v1/cs2"
EO_EVENT = "019f23d2-5a32-71d0-ac4b-dfc7eb5dd3f0"
VERSION = "free-sample-evaluation/1"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inventory(value, path="$", result=None):
    """Counts observed values, including nulls; absence is never a zero statistic."""
    result = {} if result is None else result
    if isinstance(value, dict):
        for key, child in value.items():
            inventory(child, f"{path}.{key}", result)
    elif isinstance(value, list):
        for child in value:
            inventory(child, f"{path}[]", result)
    else:
        item = result.setdefault(path, {"observed": 0, "null": 0, "types": []})
        item["observed"] += 1
        item["null"] += int(value is None)
        kind = type(value).__name__
        if kind not in item["types"]:
            item["types"].append(kind)
    return result


class SampleReader:
    """Exact endpoint allowlist, GET only, bounded size/requests/retries, no redirects."""

    def __init__(self, provider, permission, evidence, output, client, sleep=time.sleep):
        if provider not in {"esportsodds_sample", "tt_elo_sample"}:
            raise ValueError("Unsupported sample")
        if permission.provider != provider or digest(evidence) != permission.evidence_sha256:
            raise ValueError("Permission provider/evidence mismatch")
        permission.require(
            datetime.now(UTC), "automatic_api", "evaluate", "retain_raw", "retain_derived"
        )
        self.provider, self.permission = provider, permission
        self.output, self.client, self.sleep = safe_path(Path(output)), client, sleep
        self.requests = 0
        self.observations = []
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "permission.json").write_text(permission.model_dump_json(indent=2))
        (self.output / "evidence.txt").write_bytes(evidence)

    def get(self, url):
        allowed = {f"{TT_BASE}/data/tt_ratings_sample_2000.csv"}
        if self.provider == "esportsodds_sample":
            allowed = {
                f"{EO_BASE}/coverage",
                f"{EO_BASE}/matches?tournament={EO_EVENT}&status=completed&limit=1",
            }
            prefix = f"{EO_BASE}/matches/"
            if url.startswith(prefix):
                parts = url[len(prefix) :].split("/")
                try:
                    valid_id = str(UUID(parts[0])) == parts[0]
                except ValueError:
                    valid_id = False
                # Only IDs obtained from the permitted event's list may be followed.
                if valid_id and parts[0] in getattr(self, "match_ids", set()):
                    if len(parts) == 1 or (
                        len(parts) == 2 and parts[1] in {"maps", "stats", "rounds", "lineups"}
                    ):
                        allowed.add(url)
        if url not in allowed:
            raise ValueError("Endpoint outside reviewed sample scope")
        headers = (
            {"Authorization": "Bearer eo_sample_public"}
            if (self.provider == "esportsodds_sample")
            else {}
        )
        headers["Accept-Encoding"] = "identity"
        for attempt in range(3):
            self.permission.require(
                datetime.now(UTC), "automatic_api", "evaluate", "retain_raw", "retain_derived"
            )
            if self.requests >= 12:
                raise ValueError("Evaluation request budget exhausted")
            self.sleep(1.1)
            self.requests += 1
            try:
                with self.client.stream(
                    "GET", url, headers=headers, follow_redirects=False
                ) as response:
                    if response.status_code == 429 or 500 <= response.status_code < 600:
                        retry = response.headers.get("Retry-After", str(2**attempt))
                        # Non-numeric/date and long waits defer, never retry too soon.
                        if not retry.isdecimal() or int(retry) > 30 or attempt == 2:
                            raise ValueError("Rate/service deferral; rerun later")
                        self.sleep(int(retry))
                        continue
                    if response.status_code != 200:
                        raise ValueError(f"Sample HTTP {response.status_code}; stopped")
                    try:
                        raw = read_response(response)
                    except ValueError as exc:
                        if str(exc) == "response_too_large":
                            raise ValueError("Sample exceeds evaluation size limit") from None
                        raise
                    size = len(raw)
                    observed = datetime.now(UTC).isoformat()
                    sha = digest(raw)
                    filename = f"{len(self.observations):02d}-{sha}.raw"
                    with (self.output / filename).open("xb") as handle:
                        handle.write(raw)
                    self.observations.append(
                        {
                            "url": url,
                            "retrieved_at": observed,
                            "first_observed_at": observed,
                            "sha256": sha,
                            "bytes": size,
                            "file": filename,
                            "permission_id": self.permission.permission_id,
                            "quota_remaining": response.headers.get("X-Quota-Remaining"),
                            "training_eligible": False,
                            "validation": "unreconciled",
                        }
                    )
                    return raw
            except httpx.TransportError:
                if attempt == 2:
                    raise ValueError("Sample transport failed") from None
        raise ValueError("Sample retry budget exhausted")

    def run(self):
        report = {
            "provider": self.provider,
            "adapter_version": VERSION,
            "sport": "cs2" if self.provider == "esportsodds_sample" else "table_tennis",
            "training_eligible": False,
            "independent_accuracy": "unverified",
            "live_records_retrieved": 0,
            "production_connected": False,
        }
        try:
            if self.provider == "tt_elo_sample":
                report.update(inspect_tt(self.get(f"{TT_BASE}/data/tt_ratings_sample_2000.csv")))
            else:
                fields = {}
                coverage = strict_json(self.get(f"{EO_BASE}/coverage"))
                fields["coverage"] = inventory(coverage)
                listing = strict_json(
                    self.get(f"{EO_BASE}/matches?tournament={EO_EVENT}&status=completed&limit=1")
                )
                rows = listing["data"]
                if not isinstance(rows, list) or len(rows) != 1:
                    raise ValueError("Expected exactly one sample match")
                row = rows[0]
                if row.get("tournament_id") != EO_EVENT or row.get("status") != "completed":
                    raise ValueError("Sample event/status mismatch")
                self.match_ids = {str(UUID(row["id"]))}
                report.update(
                    {
                        "matches_retrieved": len(rows),
                        "provider_status": row["status"],
                        "pagination_remaining": bool(listing.get("meta", {}).get("next_cursor")),
                        "exhaustive_backfill": False,
                    }
                )
                fields["matches"] = inventory(listing)
                resources = {}
                for suffix in ("", "/maps", "/stats", "/rounds", "/lineups"):
                    payload = strict_json(self.get(f"{EO_BASE}/matches/{row['id']}{suffix}"))
                    if "data" not in payload or payload.get("error"):
                        raise ValueError("Invalid data envelope")
                    fields[suffix or "detail"] = inventory(payload)
                    resources[suffix or "detail"] = payload
                report["field_inventory"] = fields
                report["integrity"] = inspect_cs2(row, resources)
            report["evaluation_completed"] = True
        except (ValueError, KeyError, TypeError) as exc:
            report["evaluation_completed"] = False
            report["error_type"] = type(exc).__name__
            raise
        finally:
            report["observations"] = self.observations
            report["requests_attempted"] = self.requests
            with (self.output / "report.json").open("x", encoding="utf-8") as handle:
                json.dump(report, handle, indent=2)
        return report


def inspect_cs2(match, resources):
    """Internal cross-checks only. A provider's completed flag is not official finality."""
    maps, stats, rounds = (resources[key]["data"] for key in ("/maps", "/stats", "/rounds"))
    if not all(isinstance(rows, list) for rows in (maps, stats, rounds)):
        raise ValueError("Unexpected resource shape")
    issues = Counter()
    for key, payload in resources.items():
        if payload.get("meta", {}).get("next_cursor"):
            issues[f"incomplete_page:{key}"] += 1
    for rows in (maps, stats, rounds):
        for row in rows:
            if row.get("match_id") != match["id"]:
                issues["match_identity_mismatch"] += 1
    per_map = [row for row in stats if row.get("map_number") is not None]
    series = [row for row in stats if row.get("map_number") is None]
    keys = [(row.get("map_number"), row.get("player_id")) for row in stats]
    issues["duplicate_stat_scope"] = len(keys) - len(set(keys))
    for row in stats:
        for metric in ("kills", "headshots", "assists"):
            value = row.get(metric)
            if type(value) is not int or value < 0:
                issues[f"invalid_or_missing:{metric}"] += 1
        if isinstance(row.get("headshots"), int) and isinstance(row.get("kills"), int):
            if row["headshots"] > row["kills"]:
                issues["headshots_exceed_kills"] += 1
    for total in series:
        parts = [row for row in per_map if row.get("player_id") == total.get("player_id")]
        if len(parts) != len(maps):
            issues["incomplete_player_maps"] += 1
        for metric in ("kills", "headshots", "assists"):
            values = [row.get(metric) for row in parts]
            if values and all(type(v) is int for v in values):
                if sum(values) != total.get(metric):
                    issues[f"map_series_mismatch:{metric}"] += 1
    unique_rounds = {(r.get("map_number"), r.get("round_number")) for r in rounds}
    for item in maps:
        observed = len([r for r in unique_rounds if r[0] == item.get("map_number")])
        scores = [item.get("score_a"), item.get("score_b")]
        if all(type(s) is int and s >= 0 for s in scores):
            if observed != sum(scores):
                issues["round_score_mismatch"] += 1
        else:
            issues["missing_map_scores"] += 1
    return {
        "maps": len(maps),
        "player_map_rows": len(per_map),
        "player_series_rows": len(series),
        "unique_player_ids": len({r.get("player_id") for r in stats}),
        "team_round_rows": len(rounds),
        "unique_map_rounds": len(unique_rounds),
        "null_map_rounds_played": sum(r.get("rounds_played") is None for r in maps),
        "issues": {key: value for key, value in issues.items() if value},
        "independent_statistical_accuracy": "unverified",
        "official_finality": "unverified",
    }


def inspect_tt(raw):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    required = {"match_id", "date", "league", "player_a", "player_b", "winner", "sets_a", "sets_b"}
    if not rows or len(rows) > 2000 or not required.issubset(rows[0]):
        raise ValueError("Unexpected TT sample schema/size")
    issues, ids, players, dates = Counter(), set(), set(), []
    for row in rows:
        if not all(row.get(key) for key in required):
            issues["missing_required"] += 1
        if row["match_id"] in ids:
            issues["duplicate_match_id"] += 1
        ids.add(row["match_id"])
        players.update((row["player_a"], row["player_b"]))
        if row["player_a"] == row["player_b"]:
            issues["self_match"] += 1
        try:
            day = date.fromisoformat(row["date"])
            dates.append(day.isoformat())
            if day > datetime.now(UTC).date():
                issues["future_date"] += 1
            a, b = int(row["sets_a"]), int(row["sets_b"])
            if min(a, b) < 0 or a == b or row["winner"] != ("A" if a > b else "B"):
                issues["score_winner_mismatch"] += 1
        except (ValueError, TypeError):
            issues["invalid_date_or_score"] += 1
    return {
        "rows_retrieved": len(rows),
        "columns": list(rows[0]),
        "unique_match_ids": len(ids),
        "unique_opaque_player_ids": len(players),
        "date_min": min(dates) if dates else None,
        "date_max": max(dates) if dates else None,
        "leagues": dict(Counter(row["league"] for row in rows)),
        "integrity_issues": dict(issues),
        "missing_fields": [
            "exact_start_time",
            "official_player_mapping",
            "match_status",
            "best_of",
            "individual_game_scores",
            "player_point_totals",
            "historical_publication_time",
        ],
        "ignored_derived_features": ["elo_a_pre", "elo_b_pre", "sol_a_pre", "sol_b_pre", "p_model"],
        "qualification": "quarantined; internal consistency does not establish authenticity",
    }
