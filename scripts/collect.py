"""Explicit foreground collection. Does not register tasks, install services or create keys."""

import argparse
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cs2_intelligence.providers.budget import ALLOCATIONS, Budget
from cs2_intelligence.providers.cito import CitoAdapter, endpoint
from cs2_intelligence.providers.collection_store import queue
from cs2_intelligence.providers.coordinator import (
    CitoWorker,
    GridWorker,
    diagnostics,
    enqueue,
    seed_cito,
    step,
    worker_lock,
)
from cs2_intelligence.providers.grid import GridAdapter, ProviderError
from cs2_intelligence.providers.safety import safe_path
from cs2_intelligence.providers.sync import timestamp
from cs2_intelligence.settings import ROOT, Settings
from cs2_intelligence.sports.contracts import PermissionRecord
from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, update
from sqlalchemy.exc import SQLAlchemyError


class CitoSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CS2_CITO_", env_file=ROOT / ".env", extra="ignore", hide_input_in_errors=True
    )
    enabled: bool = False
    api_key: SecretStr | None = None
    account_id: str = Field(default="cito-primary", pattern=r"^[a-z0-9_-]{1,64}$")
    professional_event_ids: list[str] = Field(default_factory=list, max_length=10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "plan",
            "status",
            "initialize-account",
            "run-once",
            "watch",
            "pause",
            "resume",
            "confirm-quota",
            "backfill",
        ],
    )
    parser.add_argument("--provider", choices=["cito", "grid"], default="cito")
    parser.add_argument("--permission", type=Path)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--remaining", type=int)
    parser.add_argument("--reset-at")
    parser.add_argument("--from", dest="start")
    parser.add_argument("--to", dest="end")
    parser.add_argument("--cycles", type=int, default=1, choices=range(1, 5))
    args = parser.parse_args()
    if args.provider == "grid" and args.action in {
        "initialize-account",
        "confirm-quota",
        "backfill",
    }:
        parser.error("Quota setup actions apply only to the Cito adapter")
    settings, cito = Settings(), CitoSettings()
    if args.action == "plan":
        if args.provider == "grid":
            from sync_grid import GridSettings

            print(
                json.dumps(
                    {
                        "provider": "grid",
                        "enabled": GridSettings().enabled,
                        "refresh_seconds": settings.refresh_seconds,
                        "stale_seconds": settings.stale_seconds,
                        "quota": "requires_entitlement_review",
                        "windows_task": "not_registered",
                    }
                )
            )
            return
        events = max(1, len(cito.professional_event_ids))
        print(
            json.dumps(
                {
                    "enabled": cito.enabled,
                    "refresh_seconds": settings.refresh_seconds,
                    "stale_seconds": settings.stale_seconds,
                    "allocations": ALLOCATIONS,
                    "baseline_30_day_cost": events * (30 * 86400 // settings.refresh_seconds),
                    "daily_upcoming_cost": events * 30,
                    "daily_results_cost": events * 30,
                    "detail_pagination_retry_costs": "additional, bounded by shared budget",
                    "sse": "disabled",
                    "windows_task": "not_registered",
                }
            )
        )
        return
    engine = create_engine(
        settings.database_url.get_secret_value(),
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=10000"},
    )
    adapter = None
    try:
        if args.action == "status":
            with engine.connect() as conn:
                print(
                    json.dumps(diagnostics(conn, stale_seconds=settings.stale_seconds), default=str)
                )
            return
        with worker_lock(engine):
            if args.action in {"pause", "resume"}:
                with engine.begin() as conn:
                    conn.execute(
                        update(queue)
                        .where(
                            queue.c.provider == args.provider,
                            queue.c.state == ("pending" if args.action == "pause" else "paused"),
                        )
                        .values(state="paused" if args.action == "pause" else "pending")
                    )
                print("Provider jobs " + args.action)
                return
            if not args.permission or not args.evidence:
                raise ValueError("reviewed_permission_and_evidence_required")
            permission = PermissionRecord.model_validate_json(
                safe_path(args.permission, max_bytes=65536).read_bytes()
            )
            evidence = safe_path(args.evidence, max_bytes=2_000_000).read_bytes()

            def clock():
                return datetime.now(UTC)

            if args.provider == "cito":
                if not cito.enabled or not cito.api_key or not cito.professional_event_ids:
                    raise ValueError("cito_disabled_or_missing_authorized_configuration")
                for event in cito.professional_event_ids:
                    endpoint("today", {"eventId": event})
                budget = Budget(engine, cito.account_id, clock)
                adapter = CitoAdapter(cito.api_key, permission, evidence, budget, enabled=True)
                if args.action == "initialize-account":
                    if args.remaining is None or not args.reset_at:
                        raise ValueError("dashboard_remaining_and_reset_required")
                    budget.configure("cito", args.remaining, timestamp(args.reset_at))
                    print("Quota state initialized; no requests made")
                    return
                if args.action == "confirm-quota":
                    print(json.dumps(adapter.fetch("health", {}, "health")))
                    return
                with engine.begin() as conn:
                    if args.action == "backfill":
                        start, end = timestamp(args.start), timestamp(args.end)
                        if not clock() - timedelta(days=30) <= start < end <= clock():
                            raise ValueError("backfill_requires_recent_bounded_past_window")
                        for event in cito.professional_event_ids:
                            enqueue(
                                conn,
                                provider="cito",
                                sport="cs2",
                                account=cito.account_id,
                                kind="past",
                                stream="historical_records",
                                scope=event,
                                arguments={
                                    "eventId": event,
                                    "from": start.isoformat(),
                                    "to": end.isoformat(),
                                },
                                bucket="backfill",
                                priority=2,
                                now=clock(),
                                interval=settings.refresh_seconds,
                                stop_at=clock() + timedelta(days=7),
                            )
                        print("Bounded history jobs queued; no requests made")
                        return
                    seed_cito(
                        conn,
                        cito.account_id,
                        cito.professional_event_ids,
                        clock(),
                        settings.refresh_seconds,
                    )
                handlers = {
                    ("cito", "cs2"): CitoWorker(
                        adapter, cito.professional_event_ids, settings.refresh_seconds
                    )
                }
            else:
                import hashlib

                from sync_grid import GridSettings

                grid = GridSettings()
                if (
                    not grid.enabled
                    or not grid.api_key
                    or not grid.professional_tournament_ids
                    or not grid.cs2_title_id
                ):
                    raise ValueError("grid_disabled_or_missing_configuration")
                if (
                    permission.provider != "grid"
                    or hashlib.sha256(evidence).hexdigest() != permission.evidence_sha256
                ):
                    raise ValueError("permission_evidence_mismatch")
                permission.require(clock(), "automatic_api", "retain_raw", "retain_derived")
                adapter = GridAdapter(
                    grid.api_key,
                    grid.cs2_title_id,
                    authorize=lambda: permission.require(
                        clock(), "automatic_api", "retain_raw", "retain_derived"
                    ),
                )
                handlers = {
                    ("grid", "cs2"): GridWorker(
                        engine,
                        adapter,
                        permission,
                        set(grid.professional_tournament_ids),
                        grid.cs2_title_id,
                    )
                }
                with engine.begin() as conn:
                    enqueue(
                        conn,
                        provider="grid",
                        sport="cs2",
                        account="grid-primary",
                        kind="window",
                        stream="match_status",
                        scope="approved-grid-scope",
                        arguments={},
                        bucket="baseline",
                        priority=0,
                        now=clock(),
                        interval=settings.refresh_seconds,
                    )
            for index in range(args.cycles if args.action == "watch" else 1):
                print(json.dumps(step(engine, handlers, now=clock)))
                if args.action != "watch" or index + 1 >= args.cycles:
                    break
                time.sleep(settings.refresh_seconds)
    finally:
        if adapter:
            adapter.close()
        engine.dispose()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Collection stopped; committed checkpoints retained")
    except (ValueError, ValidationError, ProviderError, SQLAlchemyError, OSError):
        raise SystemExit(
            "BLOCKED: configuration, permission, source or database check failed; "
            "inspect local diagnostics"
        ) from None
