# Phase 1A operational verification

Verified 2026-11-12 (America/Phoenix) against clean successor `7530f02` of `c80eba4`.
Inspected source, lockfile, tests, README, configuration example, scripts, and history.
No BTC project accessed. No environment or database recreated.

| Check | Observed result |
|---|---|
| Existing dependencies | 58 distributions initially; uv compatibility check passed |
| database.ps1 start | Existing isolated PostgreSQL started successfully |
| serve.ps1 | Uvicorn bound to 127.0.0.1:8765 |
| Actual HTTP /health/live | 200, explicitly process-only |
| Actual HTTP private routes | Missing/wrong bearer token rejected with 401 |
| Actual HTTP readiness and OpenAPI | Authorized requests succeeded |
| Runtime database account | No superuser, create-role, create-DB or public-schema create privilege |
| Database loss | After stop, authorized readiness returned redacted 503; liveness still 200 |
| Original tests | 14 passed; Ruff passed |
| Schema/migrations | public schema has no application tables; no Alembic revisions exist |
| Shutdown | pg_ctl stop succeeded; Ctrl+C produced Uvicorn application-shutdown-complete |

**Correction to continuation prompt:** migration tooling exists, but migrations were
not implemented in Phase 1. There is no existing migration revision to compare or
upgrade. This matches the original README. Do not claim migration consistency is tested.

No foundation failure required repair. Added `scripts/http_smoke.py` to reproduce
real HTTP checks while the server runs, and `--database-down` to check outage behavior.
Run existing `scripts/smoke.py` for database permissions. Do not run init_database.py
against this existing installation.

A later check found a second CS2 Uvicorn listener, with a different PID from the
gracefully stopped verification process. Its command was positively identified as
this API and it was stopped by PID. Its launch origin was not established. A sandboxed
test invocation hung; host-permission execution passed. Neither issue was evidence
of a model/data failure. Final port/process checks are included in completion report.

After Phase 2 preparation: 27 tests passed; lint/format passed; 63 distributions are
compatible; pip-audit found no known vulnerabilities (editable project excluded).
The malformed-demo test initially expected the wrong exception type; corrected to
Awpy's documented InvalidDemoError. Existing HTTPX TestClient deprecation warning remains.

Phase 1A is accepted for foundation operation, not production readiness or predictions.
