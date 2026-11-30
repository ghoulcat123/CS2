# Automatic sports data acquisition — retained GRID pilot design

**2026-11-13:** [phase-2-plan.md](phase-2-plan.md) now controls free-first priorities
for both sports. [free-first-source-review.md](free-first-source-review.md) records
successful quarantined samples. Earlier zero-retrieval and GRID-first statements
below describe the prior milestone. The GRID implementation remains intact.

Owner instruction dated 2026-11-12 supersedes earlier demo-first recommendations.
Authorized APIs/feeds are the primary source of historical and current statistics.
Manual demo downloads are NOT a prerequisite or the default acquisition workflow.
Awpy remains an optional independent verification/enrichment adapter.

## Priority and access decision

| Priority | Provider / role | Access required | Current result |
|---|---|---|---|
| 1 | GRID Central Data + Series State: professional CS2 | GRID account/key, correct OA or commercial entitlement, authorized title/tournament scope, permission for retention, derived statistics, training and downstream hypothetical-entry use | OA pilot implemented and disabled. No account/key/permission available. No remote request made |
| 2 | FACEIT Data API: additional CS2 history and player records | Developer App Studio server-side key and applicable use/retention rights | Evaluated, no adapter or connection yet. Separate matchmaking/hubs/platform tournaments from verified professional competition |
| 3 | PandaScore: schedules, teams/rosters/context; licensed history/live statistics | Account/token and appropriate product/use-case license | Evaluated, no adapter or connection. Free fixtures do not establish access to detailed history or permission for this use |
| 4 | Sportradar: table-tennis results and scoring | Table Tennis v2 trial/production key, competition-level coverage and appropriate license | Evaluated, no adapter or connection. No assumption that ITTF coverage includes every regional projection league |

No provider is presently accessible with this project's credentials. GRID is the
highest-quality intended first source, not a falsely reported active connection.
Do not automatically fall back to unlicensed scraping, another product tier, guessed
credentials, or a demo mirror. No purchases, account provisioning or outreach occurred.

## Provider research and licensing routes

[GRID quickstart](https://grid.helpjuice.com/client-help/open-access-quickstart) documents
OA Central Data and Series State endpoints. OA excludes Series Events, File Download,
and Stats Feed. [Current plans](https://grid.gg/plans/) are agreement-specific; the
media offering excludes betting-related uses. Request the correct private research /
hypothetical-entry license, including model training and retained snapshots. Historical
coverage described for commercial products is not proof of OA entitlement.

[FACEIT authentication](https://docs.faceit.com/docs/data-api/) uses server-side bearer
keys; [Data API](https://docs.faceit.com/api/data/) includes match stats and player
history. Evaluate CS2 match identifiers, competition type, player IDs, paginated
history and available rounds/HS/assist definitions on a permitted sample. A player
being professional does not turn their matchmaking history into tournament data.
Exact coverage, quotas, missingness, archival rights and price remain unverified here.

[PandaScore pricing](https://www.pandascore.co/pricing) lists free fixtures/context
at 1,000 requests/hour and historical plans from €400 per game/month at 10,000/hour.
Those advertised stats plans are non-betting only; prediction-related use needs the
appropriate sales route. Confirm roster effective dates, game-level player statistics,
live latency, quotas, archival rights and field definitions under that agreement.
No pricing is accepted or paid. Do not confuse stream-synced data with real-time state.

[Sportradar Table Tennis overview](https://developer.sportradar.com/table-tennis/reference/overview)
requires authentication and describes results, competition/season/competitor IDs and
timelines conditional on coverage. Season discovery is limited to up to three seasons;
negotiate older archives if needed. Require ordered game scores, match format/status,
publication timestamps and stable identities for each intended competition. Point-level
access cannot be inferred from a match-summary subscription. Costs/quotas are unverified.

## Implemented automatic-feed pilot

- `providers/grid.py`: OA HTTPS client with x-api-key, no redirects/proxy environment,
  timeouts, bounded retries for transport/429/5xx, Retry-After seconds/date handling,
  and redacted error codes. 401/403 stop immediately; partial GraphQL data is rejected.
- Central Data: documented date/title filtering, two-series pages, cursor pagination,
  title verification and an explicit professional-tournament allowlist. Do not guess
  title IDs or classify all CS2 series as professional.
- Series State: discovers the entitled GraphQL schema after authorization; requests
  only supported scalar/object fields without unsatisfied required arguments. Unknown
  fields are absent, never silently zero. A successful schema call alone is not data.
- All requests are serialized with a conservative 11-second interval. Current OA
  limits are documented as Central 20/min, State 180/min total and 6/min per series.
  [Rate limits](https://grid.helpjuice.com/rate-limits-for-products). Long retry waits
  defer the run instead of retrying earlier than instructed. Recheck the account's limits.
- `sync_window`: bounded one-day backfill window, at most five pages per invocation,
  transaction per page, checkpoint resume, repeated-cursor detection, and `--refresh`
  for revisiting completed windows. Excluded tournaments do not enter CS2 storage.
- `scripts/sync_grid.py --watch`: opt-in foreground polling of scheduled -4h/+1h
  windows every 15 minutes. A PostgreSQL advisory lock prevents two project workers.
  Nothing is scheduled in Windows or started at login. Stop with Ctrl+C.
- Incremental snapshots: unchanged latest payloads are skipped; changes and A→B→A
  corrections create new immutable revisions. Every observation records provider,
  sport, source ID, payload SHA256, adapter version, permission ID, scheduled time,
  first-observed time, optional provider update time and lifecycle.
- Database: additive Alembic revision `0001_feeds` in existing CS2 PostgreSQL,
  feed observations/jobs/refresh requests. Existing credentials and cluster retained.
  Runtime role has no update/delete rights on observations or refresh requests.
- Authenticated `/v1/data-sources`: counts, last successful poll, last observed revision,
  optional provider update time, redacted errors, poll-age/staleness. The 30-minute
  stale threshold is an operational setting, not a claim about event completeness.
- `scripts/feed_fields.py`: inventory of fields actually stored, with nulls flagged.
  It currently reports zero observations and no fields.

## Documented versus actual field evidence

| Data | Public documentation / candidate selector | Actually retrieved in this project |
|---|---|---|
| Schedule/context | series ID, scheduled start, title, tournament, team IDs/names | None |
| Series lifecycle | startedAt, started, finished; updatedAt when schema supports it | None |
| Team/player counts | kills/deaths; IDs and names where schema supports them | None |
| Headshots/assists | candidate headshots / killAssistsGiven fields; exact scope/definition/entitlement not assumed | None |
| Map/round state | candidate games, map names, segments, scores/sides/lifecycle, conditional on schema | None |
| Historical depth/live frequency | Depends on account coverage; no measured oldest/newest match or missingness | Not measured |

The adapter is software-tested, not live-qualified. Schema discovery and real responses
may require adjustments. Null/missing values, player identity coverage, format and
statistical reconciliation must be reported before any normalized dataset is approved.

## Live finality and historical leakage controls

States are `scheduled`, `live`, or `provider_finished`. Finished is a provider flag,
not independent validation or proof no later corrections will arrive. Every stored
observation remains `unreconciled` and `training_eligible=false`; database constraints
prevent this pilot from promoting one. Later reviewed transformations create validated
normalized tables, rather than changing raw historical snapshots.

Use first observed time as conservative availability. Never set it to scheduled start
or provider updatedAt to make a fresh backfill appear known in the past. The as-of
reader chooses the latest version strictly before a cutoff. Therefore a match fetched
today cannot be a historically available feature yesterday without separate evidence.
Targets and features need different availability rules: post-event results can label
training examples but must never enter that event's pre-match features. Feature
snapshots, fixed dataset manifests, chronological splits and grouped series evaluation
remain the later training pipeline; the raw store alone is not training readiness.

Changed upcoming metadata creates a refresh request marked blocked pending validation
and qualified models. No predictions are currently refreshed because no model exists.
Later workers must verify source state, invalidate affected features/rankings, infer
with a qualified sport model, and append a new forecast without rewriting older ones.

## Small real-data proof of concept — required next gate

1. Obtain GRID account/entitlement and documented permitted uses. Set the API key locally;
   never paste it in chat. Verify the CS2 title and a small professional-tournament scope.
2. Run one <=1-day window (up to 10 discovered series per invocation), with a reviewed
   permission/evidence file. Capture at least one completed and, when available, one
   live series. Do not manufacture a live example or claim missing coverage is present.
3. Save the actual field inventory, IDs, timestamps, null rates, exact map/round scopes,
   source/counter consistency and evidence for finalized statistics. Repeat once to
   verify incremental behavior and corrections. Classify unavailable fields explicitly.
4. Verify player/team identity, competition/format, round and K/HS/A definitions. Use
   an authorized independent source or optional demo parsing to resolve disagreements.
5. Only after real-data acceptance, expand historical backfills with approved volume,
   quotas and retention; then implement normalized schema and point-in-time features.

**Current blocker:** no account/key, reviewed feed permission or entitled competition
scope. Real retrieval and all actual historical/live field claims remain unverified.
Optional demo access is not the proposed solution to this blocker.

## Known pilot limits and subsequent work

No commercial GRID endpoint switch is automatic; implement the exact licensed endpoint
once confirmed. Only GRID is implemented; other adapters are evaluated candidates.
The rolling poll is a conservative pilot, not complete coverage of rescheduled or
long-running matches. Add a persistent unfinished-series watchlist and overlapping
correction sweep after measuring real data. Jobs hitting the page cap require resume;
the worker does not claim exhaustive backfill. No daemon/service/autostart is installed.

Schema introspection can fail under account policies; stop and request the entitled
schema export rather than bypassing access. Raw JSON is retained in PostgreSQL only
under reviewed rights. Field inventory scans are suitable for a small pilot; normalized
indexes and Parquet exports belong after source acceptance. No performance benchmark,
sample sufficiency threshold, trained model, verified EV or GUI is claimed.

## Preserved development order

Completed foundation/Phase 1A → automatic CS2 source acceptance → normalized CS2
database/features → independent CS2 model development/evaluation → table-tennis
feed/scoring/models → shared correlation-aware research optimizer → backend completion
and verified refresh workers → GUI last → final hardening/backup recovery.

All original 27 tests remain unchanged and passing. New synthetic tests exercise feed
failure handling, schema selection, pagination/resume, domain separation, append-only
revisions and cutoffs. The PostgreSQL smoke transaction rolls back every test row.
