# GRID pilot operations (disabled until access is reviewed)

## Current collection entry point (2026-11-14)

Use `scripts/collect.py run-once --provider grid` or bounded `watch --provider grid`
with reviewed permission/evidence and existing private GRID configuration. See
[collection operations](collection-operations.md). The old `sync_grid.py --watch`
now refuses and directs callers to this shared six-hour coordinator. Explicit
start/end backfills and all authorization requirements below remain available.

No provider secrets or grants are bundled. Required external steps: GRID account,
entitled CS2 Central Data/Series State scope, documented automatic API and retention
permissions, and separate confirmation for training/downstream hypothetical entries.
Do not provision accounts or buy a subscription without the owner's approval.

In the private project `.env`, configure the names in `.env.example` only after review:
`CS2_GRID_ENABLED`, `CS2_GRID_API_KEY`, `CS2_GRID_CS2_TITLE_ID`, and
`CS2_GRID_PROFESSIONAL_TOURNAMENT_IDS` (JSON list of verified provider IDs).
Never put the key in CLI arguments, Git, screenshots, logs or chat.

Use a `PermissionRecord` JSON with provider `grid`, real permission/evidence identifiers,
SHA256 of the reviewed evidence file, reviewer/time/expiry and allowed uses including
`automatic_api`, `retain_raw`, `retain_derived`. An owner assertion is not a substitute
for the provider's rights. Keep evidence in private `.secrets/`; not in Git.

```powershell
Set-Location 'C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot'
.\scripts\database.ps1 start
# Migration already applied; repeat is safe and additive:
.\.venv\Scripts\python.exe scripts\migrate.py
# Inspect status without a provider key:
.\.venv\Scripts\python.exe scripts\sync_grid.py --status
.\.venv\Scripts\python.exe scripts\feed_fields.py
# After access is reviewed, substitute an actual covered date window:
.\.venv\Scripts\python.exe scripts\sync_grid.py --start <ISO-start> --end <ISO-end> --permission .secrets\grid-permission.json --evidence .secrets\grid-evidence.txt
# Repeat the same invocation to resume a capped/interrupted backfill.
# Add --refresh to revisit a completed window and capture corrections.
# Optional foreground scheduled polling; never enabled by default:
.\.venv\Scripts\python.exe scripts\sync_grid.py --watch --permission .secrets\grid-permission.json --evidence .secrets\grid-evidence.txt
# Stop polling with Ctrl+C; stop this project's database after use:
.\scripts\database.ps1 stop
```

No Windows task, service, cloud job, public endpoint or GUI is created by these commands.
`--watch` stops after exhausted retry/access/schema failure; inspect redacted job status
and resolve the cause before restarting. Long Retry-After responses defer instead of
violating rate limits. Retain the same reviewed evidence and scope to resume a job.

Validation commands: `scripts/check.ps1`, then while PostgreSQL runs,
`python scripts/feed_db_smoke.py` with the project Python. This tests real DB behavior
using explicit synthetic rows rolled back in one transaction. It does not validate GRID.

## Draft scope inquiry — prepared only, not sent

We are building a private, owner-operated CS2/table-tennis research application.
It independently trains sporting-statistic models and compares calibrated forecasts
with authorized statistical projection lines for hypothetical multi-leg research.
No automated real-money submission or public distribution is planned. Please confirm
the appropriate Central Data/Series State access tier and whether it permits automated
historical backfills/live polling, local raw and derived data retention, model training,
and this downstream use. Please specify CS2 competitions/date coverage, player/map/
round fields, headshot/assist definitions, finality/correction semantics, quotas,
retention restrictions and pricing. Initially we need only a small validation sample.

The owner can use this scope when requesting access through
[GRID's official access route](https://grid.gg/plans/). No account, contract or cost
has been accepted by this project.
