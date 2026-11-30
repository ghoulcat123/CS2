# CS2 source comparison — 2026-11-12

**Controlling update:** authorized automatic feeds are primary. GRID is the first
implementation target; FACEIT/PandaScore supplement only under verified rights.
Demo parsing is optional independent verification/enrichment. See
`automatic-feeds-plan.md` for current implementation, status and access prerequisites.

Research only; no account opened, API key obtained, subscription purchased, or match
dataset imported. Unknown means not established, not zero or unavailable forever.
Technical suitability and permission are evaluated separately.

| Source | Authority/auth | Coverage and depth | Identity/provenance | Recommendation |
|---|---|---|---|---|
| GRID Open Access / commercial | Official rights-holder feed; account/API credential required | OA Central Data discovers series; Series State supports final state, map and round drill-down. Exact CS2 history/count/tournaments and K/HS/A fields depend on entitled schema | Provider IDs and series/tournament context; strong prospective lineage | Best official-feed candidate. Confirm actual use permission and schema before implementing remote adapter |
| FACEIT Data API | Official platform; server-side bearer API key | Match details/stats and player history endpoints; FACEIT matchmaking and platform competitions, not assumed professional coverage | Platform match/player/team IDs; retain provider aliases | Useful platform-validation alternative; isolate matchmaking from professional training |
| PandaScore | Commercial provider; account/token | Free schedule/results/context; detailed historical per-game data in a paid tier; precise CS2 K/HS/A and round fields not audited | Structured match/team/player IDs | Context candidate and possible paid statistics route; use-case licensing must be confirmed |
| Organizer/owner-provided demo | Original organizer or authorized owner export; varies | Professional maps; native events may support K/HS/recorded assists/damage/rounds | Steam IDs/source IDs; independent reference needed | Optional cross-check/enrichment only; not primary acquisition |
| OpenCS2 demo mirror | Unofficial research mirror; public HF files | Dataset viewer shows about 1.99k rows at examined revision; not independently enumerated. Demo/analysis/metadata links and map events | HLTV match IDs, Steam IDs, filenames and pinned repository revision | Technically promising, but original tournament rights are unresolved; do not ingest yet |
| Awpy / demoparser2 | MIT-licensed parser software, not data providers | Extract only what an input demo contains; no licensed match archive supplied by installation | Parser version plus raw demo hash | Awpy 3.3.0 selected; secondary parser deferred until a measured discrepancy justifies it |

| Source | Freshness/quotas/cost | Missingness/retention/use restrictions | Research and downstream comparison |
|---|---|---|---|
| GRID | OA quota/history cutoff unknown; commercial plans custom-priced | OA excludes Series Events, File Download and Stats Feed. Retention/export/training rights need agreement. Current media plan excludes betting-related use | Confirm private hypothetical-entry use explicitly; a commercial tier may be appropriate, not a reason to reject source quality |
| FACEIT | Quota, archival retention and export conditions unverified; no costs incurred | Exact per-match stat completeness not sampled; professional coverage cannot be inferred from a player being professional | Validate platform terms and intended use before storing records; no domain transfer assumed |
| PandaScore | Free context: €0/game/month, 1,000 requests/hour; historical tier advertised from €400/game/month, 10,000/hour | Advertised stats plans are non-betting only; prediction-related offering requires sales discussion; no sampling, missingness unknown | Ask for correct license for this use; do not treat the price as an approved purchase |
| Organizer/owner demo | One-off transfer; update cadence/quota depend on source; costs unknown | Need rights to parse, retain raw/derived data, and separately train/use downstream; reject incomplete maps | Best pilot when rights supplied; availability timestamps and reconciliation source required |
| OpenCS2 | Public snapshot; no freshness SLA or request quota established | CC BY 4.0 label plus explicit obligation to honor original tournament terms. Missingness not measured; viewer count is not quality validation | Do not equate uploader license with all underlying rights; no raw or derived records imported |
| Parsers | Local compute, no feed quotas; MIT software | Parser license does not license demos. Parser success does not prove correctness | Reconcile independently, especially assists and headshots |

## Sources and material findings

- [GRID quickstart](https://grid.helpjuice.com/client-help/open-access-quickstart):
  documents `https://api-op.grid.gg/central-data/graphql` and
  `https://api-op.grid.gg/live-data-feed/series-state/graphql`, date filtering and
  cursor pagination. Do not invent query fields beyond entitled schema.
- [GRID plans](https://grid.gg/plans/): the old open-access page now redirects here;
  product rights are agreement-specific. Do not infer that existing OA docs guarantee
  new-account eligibility or free access for this use case.
- [FACEIT authentication](https://docs.faceit.com/docs/data-api/) and
  [endpoint reference](https://docs.faceit.com/api/data/): reference fetch timed out
  twice in this research tool; indexed official reference exposes match stats/history.
  Live schema, quotas and downstream rights remain unverified.
- [PandaScore pricing](https://www.pandascore.co/pricing): separates free fixtures
  from detailed history and restricts advertised statistics plans by usage.
- [OpenCS2 original dataset card](https://huggingface.co/datasets/blanchon/opencs2_dataset_demo):
  inspected revision `912a363098feec3f220e41d68634d2f71676c28b`. No mirrors downloaded.
- [Awpy repository](https://github.com/pnxenopoulos/awpy),
  [API](https://awpy.readthedocs.io/en/latest/api.html),
  [datasets](https://awpy.readthedocs.io/en/latest/datasets.html): installed API checked
  locally (`Demo(path)`, `load(*datasets)` and available datasets). The library's
  aggregate assists include additional flash contributions; they are not a safe
  substitute for recorded-assister counts or a contest settlement definition.
- [demoparser2](https://github.com/LaihoE/demoparser): MIT, Python query interface
  `DemoParser(...).parse_event(...)`; secondary option, not installed directly.

## Minimum acquisition decision

Owner confirmed no provider access. Primary route: request GRID Central Data/Series
State access with explicit private hypothetical-entry use, retention/training rights
and historical/stat entitlement confirmation, then run a bounded automatic API pilot.
A key alone is not evidence of use rights. Demos remain optional independent checks,
not a fallback primary acquisition requirement.
No outreach was sent on the owner's behalf.

## Contest-rule research, not enabled eligibility

[Player Picks](https://www.prizepicks.com/help-center/player-picks) currently describes
2–6 selections, cross-sport/stat combinations and restrictions including at least two
teams, same-player exceptions, and a Colorado minimum of three. These are not a full
jurisdiction/account/prop-specific eligibility proof. [DNP rules](https://www.prizepicks.com/help-center/dnps-reboots-and-ties)
include tier reversion, refunds and team-composition effects; push/void/partial payouts
need versioned settlement tests. No verified payout table or EV engine is enabled.
