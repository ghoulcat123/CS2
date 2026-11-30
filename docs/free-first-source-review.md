# Free-first source comparison and measured proof of concept

Reviewed 2026-11-13. Documentation claims are separated from actual retrievals.
Internal consistency does not establish independent accuracy, official finality,
historical availability or training readiness.

2026-11-14 update: Cito's [current quickstart](https://citoapi.com/docs/quickstart/)
publishes public read-only demo access (50 GETs/day/IP), distinct from its account
Free allowance. It has not been used here; the table's account-access statement
describes the account plan. Retention/ML clearance remains unresolved. A disabled
Cito account adapter is now implemented; see [implementation and actual-call
status](automatic-feed-implementation-report.md). GRID remains preserved and has
received transport hardening. All prior measured CS2/TT sample conclusions remain.

## Recommendation

Use **EsportsOdds' public historical sandbox** for bounded CS2 integration evaluation.
It supplied professional-series records whose winner/series score was corroborated
against the organizer. It is not a free current-data feed. Keep GRID ready for access.

For TT, recommend **lathise2025's CC BY 4.0 2,000-row sample for limited retrospective
schema/quality research**. Among reviewed immediately accessible sources it has the
clearest sample license and includes all four priority competitions. It lacks game
scores, point totals and resolvable player identities. No reviewed free source meets
all requirements for an automatic, score-complete training feed. Preserve Sportradar.

## CS2 comparison

| Source | Professional coverage/history | Requested fields | Access/refresh/reliability | Rights/decision |
|---|---|---|---|---|
| Cito free | Professional schedules/results advertised; actual oldest record not measured. Detailed history 30 days, older summaries | Documented per-map K/HS/A, IDs/names, rounds; examples include null HS/assists/rounds. No authenticated retrieval | Account/key; 500 requests/30 days shared by account, average 10/min. Free live delay 60s plus upstream scoreboard delay. Beta; unmeasured reliability | API use allowed, but explicitly not rights-cleared data. Project retention/ML rights unresolved. Hold for account and rights review |
| EsportsOdds public sample | Fixed EWC 2026 and CCT Europe 2026 Series 7 completed events advertised. One EWC final measured | Actual per-map K/HS/A, player/team IDs, map scores, team-round counters; map rounds_played null | No account; published token. 2 requests/sec/IP, 500/day/IP and shared 10,000/day. Cursor API; current/live outside scope. Pilot succeeded; uptime unproven | Evaluation/building permitted; no sample redistribution or production use. Subscription ML grant is not assumed for sandbox. Selected private POC |
| Jamie Packer Playstyle & Roles 2024 | Professional 2024 player aggregates, not match history | Steam IDs, style/role aggregates; no requested map/event chronology | Public versioned CSV; no current-match refresh contract/SLA | CC BY 4.0, credit author and role source. Auxiliary research candidate; accuracy not audited |
| PureSkill competitive CS2 | Community matches; professional tournament coverage not established | Anonymized identifiers; not identity-linked professional match records | Static public dataset, no tournament feed | CC BY-NC-SA restrictions; not primary professional source |
| FACEIT | Platform matchmaking/hubs/competitions. Professional players do not make matchmaking professional tournaments | Match/player history and stats; exact K/HS/A/round completeness not sampled | Developer server-side key; pagination. Account quotas/history/reliability unverified | Retention/ML/use review required; no connection |
| PandaScore free fixtures | Past/future schedules and context; detailed statistics separate | Team/player context; no free detailed map-statistics assumption | Free token, advertised 1,000/hour; no requests | Stats plans non-betting only; intended prediction/research use needs clarification. Context candidate |
| GRID | Official server-origin, entitlement-specific professional coverage | Existing Central Data/Series State selectors; actual entitled fields unverified | Adapter retained disabled; no key or individual free/trial entitlement verified | Future official source after agreement; no purchase/outreach |

Evidence: [Cito terms](https://www.citoapi.com/terms/),
[quotas](https://docs.citoapi.com/docs/rate-limits/),
[match fields](https://dashboard.citoapi.com/docs/api/cs2/matches/);
[EsportsOdds sample scope](https://docs.esportsodds.gg/docs/sandbox),
[terms](https://esportsodds.gg/terms);
[Jamie Packer](https://github.com/Jamie-Packer/cs2-playstyle-dataset-2024),
[PureSkill](https://docs.pureskill.gg/datascience/old/cs2/csds/),
[FACEIT](https://docs.faceit.com/docs/data-api/),
[PandaScore](https://www.pandascore.co/pricing), [GRID](https://grid.gg/plans/).

Cito API permission is not a grant of underlying third-party sporting rights.
Documentation examples are not ingestion evidence. EsportsOdds describes combining
public sources and parsing match data; sampled records do not expose complete upstream
lineage. Two providers can share upstream data, so agreement is not necessarily an
independent statistical check. [Methodology](https://esportsodds.gg/methodology).

## Table-tennis comparison

| Source | Coverage/history/identity | Dates/status/format/scoring | Automation/reliability | Rights/decision |
|---|---|---|---|---|
| lathise2025 sample | Actual 2,000 rows, 39 league labels, 1,316 opaque player IDs, June 25–October 20, 2026. Four priority leagues present | Day, winner, sets won. No exact time, status, best-of, game scores, points or official ID mapping | Pinned GitHub GET; static snapshot, no live feed/SLA. Evaluator GET succeeded | CC BY 4.0 sample/docs only; retention/adaptation with attribution. Full dataset excluded. Accuracy and upstream provenance unresolved; limited evaluation only |
| Lossbeater free sandbox | Challenger Series only; fixed 90 trading days before June 30, 2026. Paid feed advertises target leagues | Schema has opaque IDs/names, kickoff/status, nullable best-of, per-set points/closed flag. Live points mean current game, not match totals | Account/key; fixed sample with replayed day, not current sport. Cursor/change-feed/stream interfaces. Free monthly allowance depends on dashboard; no calls made | Building/testing only; expressly excluded from paid retention/AI grant. No training-example export. Future integration sample, not target-league free feed |
| TableTennisAPI / DeveloperData | Professional archive advertised since Dec 2024; free only yesterday/today/ahead. Regional league/identity coverage unverified | Match/player/date/status routes; **free game scores null**. Best-of/point totals unverified. Planned point-by-point is not accepted evidence | Google account/key; 50/day, 10/min, paged JSON. No free live endpoint. Homepage timed out twice; docs reachable, API unmeasured | Own-work/apps use permitted; bulk database rebuilding/competing services prohibited. ML/long-term retention clarification needed; no point-score solution |
| PongIQ | Published community tournaments; target professional leagues not established | Documented IDs/names, times/status, best-of, game scores/live fields; not actual verified records | Free read-only API, no key, ~10s cache; no numerical quota/SLA promised | Access/caching invited; archival/ML rights not established. Not primary professional dataset |
| Official Setka Cup | Official reference; fetched page was app shell; historical depth unknown | Requested identities/dates/status/format/scores/points not verified from page | No permitted bulk API established; no hidden endpoint access | Public viewing is not retention/ML permission; authorized export inquiry candidate |
| Official TT Elite Series | Tournament/results/rankings/player pages | Exact historical depth and requested scoring fields not sampled | No free licensed bulk API/quota established | Good corroboration reference; no automated ingestion grant found |
| Official TT Cup | Competition site/handbook; similarly named competitions must be distinguished | Rules are not match-specific final records; target fields/depth unverified | No free authorized API established | Handbook copyright is not open-data permission; no harvesting |
| Czech Liga Pro archives | Present in sample and third-party archives; official identity-resolved feed not established | Date-only sample; official player/score mapping unresolved | No accepted automated source | Never equate with Russian Liga Pro, Czech Extraliga or all federation results |
| ITTF/WTT and TabT | International/federation results; four priority leagues not established | Exact historical scoring fields not validated | ITTF results fetch failed; WTT has described API licensing. TabT offers API software | TabT AGPL covers code, not automatically federation data; no accepted free ML archive |
| Sportradar v2 | Licensed coverage; confirm each target league | IDs, results, timelines conditional on coverage; format/game scores need trial verification | Authentication; season discovery up to three seasons. Account quota/reliability unmeasured | Future licensed option; trial, archive, retention/ML rights require agreement |

Evidence: [TT sample](https://github.com/lathise2025/table-tennis-elo-dataset),
[pinned license](https://raw.githubusercontent.com/lathise2025/table-tennis-elo-dataset/9eba2ade435ce27b4f3dcbd5aafc6bfbcd52d534/LICENSE),
[CC BY](https://creativecommons.org/licenses/by/4.0/);
[Lossbeater sandbox](https://tt-lossbeater.com/api),
[match fields](https://tt-lossbeater.com/api/reference/match),
[limits](https://tt-lossbeater.com/api/limits),
[terms §13](https://tt-lossbeater.com/legal/terms-of-service);
[TableTennisAPI plan](https://tabletennisapi.com/pricing),
[terms](https://tabletennisapi.com/terms);
[PongIQ](https://www.pongiq.app/developers),
[Setka](https://tabletennis.setkacup.com/en/),
[TT Elite](https://www.tt-series.com/), [TT Cup](https://ttcup.com/),
[handbook](https://ttcup.com/terms-and-regulations-information/),
[ITTF/WTT API licensing](https://www.ittf.com/2022/03/24/tt-england-use-wtt-results-system-2022-national-championships/),
[TabT](https://github.com/gfrenoy/TabT-API),
[Sportradar](https://developer.sportradar.com/table-tennis/reference/overview).

GitHub unauthenticated metadata API permits 60 requests/hour; this is not a promised
raw-file quota or feed SLA. The pilot reads one pinned CSV.
[GitHub limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api).

## Actual CS2 proof of concept

Seven GETs retrieved coverage, one match list row, detail, maps, statistics, rounds
and lineups. One completed series; four maps; ten distinct player IDs; 40 player-map
rows plus ten separate series totals; 200 team-round rows representing 100 distinct
map/round pairs. K/HS/A were non-null nonnegative integers on all 50 stat rows.
Per-map sums matched series totals; round counts matched map score sums. These
internal checks found no issues, but are not a full statistical audit.

All four map `rounds_played` fields were null. Separate round rows provide counted
observations; missing values were not overwritten. Two lineup lists each contained
seven IDs, so neither is assumed to be the actual five-player lineup. Handles and
Steam IDs were not obtained. Match-list pagination remained; only one series was read.

The organizer's championship result corroborates the winner and series score.
This reference check neither imports an archive nor validates detailed player stats.
Independent HS/assist verification remains incomplete.
[Organizer result](https://ewc-web.prod.esf-systems.com/en/competitions/2026/cs2).

Zero live matches retrieved. Live capability labels in `/coverage` are service
metadata, not live match evidence. Local first-observed timestamps are never backdated.

## Actual TT proof of concept

Pinned commit `9eba2ade435ce27b4f3dcbd5aafc6bfbcd52d534`: 201,906-byte CSV, 2,000
unique match IDs, 1,316 opaque player IDs and 13 columns. Checks found no duplicate
match IDs, missing required result fields, self-matches, invalid/future dates,
negative/tied set outcomes or winner/set-score contradictions.

| Actual sample label | Rows |
|---|---:|
| Setka Cup | 605 |
| TT Elite Series | 647 |
| TT Cup | 313 |
| Czech Liga Pro | 348 |
| Setka Cup Women | 20 |
| Other labels | 67 |

Labels are not official competition mappings. Other labels include doubles; they
must not silently join singles models. Sets won do not prove best-of or completion:
retirement/walkover context is absent. Dates describe the sample, not exhaustive
history. Individual game scores and point totals cannot be recovered from sets won.

Credit: lathise2025, *Table Tennis Pre-Match Elo Ratings*, linked above, CC BY 4.0.
Raw sample retained unchanged; these summaries are new analyses. Supplied Elo,
solidity and `p_model` are ignored as features: pre-match/no-leakage claims cannot
be established without order/publication history. README and license/dictionary
disagree on full-dataset counts; no full/paid dataset was retrieved.

## Remaining gates

Samples remain private, hash-addressed, unreconciled and `training_eligible=false`.
No production tables, model outputs or GUI changed. Existing GRID/as-of safeguards
remain intact. Future accounts/rights needed: Cito account and retention/ML scope;
Lossbeater sandbox account only for Challenger testing; TableTennisAPI account and
archive/ML clarification; GRID/Sportradar entitled research/trial terms. No accounts,
subscriptions or cloud resources were created; no dependency installation was needed.

Before production require official identities, field missingness/definitions,
independent cross-date/league counter checks, final/corrected lifecycle evidence,
retention/ML permission and sufficient representative temporal evaluation data.
No source has passed that combined gate. The phase plan retains checkpointed backfill,
incremental updates, freshness and verified prediction refresh as acceptance work.
