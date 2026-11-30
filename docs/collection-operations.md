# Collection operations and approval boundary

Run commands from `C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot`.
No background task is registered. No provider key is present. Do not paste keys into
chat, command arguments, reports or Git. Use the existing private owner-only `.env`.

## Safe inspection now

```powershell
.\.venv\Scripts\python.exe scripts\collect.py plan
# With the existing project database started:
.\.venv\Scripts\python.exe scripts\collect.py status
```

Plan makes no database/provider requests. Status reads only the local database.
The authenticated `/v1/data-sources` API exposes bounded diagnostics. `CS2_REFRESH_SECONDS`
defaults to 21600 and `CS2_STALE_SECONDS` to 43200. Collection cannot run while the PC
is off; status is a read-time warning, not a desktop alert service.

## Proposed first real Cito test — requires owner approval

The latest request's Stage 7 says: “Only after approval, run a small real-data proof
of concept.” Approval has not been assumed from earlier sandbox retrievals.

Proposed next action: a separate read-only connectivity evaluation using the public
demo access documented by Cito, at most three GETs (one schedule, one selected match,
one player-stat response), no retries beyond that total, no persistent scheduler,
no credentials provisioned, no production database writes or training. Recheck the
demo's distinct 50/day/IP limit and permissible evaluation/retention scope first.
Return counts, present/null/missing field inventory and failures; do not call a
documentation example a retrieved record. Do not fit this credential into a fictitious
500-request account ledger. If retention permission is unresolved, retain no raw
sports responses and stop before any archival ingestion.

Account-based collection below is a later, separate approval/configuration step.
Approval cannot grant rights belonging to a provider or competition.

## Account-based pilot after access/rights approval

1. Confirm an authorized Cito account and its actual allowance/reset date. Review the
   intended private research use, raw/derived retention, attribution, expiry and ML
   permission separately. No paid plan is needed for the proposed free evaluation.
2. Store the key privately as `CS2_CITO_API_KEY`, set `CS2_CITO_ENABLED=true`, retain
   one stable `CS2_CITO_ACCOUNT_ID` for every key on that account, and select explicit
   professional `CS2_CITO_PROFESSIONAL_EVENT_IDS` obtained from provider records.
   Verify competition identity independently; never invent IDs from this document.
3. Save an honestly reviewed `PermissionRecord` and exact hashed evidence under
   `.secrets/`. The required uses are `automatic_api`, `retain_raw`, `retain_derived`.
   Do not add `train` without a supported grant. Include expiry when applicable.
4. Initialize quota once from the current dashboard state. The script refuses to
   overwrite an existing ledger; never recreate accounts to bypass limits.

```powershell
# Placeholder values below must be replaced with verified nonsecret dashboard values.
.\.venv\Scripts\python.exe scripts\collect.py initialize-account --remaining REMAINING --reset-at RESET_UTC --permission .secrets\cito-permission.json --evidence .secrets\cito-evidence.txt
.\.venv\Scripts\python.exe scripts\collect.py confirm-quota --permission .secrets\cito-permission.json --evidence .secrets\cito-evidence.txt
.\.venv\Scripts\python.exe scripts\collect.py run-once --permission .secrets\cito-permission.json --evidence .secrets\cito-evidence.txt
```

`confirm-quota` calls authenticated health; `run-once` makes real requests only when
all gates pass. It handles up to eight due jobs, each with at most three transport
attempts; quota and page caps may stop earlier. Reconcile headers, actual returned
schemas, field completeness, hashes and immutable observations before another run.

`backfill --from START_UTC --to END_UTC` with the same permission/evidence flags queues
only a bounded recent window; it makes no HTTP request until a later run. For GRID,
use its retained documented configuration and `--provider grid`; explicit historical
date windows remain in `sync_grid.py`. No GRID key or trial entitlement is assumed.

## Start, stop, pause and resume

Use `run-once` for bounded work. `watch --cycles 2` runs two cycles six hours apart in
the foreground (up to four cycles allowed), with the same permission arguments.
Stop with Ctrl+C. Committed checkpoints remain; uncertain HTTP costs stay reserved.
Then `collect.py pause --provider cito` marks pending jobs paused. `resume` reverses
that pause but does not reset a suspended account or expired permission. Run status
to inspect the reason. Stop the foreground worker before using pause/resume because
the worker holds the exclusive lock across its bounded watch session.

For persistent operation, prefer an owner-level Windows Task Scheduler task that
invokes **run-once**, every six hours, with “start when available” and “do not start
a new instance.” Use the exact project Python path, a quoted script path, working
directory above, hidden window, least privilege and a finite execution limit. Keep
secrets out of the task arguments/XML. Do not run as SYSTEM or highest privileges.
No task XML has been installed or registration command run. Owner approval and a
successful permitted pilot must precede task creation. A startup/catch-up task is
not a guarantee of collection through power-off, sleep or network outages.

## Backup and recovery

The private backup is `.secrets/cs2-before-collection-20261115T054912Z.dump`.
Its SHA256 is `bf64e33100e7ba2d7fc5d83c1c2f83cbba77e7113512738e46831476279befd2`.
It contains the pre-0002 database, not `.env`, role passwords or quarantined samples.
The UTC timestamp corresponds to November 14 locally. Restore was verified into a
new disposable local database; original table row fingerprints matched. Migration
ran twice there, then twice on the actual CS2 database. The test database was removed.

Keep an encrypted owner-controlled backup of `.env`, `.secrets`, provider evidence
and licensed samples separately, according to retention terms. Never Git-add it.
Before recovery: stop collection/API, preserve the current state, verify the backup
hash, restore with PostgreSQL 18 tooling into a **new** database, compare counts/hashes
and permissions, then review switching configuration. The dump expects existing
roles `cs2_admin`/`cs2_app`; a different machine needs separate private role setup.
Never restore over the live database or downgrade destructively without a reviewed
recovery decision. `collection_db_audit.py` is a deliberate maintenance/validation
script, not a scheduled job; it backs up, tests in a new DB and applies additive head.
