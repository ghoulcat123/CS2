"""Off by default; no scraping, account creation, or automatic credential discovery."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from cs2_intelligence.providers.grid import GridAdapter, ProviderError
from cs2_intelligence.providers.safety import safe_path
from cs2_intelligence.providers.storage import source_health
from cs2_intelligence.providers.sync import sync_window, timestamp
from cs2_intelligence.settings import ROOT, Settings
from cs2_intelligence.sports.contracts import PermissionRecord
from cs2_intelligence.sports.cs2.intake import sha256
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, text


class GridSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CS2_GRID_", env_file=ROOT / ".env", extra="ignore", hide_input_in_errors=True
    )
    enabled: bool = False
    api_key: SecretStr | None = None
    cs2_title_id: str = ""
    professional_tournament_ids: list[str] = []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--permission", type=Path)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument(
        "--watch", action="store_true", help="Retired: use collect.py watch --provider grid"
    )
    parser.add_argument("--status", action="store_true")
    args = parser.parse_args()
    if args.watch:
        parser.error("Use collect.py watch --provider grid for coordinated six-hour collection")
    config = GridSettings()
    if not args.status and not (
        config.enabled
        and config.api_key
        and config.cs2_title_id
        and config.professional_tournament_ids
        and args.permission
        and args.evidence
    ):
        raise SystemExit(
            "BLOCKED: GRID account/key, reviewed permissions, "
            "CS2 title and tournament scope required"
        )
    if not args.status:
        permission = PermissionRecord.model_validate_json(
            safe_path(args.permission, max_bytes=65536).read_bytes()
        )
        if (
            permission.provider != "grid"
            or sha256(safe_path(args.evidence, max_bytes=2_000_000)) != permission.evidence_sha256
        ):
            raise SystemExit("BLOCKED: permission provider/evidence mismatch")
        permission.require(datetime.now(UTC), "automatic_api", "retain_raw", "retain_derived")
        if not args.watch and not (args.start and args.end):
            parser.error("--start and --end required for a bounded backfill")
    engine = create_engine(Settings().database_url.get_secret_value())
    try:
        if args.status:
            with engine.connect() as conn:
                print(json.dumps(source_health(conn), default=str))
            return
        # One worker across processes: shared account limits and checkpoint integrity.
        with engine.connect() as lock:
            if not lock.scalar(text("SELECT pg_try_advisory_lock(7281142)")):
                raise SystemExit("Another CS2 GRID worker is active")
            adapter = GridAdapter(
                config.api_key,
                config.cs2_title_id,
                authorize=lambda: permission.require(
                    datetime.now(UTC), "automatic_api", "retain_raw", "retain_derived"
                ),
            )
            try:
                result = sync_window(
                    engine,
                    adapter,
                    timestamp(args.start),
                    timestamp(args.end),
                    permission,
                    set(config.professional_tournament_ids),
                    config.cs2_title_id,
                    refresh_complete=args.refresh,
                )
                print(json.dumps(result))
            finally:
                adapter.close()
                lock.execute(text("SELECT pg_advisory_unlock(7281142)"))
    except ProviderError as error:
        raise SystemExit("GRID stopped: " + str(error)) from None
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError):
        raise SystemExit("BLOCKED: invalid GRID configuration or permission") from None
