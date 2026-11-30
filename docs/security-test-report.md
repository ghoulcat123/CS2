# Test and verification report — 2026-11-14

Baseline: Git `4587875`, **70 passed**. Final: **119 passed**, including the original
27 foundation/intake tests and all subsequent baseline tests. Added 49 cases for
collection/security behavior. No original test was removed. Two TestClient fixtures
use the permitted loopback host; assertions and authentication remain intact.

## Executed checks

| Check | Actual result |
|---|---|
| `python -m pytest -q` | 119 passed, one known Starlette TestClient deprecation warning |
| `ruff check .` / `ruff format --check .` | Passed; 62 Python files already formatted at final check |
| `uv --cache-dir work/uv-audit-cache pip check --python .venv/Scripts/python.exe` | All 63 installed packages compatible |
| `pip-audit --local --skip-editable --progress-spinner off` | No known vulnerabilities found; no upgrade/install |
| `security_inventory.py` | 80 baseline Git blobs; zero known-secret/history-pattern findings, zero working known-secret hits |
| `.env` / `.secrets` Windows ACLs | Owner-only grant observed; contents not printed |
| `collection_db_audit.py` | Private pg_dump restored into disposable local DB; original table fingerprints matched; migration repeat-safe; actual project advanced to 0002 |
| Real PostgreSQL concurrency | Eight concurrent durable reservations reduced 500 to 492 exactly in disposable DB; duplicate worker lock rejected |
| DB integrity/rollback | FK rejection, training-eligibility CHECK, append-only privilege checks, checkpoint/event rollback passed; audit DB removed |
| `smoke.py` / `feed_db_smoke.py` | Real restricted runtime role, readiness, immutable evidence, idempotence/cutoff and rollback passed |
| `http_smoke.py` with DB up and down | Real loopback HTTP authentication/schema/liveness passed; database outage returned redacted 503 |
| `collect.py plan` / `status` | Disabled; 21600-second refresh, 43200-second warning; no accounts/jobs/streams initialized |

Private machine-readable evidence: `work/security-inventory.json`,
`work/security-pip-audit.json`, `work/collection-db-audit.json`. These are ignored local
artifacts; reports contain no credential values. Backup location/hash and restore
procedure are documented in [collection operations](collection-operations.md).

## New coverage

Persistent crashed reservations; repeated account setup rejection; protected reserve
and category limits; account/provider mismatch; clock rollback; authenticated reset;
health accounting; 401/403 suspension; long 429 deferrals and extreme Retry-After;
304 verified-cache refund and no-cache rejection; endpoint escape/composite filters;
duplicate/nonfinite/deep/large JSON; compressed response rejection; slow small-chunk
deadline; invalid metadata/stat counters; missing/null/zero separation; bounded GRID
response and pre-request expiry; six-hour next due, twelve-hour warning and missed
windows; per-stream freshness; invalid competition rollback; resumed/repeated pages;
provider isolation; unconfigured-provider starvation; append-only event creation;
completed backfill stopping; GRID access-denial pause; bounded as-of overflow;
Host/origin/body/query/auth-header rejection; settings secret redaction; mandatory
cached artifact inventory and actual bounded Windows worker rejection of malformed demo.

Existing tests additionally cover permission/evidence mismatch, partial GraphQL,
source-window/sport validation, corrections, idempotence, cutoff behavior, corrupted
Parquet hashes, CS2 event aggregation and TT sample integrity. Synthetic fixtures are
not sports evidence and cannot be training records.

## Limits and nonclaims

No real Cito/GRID retrieval or persistent scheduled operation occurred. Provider
mock tests do not prove current free entitlements, authentic identities, historical
depth, upstream accuracy or service reliability. No real authorized demo was available;
the native-worker test uses deliberately invalid synthetic input. Resource controls
were installed successfully, but exhaustive native exploit, memory exhaustion and
CPU-limit stress testing was not performed. No unknown model artifact was loaded.

Restart recovery is tested through persisted interrupted job state, not by power
cycling the PC. Migration repeatability/rollback and restored-copy checks passed;
the PostgreSQL process was not killed midway through DDL. No live provider attack,
stress test, cloud test or public deployment was performed.

One intermediate sample-size test failed because the common reader changed the
existing exception wording. The compatibility message was restored and the full
suite passed. The Windows shell initially refused unsigned PowerShell script
execution, so project binaries were invoked directly without changing execution
policy. The default uv cache was sandbox-inaccessible; rerunning with a project-local
cache succeeded. Full asyncio/native/local-server tests used approved local execution.
No unresolved regression failure remains.

Known warning: Starlette deprecates the HTTPX-backed TestClient path and suggests
httpx2. No unsupported dependency migration was introduced merely to silence it.
The temporary API and project database were both stopped after real HTTP checks,
restoring their initial stopped state. No persistent task was registered.
