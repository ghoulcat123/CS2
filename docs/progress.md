# Progress and handoff

## Pre-reset checkpoint — 2026-11-30 (current)

Read [reset recovery](reset-recovery.md) before restoring or continuing. Preserved
the unfinished private Cito key helper, bounded personal health pilot, restricted
MCP bridge/configuration, and optional MCP dependency manifest/lock. These additions
do not establish account authentication, provider rights, or training readiness.
The one-time vendor redemption failed; do not retry it automatically. Persistent
collection remains disabled. No new sports-data calls were made for this checkpoint.

Verification: 134 tests passed, one existing Starlette TestClient deprecation warning.
The sandboxed run stalled and was interrupted; the host run completed successfully.
The local security inventory scanned 121 historical blobs with zero known-secret
findings; the candidate-file scan found zero known credentials or setup codes in
84 files before the final documentation update. These bounded scans do not prove
the absence of every possible unknown secret.

GitHub backup is pending repository creation and verified upload. Private credentials,
the stopped PostgreSQL cluster, and quarantined datasets require a separate encrypted
off-device backup. A local checkpoint alone is not sufficient before resetting.

## Automatic collection and security milestone — 2026-11-14 (previous)

Completed the disabled collection implementation and local audit gate. Reports:
[automatic feeds](automatic-feed-implementation-report.md),
[security audit](security-audit-report.md), [tests](security-test-report.md),
[operations/approval](collection-operations.md). Baseline `4587875`: 70 tests;
current 119 pass, Ruff clean, 63 packages compatible, pip-audit reports no known
vulnerabilities. No package installation or upgrade. Original 27 tests preserved.

Implemented but disabled: Cito fixed REST routes, durable account-wide budgets,
conditional caching, bounded retries/pagination, six-hour coordinator, twelve-hour
stale warning, missed-window recovery, watchlists/corrections and append-only event
history. GRID retained/hardened and bridged into the coordinator; manual backfills
remain, its old separate watch loop is superseded. TT source/model separation remains.

Applied additive `0002_collection` after backup and successful restored-copy checks.
Original feed tables had zero rows and remain unchanged; prior real CS2/TT samples
remain private files in quarantine. Eight concurrent reservations, duplicate-worker
blocking, DB role/constraint/rollback and real HTTP up/down checks passed. Temporary
API/DB stopped afterward. No account, job or persistent task initialized.

Partially implemented: Cito schema checks are conservative pilot checks; actual
entitlements and full sport-specific validation await real records. GRID freshness
remains coarse; independent per-stat coverage must be measured. Retention cleanup,
canonical identities, comprehensive backfill/coverage and independent reconciliation
are not complete. The 500-request allowance cannot guarantee all-detail six-hour coverage.

Blocked: Stage 7 owner approval, Cito/GRID account access and archive/ML permissions,
actual free field verification, official statistical reconciliation. Cito now advertises
public demo GET evaluation with a separate 50/day/IP limit; it was not used or treated
as a 500-request account. Proposed bounded next pilot is in operations. Production
collection and training acceptance remain closed; zero new sports API calls this milestone.

Next: approved bounded real-data evaluation; resolve rights and validate coverage;
normalize qualified history; reproducible CS2 features/models and temporal validation;
independent TT scoring/models; optimizer/paper backend; GUI last. No trained models,
predictions, entries, paid/cloud resources or public deployment. Owner defaults unchanged.

## Free-first amendment — 2026-11-13 (previous milestone)

Controlling plan: `phase-2-plan.md`; source comparison: `free-first-source-review.md`;
commands: `free-samples-operations.md`. Actual EsportsOdds historical sample retrieved
and internally checked: one series, four maps, 40 player-map rows, ten series totals,
100 distinct rounds. Organizer series result corroborated; detailed player statistics
not independently verified. TT CC BY sample: 2,000 rows/1,316 opaque IDs, four target
leagues represented, no game scores/points/status/format. Both stay quarantined,
unreconciled and training-ineligible. No live records or production feed qualified.

GRID code/migration and original 53 tests unchanged. Added permission-gated bounded
GET evaluator with hash/provenance capture and 17 tests. Full check: 70 passed, Ruff
clean, existing TestClient deprecation warning. Windows sandbox blocked asyncio
socketpair; local test suite passed outside it. No dependencies installed, accounts
created, purchases, DB mutations, model training or GUI work. Sportradar preserved.

The following sections retain previous milestone context.

## Automatic-feed amendment (previous milestone)

- Primary acquisition: authorized GRID API/feed, then evaluated FACEIT/PandaScore;
  Sportradar for independent table-tennis data. Demo intake is optional verification.
- Implemented: gated GRID OA adapter with schema-aware selectors, pagination, bounded
  retries/rate pacing; resumable page jobs, append-only observations, as-of reader,
  optional foreground polling, and authenticated freshness diagnostics.
- Applied: additive `0001_feeds` migration to existing CS2 database; repeat-safe;
  runtime role cannot update/delete observations. Real DB smoke rolls back test rows.
- Blocked: real retrieval until GRID account/key, usage rights, CS2 title and reviewed
  tournament scope exist. Zero remote records/observed fields; no training-ready data.
- Pre-match refresh: changed upcoming metadata creates blocked requests; actual
  inference waits for verified features and qualified independent models.
- No new package installed; HTTPX moved from dev-only to runtime, preserving pins.
- All original 27 tests unchanged; 53 total tests pass. See `automatic-feeds-completion.md`.
- Controlling plans: `automatic-feeds-plan.md`, `grid-operations.md`.

Earlier manual-demo-first recommendations below are superseded.

## V2 continuation milestone (supersedes phase numbering below)

- Completed: Phase 1A actual localhost API/database startup, authentication, outage
  behavior, original tests, and shutdown; corrected the mistaken migration claim.
- Completed: source comparison, architecture amendment, Phase 2 plan, TT research plan.
- Implemented/tested: shared sport contracts and local permission-gated Awpy intake,
  checksums, atomic Parquet quarantine, provisional kill/headshot aggregation and cache
  integrity; 27 total tests pass. Successful parsing/storage paths tested with explicit
  synthetic mocks only; installed Awpy tested with an invalid synthetic demo.
- Blocked: first authentic professional map, independent official reconciliation,
  and Phase 2 real-data acceptance. Owner confirmed no demo rights or provider access.
- Not started: normalized migrations/features (P3), CS2 models (P4), TT data/models
  (P5), shared optimizer (P6), complete backend (P7), GUI (P8), hardening (P9).
- Installed after advance notice: Awpy 3.3.0, Polars/runtime 2.1.0, Typer 0.29.1,
  shellingham 1.5.4. Existing package versions preserved; 63 distributions compatible;
  advisory check found no known vulnerabilities. No additional credentials provisioned.

V2 requested selection range is 2–6 for current Player Picks; actual verified
eligibility remains empty. Both sports are listed, neither has a qualified model.
Read the V2 specification and reports before using the historical notes below.

## Historical Phase 1 notes

Phase 0 completed; Phase 1 approved by owner on 2026-11-12. Owner additionally
authorized necessary installs with advance notice. Notices were given for tooling,
backend/test libraries, and PostgreSQL. Do not repeatedly request routine approval.
Ask before paid services, credentials, public exposure, cloud transfers, or major changes.

## Foundation implemented

- Separate repository, Python environment/runtime, uv cache, and PostgreSQL cluster.
- Locked backend and development dependencies; no BTC data or credentials reused.
- Local API with bearer auth and secret-redacted database failures.
- Process-only liveness and database-only readiness; unavailable model/data status.
- Read-only owner defaults, explicitly distinguished from verified contest eligibility.
- Restricted database role, SCRAM authentication, owner-only secret ACLs.
- Reproducible start/stop/check scripts, specification and acceptance map.

## Verification

- 14 API/configuration tests passed, including authorization failures, secret redaction,
  unavailable data, preserved defaults, and authenticated OpenAPI access.
- Dependency advisory scan: no known vulnerabilities; editable project excluded.
- Real database smoke and final lint results recorded in the Phase 1 completion report.
- Test-client deprecation warning remains; no functional failure observed.

## Next phase and limitations

Phase 2 must establish a permitted historical CS2 source and sufficient coverage.
No source has been licensed, no records ingested, no model trained, and no prediction
or entry EV is available. Source rights, historical coverage, costs/rate limits, and
PrizePicks access/settlement rules remain unverified. Use manual/permitted projection
imports if authorized automation is unavailable. Do not fabricate placeholders.

Database migrations and analytical schemas belong to Phase 3. No frontend exists.
Rate limiting, complete administration, backups/restore testing, and monitoring remain
later-phase acceptance work. The API/database are stopped after checks by default.

Hardware: Windows 11 Home x64, i7-13700KF (24 logical CPUs), 31.8 GB RAM,
RTX 4070 12 GB, about 463 GB free at audit. Initial CPU training is appropriate;
cloud work is optional and requires justification and approval.
