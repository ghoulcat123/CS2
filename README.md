# CS2 + Table Tennis Prediction Intelligence Terminal

Private, backend-first research project. Phase 1A operationally verified. Phase 2 now
prioritizes free authorized sources for both sports. CS2 and table-tennis samples were
retrieved into private quarantine; no dataset is training-ready. Automatic feeds are
primary; demo parsing is optional verification/enrichment. No qualified models,
predictions, verified contest rules or entry optimizer yet.
No real-money submission is implemented. The BTC project is completely separate.

The latest plan is `docs/phase-2-plan.md`; the comparison and measured evidence are
in `docs/free-first-source-review.md`. GRID setup is documented
in `docs/grid-operations.md`. The disabled-by-default GRID pilot, append-only feed
tables and polling command exist. No production provider is configured. Sample
evaluation uses `scripts/evaluate_free_sample.py` and never writes production tables.
Additive migration `0002_collection` is applied after verified backup/restore testing.
The disabled Cito adapter and shared coordinator default to six-hour refresh and a
twelve-hour stale warning. 119 tests pass. No production provider is configured.
See `docs/automatic-feed-implementation-report.md`, `docs/security-audit-report.md`,
`docs/security-test-report.md` and `docs/collection-operations.md`. GUI last.

## Local operation (PowerShell)

From `C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot`:

```powershell
.\scripts\database.ps1 start
.\scripts\serve.ps1
# In another shell:
.\scripts\check.ps1
.\.venv\Scripts\python.exe scripts\smoke.py
# Stop the API with Ctrl+C, then:
.\scripts\database.ps1 stop
```

API binds to `127.0.0.1:8765`; PostgreSQL to `127.0.0.1:55432`.
Only `/health/live` is public. Use `Authorization: Bearer <CS2_API_TOKEN>`
from the private `.env` for `/health/ready`, `/v1/system`,
`/v1/settings/defaults`, and `/openapi.json`. Never paste the token into chat.
Readiness means database connectivity, not trained-model readiness.

## Reproduce dependencies

```powershell
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.tools\python"
$env:UV_CACHE_DIR = "$PWD\work\uv-cache"
.\.tools\uv\uv.exe sync --locked
.\.tools\uv\uv.exe pip check
.\.venv\Scripts\python.exe -m pip_audit --local --skip-editable --progress-spinner off
```

Python 3.12.16 and uv 0.13.8 are project-local. `uv.lock` pins dependencies.
PostgreSQL 18.7 binaries are project-local. No global PATH or service changes.
For a new installation only, `scripts/init_database.py` provisions a fresh cluster
and refuses to overwrite existing data or `.env`. Obtain the binaries first as
described in `docs/dependencies.md`. Do not rerun initialization on this installation.

## Security and recovery

`.env`, `.secrets/`, database data, tools, caches, datasets, and artifacts are
excluded from Git. Windows ACLs restrict secrets and database files to the owner.
The runtime database role cannot create databases, roles, or public-schema objects.
Database migrations use a separate privileged local connection.
No telemetry exporter or public exposure is configured.

Keep an encrypted private backup of `.env`, `.secrets/`, and (while stopped)
`database/data/`, together with the exact PostgreSQL version. Never commit backups.
A private pre-collection backup was restored and verified in a disposable local
database during this milestone. Backup automation remains future work; exact recovery
details and limitations are in `docs/collection-operations.md`.
Do not delete data until retention and source-license requirements have been recorded.

See `docs/progress.md`, `docs/requirements.md`, and `docs/master-specification.md`.

The V2 continuation in `docs/master-continuation-v2.md` supersedes conflicting V1
requirements. See `docs/phase-1a-operational.md`, `docs/architecture-v2.md`,
`docs/source-research.md`, `docs/phase-2-plan.md`, and `docs/table-tennis-plan.md`.
Local demo import instructions require documented permissions and independent
reconciliation; all current intake outputs remain quarantined. No public data source
is implicitly authorized by installing the MIT-licensed parser.
