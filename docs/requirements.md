# Acceptance map

## Latest automatic-feed milestone

| Requirement | Current state |
|---|---|
| Automatic APIs primary | Plan updated; GRID first, FACEIT/PandaScore evaluated, Sportradar TT evaluated |
| GRID adapter | Implemented, synthetic transport tests pass; no entitled real-data validation yet |
| Backfill/incremental/pagination/retry | Bounded pilot, resumable checkpoints, off-by-default polling |
| Database lineage | Additive migration applied, append-only observations, first-observed availability |
| Freshness | Authenticated provider status and actual-field inventory; never-retrieved shown honestly |
| Live vs final | Separate scheduled/live/provider-finished; all unvalidated and training-ineligible |
| Prediction refresh | Blocked change requests only; qualified-model refresh is future work |
| Demo parsing | Preserved as optional independent verification/enrichment |
| First real-data pilot | BLOCKED: provider account/key, scope and reviewed use rights |

No synthetic test response is counted as a provider observation or dataset acceptance.
The older demo-centered acquisition gate is superseded by automatic feed acceptance.

The V2 continuation supersedes conflicting V1 requirements. Code existence alone is not acceptance.

## Current V2 milestone checklist

| Milestone | Status | Evidence / remaining gate |
|---|---|---|
| Phase 1A operation | Completed | Actual HTTP, DB permissions, outage and shutdown checks; 14 original tests |
| Shared sport boundaries | Implemented | Typed contracts; sport statuses; no second application |
| Source comparison and plans | Completed research | Source/architecture/CS2/TT reports; account-specific facts explicitly unknown |
| Phase 2 local intake software | In progress | 13 new tests; parser/Parquet/quarantine prepared; no authentic success case |
| Phase 2 real-data acceptance | Blocked | Need permitted professional demo plus authorized independent reference statistics |
| Phase 3 normalized storage/features | Not started | Alembic revisions, canonical identities and full leakage suite |
| Phase 4 CS2 prediction/validation | Not started | Sufficient real data, chronological evaluation, baseline/calibration evidence |
| Phase 5 table tennis | Research plan only | Applicable league/scoring data rights and coverage |
| Phase 6 shared optimizer | Not started | Verified rule versions and correlated outcome models |
| Phases 7–9 | Not started | Complete backend, then GUI, then final hardening |

27 tests pass; lint/format and compatibility checks pass. No model or real-data
acceptance requirement is marked complete. For original top-ten mapping, P4–5 below
now maps to V2 P4 CS2 validation and V2 P5 TT validation respectively.

## Historical V1 acceptance map (retained for traceability)

| Phase | Acceptance gate | Current state |
|---|---|---|
| 0 Audit | Verified tool/hardware report; owner approval | Approved |
| 1 Foundation | Isolated tools/repo/DB; lockfile; API auth; tests; documentation | Implemented; see progress report |
| 2 Acquisition | Permitted authentic records; provenance; parsing/reconciliation tests | Blocked on source selection/access |
| 3 Storage/features | Migrations; constraints; point-in-time features; leakage and cache tests | Pending |
| 4 Models | Real-data baselines, round/map distributions, comparable reproducible experiments | Pending |
| 5 Qualification | Chronological evaluation/calibration; owner-approved evidence-based policies | Pending |
| 6 Entries | Authorized lines; verified rules; correlated simulation; payout/settlement tests | Pending |
| 7 Backend | Complete APIs, refresh, paper tracking, monitoring, integration/security tests | Pending |
| 8 GUI | Qualified backend; real API integration; workflow and responsive tests | Pending |
| 9 Hardening | Benchmarks, security review, backup/restore drill, operating documentation | Pending |

## Mandatory top-ten engineering requirements

| Requirement | Planned evidence / tests | Status |
|---|---|---|
| Authentic data | Source rights, hashes, identifiers, timestamps; quarantine tests | Pending P2 |
| No future leakage | Availability-time joins; future roster/veto and duplicate adversarial fixtures | Pending P3 |
| Chronological evaluation | Disjoint match groups, walk-forward splits and untouched final holdout | Pending P4–5 |
| Baseline comparisons | Same dataset/splits; count and opponent-adjusted baselines | Pending P4–5 |
| Calibrated probabilities | Log loss/Brier/calibration by category with sample sizes and intervals | Pending P5 |
| Context adjustments | Roster/map/opponent availability checks and feature ablations | Pending P3–5 |
| Statistical/data tests | Reconcile real demo totals to authoritative records | Pending P2–3 |
| Reproducibility | Data/feature/model hashes, versions, seeds, experiment lineage | Dependency lock only; rest pending |
| Uncertainty/drift | Abstention, calibration drift, freshness checks | Explicit unavailable status only; rest pending |
| Realistic paper outcomes | Captured lines/timestamps, versioned payouts, push/void reconciliation | Pending P6–7 |

## Owner defaults

3 legs; V2 requested range 2–6 subject to actual rules; balanced strategy; risk 35/100;
all eligible categories; mix statistics/scopes; customize legs; paper mode only.
The API exposes these defaults but reports zero verified eligible leg counts.
Preference editing, saved profiles, ranking, and predictions are not implemented yet.

All other detailed requirements remain in the master specification and will receive
implementation/test mappings as their phase begins. No performance target is measured yet.
