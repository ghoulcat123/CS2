# Automatic feed implementation — 2026-11-14

## Outcome and evidence boundary

Implemented a disabled Cito REST adapter, durable quota accounting and a shared
foreground coordinator. Defaults are six-hour collection and a twelve-hour stale
warning. GRID remains available through the same coordinator and its bounded manual
backfill command. Table tennis remains in the same application with independent sport
identities and future provider handlers. No GUI or model training was started.

**Zero Cito or GRID sports API calls were made in this milestone. Zero provider quota
was consumed by this work.** Documentation browsing and package-advisory queries are
not sports-data retrievals. Adapter tests use explicitly synthetic MockTransport
responses. No authenticated entitlement, live field, historical depth or uptime has
been measured for Cito/GRID. Neither is connected or training-ready.

The previous private samples remain the only real sports retrieval evidence: one
EsportsOdds series (four maps, 40 player-map rows, ten series totals, 100 rounds) and
the 2,000-row TT sample. Detailed independent accuracy remains unverified. See
[the measured comparison](free-first-source-review.md). These are file quarantine
samples, not production database training records. Existing feed tables had zero
rows before this migration and still do.

## Current provider research

Cito's documented account Free tier has 500 requests per account-specific 30-day
period, shared across keys; average 10/minute with 30/minute and 50/5-minute burst
ceilings. The adapter paces at 6.1 seconds and makes no parallel HTTP requests. Reset
dates come from authenticated confirmation, not a guessed calendar month. Health
requests are documented as quota-free. Monthly headers may reduce the local remaining
allowance; only verified period rollover can replenish it.
[Official rate-limit documentation](https://dashboard.citoapi.com/docs/rate-limits/).

The quickstart now publishes a read-only demo credential for GET evaluation,
limited to 50/day/IP. This is a **different quota contract**, not the 500-request
account plan implemented here. No demo credential was copied into the project or
used. A separate bounded connectivity pilot needs approval and review first.
[Official quickstart](https://citoapi.com/docs/quickstart/).

Free detailed history is documented as 30 days; older summaries may remain. Free
live data has a documented delay. Cito expressly describes itself as an independent
aggregator without rights-holder licensing or rights-cleared feeds. API access does
not establish this project's archive, ML or underlying data rights. Keep these
permissions unresolved, and never label its completed status “officially finalized.”
[Terms](https://www.citoapi.com/terms/).

Conditional caching is limited to the specifically documented today's-matches
endpoint. A verified HTTP 304 refunds only its own monthly reservation; rate pacing
still applies. No blanket exemption for retries or other endpoints is assumed.
[Caching guide](https://dashboard.citoapi.com/docs/guides/caching/).

## Adapter coverage

| Kind | Implemented endpoint after `/api/v1/` | Evidence/status |
|---|---|---|
| Upcoming / today / past | `cs2/matches/upcoming`, `today`, `past` | Event allowlist; time/page bounds; synthetic pagination validated |
| Selected live REST | `cs2/live` | Transport route exists; not scheduled; undocumented filters rejected |
| Match | `cs2/matches/{id}` | Identity and source schedule required for storage |
| Maps | `cs2/matches/{id}/maps` | Match identity checked; map list may enqueue bounded round jobs |
| Player statistics | `cs2/matches/{id}/player-stats` | Player/map scope uniqueness; nonnegative counters; HS cannot exceed kills |
| Round scores | `cs2/maps/{id}/rounds` | Map identity checked; no inferred missing round scores |
| Team context | `cs2/teams/{id}` | Team identity checked; actual free roster completeness unverified |
| Quota confirmation | `health` | Requires authenticated `key.valid` and valid quota headers |
| SSE/composite calls | None | Unsupported; continuous streaming disabled |

Routes and documented field candidates were checked against the
[CS2 overview](https://dashboard.citoapi.com/docs/api/cs2/),
[match reference](https://dashboard.citoapi.com/docs/api/cs2/matches/),
[map reference](https://dashboard.citoapi.com/docs/api/cs2/maps/) and
[live reference](https://dashboard.citoapi.com/docs/api/cs2/live/).
Kills, deaths, headshots, assists, flash assists, rounds and identities are candidate
fields, **not measured coverage**. Missing, null and zero remain different. Schema
checks cover transport envelopes, identities and selected counters; full sporting
reconciliation and entitlement-specific schemas still require real observations.

All requests use fixed HTTPS hosts, normal certificate validation, no environment
proxies or redirects, timeout/size limits, strict JSON and a three-attempt maximum.
Responses are limited to 2 MB; compressed responses are rejected. JSON depth, nodes,
strings, duplicate keys and nonfinite numbers are bounded/rejected. Permissions and
evidence hashes are checked before use; expiry is rechecked before requests/storage.
401/403 suspends Cito's account; GRID access denial pauses its coordinator job.

## Budget and scheduling behavior

| Allocation | Requests per period | Use |
|---|---:|---|
| Baseline | 120 | One event's today page every six hours |
| Detail | 150 | Upcoming context and selected important details |
| Correction | 100 | Recent results and selected correction checks |
| Backfill | 80 | Explicit recent historical windows |
| Protected reserve | 50 | Never consumed by ordinary jobs |

These are adjustable local allocations within one account allowance, not separate
provider entitlements. One event's initial plan costs 120 today requests plus 30
upcoming and 30 recent-result requests per 30 days, **before** detail calls,
pagination, errors and retries. Multiple events multiply list costs. The free tier
cannot guarantee complete six-hour statistics coverage. Allocation exhaustion is
reported; it does not silently borrow the safety reserve or buy capacity.

Reservations commit before HTTP. A crash may conservatively overcount an uncertain
request; it never silently refunds it. PostgreSQL row locks serialize reservations.
Clock rollback, unconfirmed resets and insufficient quota defer collection. Long
429 waits persist across restarts. External uses of the same account must share the
account identifier and be reconciled through provider headers; this process cannot
control unrelated clients consuming that account.

`collect.py` supports plan, status, run-once, bounded foreground watch, pause/resume,
account initialization, quota confirmation and bounded history enqueueing. Defaults:

- Today/status and selected detail jobs: six hours; upcoming/recent-results list
  sweeps: daily to protect quota. A daily sweep may legitimately trigger a twelve-hour
  warning; warnings do not accelerate polling or override budgets.
- Up to eight jobs per invocation, at most twenty by library contract. One list page
  per job step, 50 rows per page, at most twenty pages with repeated-page detection.
- Fixed pagination windows/checkpoints survive restart. Running jobs are recovered
  under the exclusive advisory lock. Missed intervals are counted and coalesced into
  bounded catch-up; no burst for every missed six-hour window.
- At most five listed matches per page receive detail watchlists, with an explicit
  selection-limit warning. Watchlists expire after bounded seven/fourteen-day windows.
  Map responses enqueue at most nine round jobs. This is a pilot selection cap, not
  exhaustive professional coverage or a claim of optimal relevance ranking.
- Explicit history windows are limited to the recent thirty days, low-priority and
  capped by the backfill allocation; completed history jobs do not poll repeatedly.
  Catch-up after long downtime can leave gaps that require a reviewed backfill.
- Per-job successful-check, received-record and changed-record times are separate.
  Empty/unchanged responses do not fabricate new sporting observations. Status checks
  do not freshen player-statistics jobs. Diagnostics cap returned rows and flag truncation.
- Queue/checkpoint/cache writes are atomic with observations. Append-only collection
  events preserve outcome/error history. Fixed error codes avoid provider-body logging.

The legacy GRID watch loop is retired in favor of `collect.py watch --provider grid`.
Manual GRID date-window backfills remain. GRID's entitlement-dependent Central/State
capture is preserved, with stricter transport limits and permission checks. Its bridge
reports coarse polling health; it does not invent independent per-stat coverage,
monthly entitlements or an untested GRID event watchlist.

## Storage, integrity and remaining work

Additive migration `0002_collection` creates quota, reservation, queue, cache and
append-only event tables, plus a source-domain observation uniqueness index. Backup
and restored-copy testing preceded application. Existing tables and configuration
were preserved. Runtime privileges exclude deletion; observations/events cannot be
updated. Source identity includes provider and sport. Revisions retain observed time,
permission ID, adapter version and payload digest. Future provider timestamps fail.
As-of reads exclude observations at/after cutoff and fail rather than silently return
a truncated training dataset. The database still forbids training eligibility.

Changed upcoming records create blocked refresh requests only. There is no qualified
model or prediction recomputation yet. A provider-finished flag remains unreconciled.
Canonical player mapping, tournament authenticity, assist definitions, independent
reconciliation, representative history and ML permissions remain acceptance gates.
Retention expiry blocks new access; automated deletion/backup-retention policies
still require a provider-specific agreement and reviewed recovery design.

No TT live adapter is activated. The CC BY sample remains the best reviewed free
choice for limited schema research, not a complete point-total dataset. Setka Cup,
TT Elite Series, TT Cup and Czech Liga Pro require verified identities, timestamps,
status, format and individual game points. Sportradar remains a future licensed
option; GRID remains a future official CS2 option. FACEIT/PandaScore remain candidates.

## Activation decision

Implementation and local testing are complete for this disabled pilot. Production
acceptance is **not passed**: credentials, actual free fields, independent accuracy,
rights/retention and owner integration approval remain unresolved. No Windows task,
service, startup entry, paid subscription or cloud resource was created.

See [operations and a bounded pilot proposal](collection-operations.md),
[security findings](security-audit-report.md) and [test evidence](security-test-report.md).
