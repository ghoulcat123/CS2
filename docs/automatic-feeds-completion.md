# Automatic-feed amendment: implementation and acceptance report

Continued from `7b6c17f`; the existing project, local credentials, sport separation,
backend-first sequence and GUI-last gate are preserved. BTC project untouched.

## Delivered

- Controlling acquisition plan prioritizes GRID, evaluates FACEIT/PandaScore and
  Sportradar, and makes demo verification optional.
- Disabled GRID OA transport, entitled-schema selection, bounded historical windows,
  pagination/checkpoints, retry/rate handling and opt-in incremental polling.
- Additive PostgreSQL migration, immutable feed revisions and point-in-time reads.
- Separate live/provider-finished/unreconciled classifications, training blocked by
  database constraints, and blocked pre-match change requests for future model refresh.
- Authenticated freshness diagnostics, actual-field inventory and provider setup guide.

## Verified

53 automated tests passed, including all original 27 unchanged tests. Ruff lint and
format checks pass. All locked package versions match the previous milestone; no new
package was needed (existing HTTPX moved to runtime dependencies).

`0001_feeds` migration applied to the existing CS2 database and safely rerun. Actual
PostgreSQL smoke passed for append-only runtime privileges, idempotence, cutoff reads,
rollback and authenticated source-status API. Synthetic integration rows were rolled
back. Original database permission smoke still passes. Final localhost API/database
listener count was zero. Existing TestClient deprecation warning remains non-failing.

## Actual provider/data result

GRID connection: **not established**. Real records retrieved: **0**. Observed historical
or live field inventory: **empty**. Training-ready dataset: **no**. The unconfigured
worker was run and correctly refused to make an API request. Transport/ingestion
success tests use explicitly synthetic fixtures; they are not proof of provider coverage.

## Required next input

GRID account/key with appropriate Central Data/Series State entitlement and reviewed
rights for automatic collection, local raw/derived retention, independent training and
hypothetical-entry comparison. Confirm CS2 title and professional competition IDs.
The provider-scope inquiry is prepared in `grid-operations.md`, not sent. No account,
subscription or paid license was provisioned. Never paste keys into chat.

Then run the bounded automatic pilot and report actual completed/live fields and
validation results. Do not substitute manual demo acquisition as the primary route.
Remaining limits and staged follow-up work are explicit in `automatic-feeds-plan.md`.
