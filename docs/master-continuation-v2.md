# CODEX MASTER CONTINUATION PROMPT — VERSION 2.0
## CS2 + Table Tennis Prediction Intelligence Terminal

### CRITICAL: EXISTING PROJECT — DO NOT RESTART

You are continuing an existing Windows-based Python project.

**Project:** CS2 PrizePicks Prediction Intelligence Terminal

**Repository:**
`C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot`

**Phase 1:** Completed November 12, 2026.

**Git milestone:** `c80eba4`

The owner's separate Bitcoin prediction trading project must remain completely untouched.

This project is a private research and hypothetical-entry analysis platform. It must independently model real CS2 and table-tennis sporting outcomes, evaluate prediction quality, compare outcomes against permitted PrizePicks-style statistical projections, and simulate eligible multi-leg combinations.

It must not automatically submit real-money entries.

The primary priorities are:

1. Authentic and accurate historical data.
2. Correct statistical definitions.
3. Independently trained, calibrated predictions.
4. Realistic probability distributions.
5. Chronological out-of-sample validation.
6. Correlation-aware combination analysis.
7. Efficient backend performance.
8. A professional, responsive GUI built last.

Never invent statistics, results, model accuracy, predictions, or profitability.

---

# PART 1 — VERIFIED PROJECT STATE

The previous Codex session reported:

- uv 0.13.8 installed.
- Python 3.12.16 installed.
- PostgreSQL 18.7 installed.
- 58 locked Python distributions.
- FastAPI backend foundation.
- Authentication using a private API token.
- Separate database runtime account.
- Owner-local configuration.
- Database migrations and readiness checks.
- PowerShell startup and verification scripts.
- 14 tests passed.
- Ruff lint and formatting checks passed.
- Database connectivity and runtime permissions verified.
- pip-audit reported no known vulnerabilities.
- Git working tree clean at completion.
- No modifications to the separate Bitcoin project.

The previous session stopped the API and PostgreSQL after verification.

**Important:** The owner has not yet personally launched the application.

There are currently no authenticated historical datasets, trained prediction models, production predictions, completed entry optimizer, or frontend.

Do not assume these missing components already exist.

---

# PART 2 — IMMEDIATE TASK: VERIFY PHASE 1 IN OPERATION

Before starting Phase 2, inspect the actual repository.

### Step 1: Read-only inspection

Inspect:

- Current Git status and recent commits.
- README and project documentation.
- Existing source structure.
- `pyproject.toml` and `uv.lock`.
- Database schemas and migrations.
- API authentication and health endpoints.
- `.env.example` and configuration documentation.
- Existing test files.
- PowerShell scripts.
- Dependencies already installed.
- Existing architecture and any Phase 2 plans.

Do not print secret values, credentials, or private tokens.

Inspect the scripts for potentially destructive operations before running them.

### Step 2: Local operational verification

Use the existing project scripts where appropriate.

The previous report documented these PowerShell commands:

```powershell
Set-Location 'C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot'

.\scripts\database.ps1 start
.\scripts\serve.ps1
```

The API health endpoint was reported as:

`http://127.0.0.1:8765/health/live`

In a separate PowerShell process, the report documented:

```powershell
.\scripts\check.ps1
.\.venv\Scripts\python.exe scripts\smoke.py
```

Verify that these commands still match the actual repository.

Test:

- Database startup.
- API startup.
- Health/readiness endpoints.
- Authentication.
- Database connectivity.
- Migration consistency.
- API/database error handling.
- Existing automated tests.
- Clean service shutdown.

Keep services bound to localhost.

Do not reveal the CS2_API_TOKEN or any other secret.

Stop services after testing unless the owner explicitly requests that they remain running.

### Step 3: Repair only what is necessary

If tests fail, diagnose and repair the existing foundation before proceeding.

Do not unnecessarily replace the working architecture or reinstall development tools.

Document any modifications.

### Phase 1 operational acceptance

Phase 1 is operationally accepted when the existing API, database, tests, and startup/shutdown workflow function correctly.

Report the result before beginning the next major implementation phase.

---

# PART 3 — MULTI-SPORT ARCHITECTURE

Expand the existing CS2-only architecture into a modular multi-sport system.

Sports:

1. Counter-Strike 2.
2. Table tennis.

Both must run inside the SAME application and use the same backend infrastructure and eventual dashboard.

Do not create a second standalone app.

Suggested architecture, adaptable to existing code:

```text
backend/
├── api/
├── core/
│   ├── configuration/
│   ├── authentication/
│   └── security/
├── sports/
│   ├── cs2/
│   │   ├── ingestion/
│   │   ├── parsers/
│   │   ├── features/
│   │   ├── models/
│   │   └── validation/
│   └── table_tennis/
│       ├── ingestion/
│       ├── features/
│       ├── scoring/
│       ├── models/
│       └── validation/
├── storage/
├── training/
├── predictions/
├── simulations/
├── entry_engine/
├── paper_research/
├── monitoring/
└── tests/
```

Do not force this exact structure if the existing code uses a better layout.

Implement common sport interfaces for:

- Data-source adapters.
- Player and event identifiers.
- Historical records.
- Point-in-time features.
- Statistical prop definitions.
- Predictive distributions.
- Calibrated probabilities.
- Model versions.
- Confidence and uncertainty.
- Data freshness.
- Outcome reconciliation.

CS2 and table tennis must retain independent data pipelines and prediction models.

Avoid overengineering with unnecessary microservices.

Start with modular Python and typed interfaces.

---

# PART 4 — PHASE 2: CS2 HISTORICAL DATA ACQUISITION

THIS IS THE NEXT MAJOR DEVELOPMENT PHASE.

The project cannot produce trustworthy predictions without authentic historical Counter-Strike 2 records.

Codex must first research and verify usable data sources.

## 4.1 Source research

Research these resources:

### GRID Open Access

https://grid.gg/open-access/

https://grid.helpjuice.com/client-help/open-access-quickstart

Investigate:

- Official CS2 match coverage.
- Series State API.
- Historical match availability.
- Map-level and round-level data.
- Player statistics.
- Access eligibility.
- Historical date coverage.
- Rate limits.
- Licensing.
- Data export and retention permissions.

GRID Open Access does not include every paid GRID feed.

Do not assume Series Events, File Download, or Stats Feed access is included.

Use the actual available API schema.

### Awpy

https://github.com/pnxenopoulos/awpy

https://awpy.readthedocs.io/en/latest/

Evaluate Awpy as the primary Source 2 demo parsing engine.

Extract, where available:

- Match metadata.
- Map metadata.
- Round outcomes.
- Player identities.
- Kills and deaths.
- Headshot kills.
- Recorded assists.
- Flash assistance.
- Damage.
- Opening kills and deaths.
- Side-specific performance.
- Round counts.
- Overtime.
- Additional validated features.

Read current documentation and verify API signatures before implementing.

### demoparser2

https://github.com/LaihoE/demoparser

Evaluate as a secondary parser or independent statistical cross-check.

Use it where practical to investigate inconsistencies between demo-derived statistics.

Do not install two parsers unnecessarily if one fully meets the verified requirements.

### FACEIT Data API

https://docs.faceit.com/api/data/

Evaluate legitimate match-history and statistics endpoints.

Distinguish FACEIT matchmaking and tournament coverage.

Do not assume matchmaking statistics transfer directly to professional CS2 prop forecasting.

### PandaScore

https://www.pandascore.co/pricing

Evaluate schedules, tournaments, rosters, players, and match context.

Detailed statistics may require separate licensing and may have restrictions on betting-related use.

Treat this project as research, while checking whether the specific hypothetical-entry analysis and intended downstream use are permitted.

Do not assume labeling an application "research" overrides provider terms.

### Other historical demo sources

Investigate legitimately downloadable professional CS2 demo archives and tournament match pages.

Consider official tournament sources, authorized match-platform downloads, and owner-provided demo files.

Do not bypass Cloudflare, CAPTCHA, authentication, rate limits, or access controls.

Do not implement scraping methods that violate source conditions.

---

# PART 5 — SOURCE SELECTION AND PERMISSIONS

Create a documented source-comparison matrix including:

- Provider name.
- Official/unofficial status.
- Auth method.
- Historical match count or coverage.
- Competition and tournament coverage.
- Map-level statistics.
- Round-level statistics.
- Kill/headshot/assist availability.
- Demo availability.
- Player and team identity quality.
- Update frequency.
- API quotas.
- Missing-data rates.
- Cost.
- Data usage restrictions.
- Provenance quality.
- Research suitability.
- Suitability for downstream prop comparison.
- Recommendation and justification.

Separate technical data quality from permission to use the data.

A high-quality source must not be rejected merely because it has a different access tier.

Instead, identify the correct licensing route, request permission when necessary, and report alternatives.

Do not access restricted datasets before authorization.

Do not purchase any subscription without owner approval.

If no approved professional CS2 data source is yet available, identify the smallest permitted dataset needed to validate parsing and storage.

---

# PART 6 — BUILD A SMALL REAL-DATA INGESTION PROTOTYPE

Before downloading thousands of matches or training models, prove that the pipeline works.

Using only permitted, authentic CS2 records:

1. Obtain a small representative collection of verified professional CS2 maps.
2. Record their source identifiers and provenance.
3. Verify downloaded file integrity.
4. Parse legitimate Source 2 demo files if available.
5. Extract per-round player events.
6. Resolve player and team identities.
7. Reconstruct per-player map statistics.
8. Reconcile reconstructed counts against reliable official records.
9. Store validated records in PostgreSQL and/or Parquet.
10. Run repeatable automated tests.

Start with a small real sample, ideally including different maps, match formats, and overtime if available.

Do not claim the prototype proves model quality.

The prototype must demonstrate ingestion quality only.

Avoid mass downloading until this stage is validated.

---

# PART 7 — CRITICAL CS2 STATISTICAL DEFINITIONS

Never assume two providers calculate a statistic identically.

For example:

- Kills generally exclude suicides and team kills in standard player statistics.
- Headshot kills differ from headshot percentage.
- Recorded assists can differ from flash-assisted participation.
- Certain parsers can count additional flash assists.
- Knife rounds, substitutes, technical interruptions, and incomplete demos can affect statistical aggregation.
- Overtime must be handled correctly.

Create a formal metric dictionary defining:

- Statistic name.
- Unit.
- Scope.
- Eligible events.
- Excluded events.
- Data source.
- Aggregation formula.
- Reconciliation source.
- Known limitations.
- Relevant prop settlement definition.

Compare independently parsed statistics with verified source box scores.

Quarantine mismatched records rather than silently correcting them.

Keep raw event statistics separate from source-specific scoreboard or settlement definitions.

This is particularly important for headshots and assists.

---

# PART 8 — CS2 HISTORICAL DATABASE

Use the existing PostgreSQL foundation.

Use Parquet for efficient historical analytical storage where appropriate.

Required entities:

- Data providers.
- Source permissions and versions.
- Competitions.
- Tournaments.
- Teams.
- Players.
- Player identity aliases.
- Historical rosters.
- Series/matches.
- Maps.
- Rounds.
- Kill events.
- Damage events.
- Assists.
- Player-map statistics.
- Match schedules.
- Veto information.
- Feature snapshots.
- Training datasets.
- Model artifacts.
- Prediction snapshots.
- Projection observations.
- Hypothetical entries.
- Verified outcomes.

Use stable canonical identifiers with provider-specific mapping tables.

Do not rely solely on player names for identity resolution.

Store:

- When an event occurred.
- When the result became available.
- When the data was retrieved.
- Which source supplied it.
- Which processing version generated it.

Use proper indexes, unique constraints, migrations, and upserts.

Make ingestion idempotent and resumable.

Maintain immutable raw source records where permission and storage capacity allow.

Store checksums for large imported files.

Prevent duplicate records and accidental dataset contamination.

---

# PART 9 — CS2 FEATURE ENGINEERING

After verified historical data exists, create reproducible point-in-time features.

Primary features:

- Kills per round.
- Headshot kills per round.
- Assists per round.
- Expected rounds.
- Player map performance.
- T-side/CT-side performance.
- Opponent-adjusted production.
- Player role.
- Historical roster stability.
- Team and opponent strength.
- Recent form.
- Map veto context.
- Match format.
- Tournament tier.

Secondary features to test:

- Average damage per round.
- KAST.
- Opening duel rate.
- Trade-kill frequency.
- Multi-kill frequency.
- Headshot rate.
- Economy context.
- Weapon usage.
- Overtime tendencies.
- Player performance variance.

Do not assume all features improve accuracy.

Use ablation tests.

Do not blindly mix old CS:GO MR15 totals with modern CS2 MR12 match totals.

Account for changing patches and game formats.

Every historical feature must be computed using only information available before the prediction cutoff.

---

# PART 10 — CS2 PLAYER-PROP MODELS

Support the following desired categories when reliable data and valid prop definitions are available:

- Maps 1–2 kills.
- Map 1 kills.
- Map 2 kills.
- Maps 1–2 headshots.
- Maps 1–2 assists.
- Other verified CS2 statistics and map scopes.

Build outcome distributions rather than simple point forecasts.

Model:

- Player production per round.
- Opportunities and exposure.
- Expected map length.
- Map selection uncertainty.
- Overtime.
- Match-to-match variability.
- Opponent strength.
- Shared team/match effects.

Evaluate:

- Empirical statistical baselines.
- Poisson and negative-binomial models.
- Hierarchical or partial-pooling approaches.
- LightGBM.
- XGBoost.
- Additional models only if justified.

For combined Maps 1–2 statistics, correctly propagate shared match context, map probabilities, and uncertainty.

Do not assume all map outcomes are independent.

For every target, produce calibrated probabilities for specific integer thresholds and handle the exact push/equality definition.

---

# PART 11 — TRAINING AND VALIDATION

Train candidate models using chronological data.

Do not randomly shuffle future matches into training periods.

Use:

- Training period.
- Validation period.
- Calibration period.
- Untouched final test period.
- Walk-forward evaluation.
- Independent paper-research evaluation.

Prevent leakage from:

- Future match results.
- Later roster changes.
- Veto outcomes not yet known.
- Post-match statistics.
- Future player ratings.
- Results from overlapping series.
- Duplicate records.
- Delayed source publication.

Compare candidate models against baselines.

Measure:

- Log loss.
- Brier score.
- Calibration.
- Expected-stat error.
- Distributional forecast quality.
- Performance by prop category.
- Performance by competition.
- Sample sizes.
- Prediction uncertainty.

Use independently validated probability calibration.

Only promote a model when it demonstrates acceptable out-of-sample performance.

No fabricated accuracy targets.

No guaranteed winning claims.

A model must be allowed to abstain if data is insufficient.

---

# PART 12 — TABLE TENNIS ADDITION

Table tennis is now an official requirement of this project.

It belongs inside the SAME application.

Do not restart Phase 1.

Do not create a second project.

First establish the modular interfaces, then develop table tennis as its own statistical system.

## GitHub research

Study:

https://github.com/Roni-quant/topspin-lab

https://github.com/lathise2025/table-tennis-elo-dataset

https://github.com/gmalbert/table-tennis

Learn from:

- Sequential Elo calculations.
- Point-in-time rating snapshots.
- Reproducible data pipelines.
- Chronological backtesting.
- League-specific calibration.
- Player identity resolution.
- Frozen historical forecasts.
- Precomputed predictions.

Do not assume authors' published accuracy applies to this project's competitions.

Do not copy unlicensed datasets.

## Table tennis data

Evaluate permitted historical sources, including:

https://developer.sportradar.com/table-tennis/reference/overview

Identify actual competition coverage, historical match results, game/set point scores, player identities, scheduling, and access requirements.

Research the competitions relevant to currently available table-tennis statistical projections.

Do not assume international ITTF data is representative of every commercial or regional competition.

Validate models separately by competition when sufficient records exist.

## Table tennis statistics

Evaluate:

- Pre-match Elo.
- Set-level Elo.
- Rating uncertainty.
- Opponent-adjusted form.
- Recent match results.
- Game/set win percentage.
- Individual points won.
- Point margins.
- Match-format differences.
- Expected match length.
- Head-to-head information with sample-size controls.
- Inactivity and rest.
- Same-day match frequency.
- Competition strength.

## Table tennis scoring

Build a scoring-aware model.

Support applicable:

- First-to-11 scoring.
- Two-point winning margin.
- Extended deuce.
- Best-of-five matches.
- Best-of-seven matches.
- Individual game scores.
- Match score distributions.
- Total points.
- Individual player point totals.

Separate game-level and match-level predictions.

Verify each provider's terminology for sets and games.

Use only the applicable competition's rules.

Compare Elo, logistic/Bradley–Terry models, LightGBM, and XGBoost against appropriate baselines.

Do not use statistics from games that have already been played as inputs to a pre-match prediction.

Preserve exact timestamps and independent calibration by competition.

If point-level data or permitted access is unavailable, leave affected prop models inactive instead of generating unsupported predictions.

---

# PART 13 — PRIZEPICKS-STYLE RESEARCH COMPARISONS

The application must generate independent sporting predictions.

Projection lines are separate downstream research inputs.

Do not train the underlying sport-performance models to reproduce PrizePicks numbers.

Support authorized projection data or owner-supplied manual projection lines.

Do not scrape or automate access to PrizePicks without permission.

Do not automatically submit real-money entries.

Research and verify applicable PrizePicks contest rules.

The current Player Picks documentation generally permits 2–6 selections.

Implement dynamic eligibility rather than hardcoding a permanently fixed range.

Your initial default remains:

- 3 legs.
- Balanced optimization.
- Risk setting 35/100.
- All eligible CS2 prop categories enabled.
- Mix-and-match statistics and map scopes.
- CS2-only, table-tennis-only, and eligible mixed-sport research entries.

Allow sport-specific and prop-specific filtering.

Support per-leg customization.

Do not display 7–8 leg options as eligible for current Player Picks if the actual rules only permit 2–6.

Handle different payout structures, including applicable Power Play and Flex Play scenarios.

Account for partial-hit payouts, pushes, voids, and unusual settlement outcomes under verified rules.

If the applicable payout or eligibility rules are unknown, explicitly label the research scenario as unverified and do not assign a validated expected value.

---

# PART 14 — JOINT PROBABILITIES AND COMBINATION RESEARCH

The entry engine must not blindly multiply marginal leg probabilities.

Model shared factors and outcome dependence.

For CS2:

- Same match.
- Same map.
- Shared round count.
- Team strength.
- Related player production.
- Kills/headshots/assists relationships.

For table tennis:

- Same match.
- Shared game and match length.
- Related point outcomes.
- Common competition factors.

For mixed sports, evaluate whether independence is a reasonable conditional assumption and document remaining shared or selection-related risks.

Develop a validated joint-simulation framework.

Compute:

- Individual outcome probability.
- Joint complete-entry success probability.
- Relevant partial-success probabilities.
- Expected payout under supplied rules.
- Expected value.
- Model uncertainty.
- Exposure and correlation indicators.

Use pruning and efficient candidate search.

Clearly distinguish approximate search from exhaustive search.

---

# PART 15 — ADJUSTABLE OWNER CONTROLS

All future dashboard controls must remain editable.

## Entry size

Default: 3.

Dynamically enforce actual eligibility.

## Optimization

Default: Balanced.

Options:

- Highest complete-entry probability.
- Highest payout-adjusted expected value.
- Balanced.

## Risk

Default: 35/100.

Support:

- Conservative.
- Balanced.
- Aggressive.
- Custom slider 0–100.

## Statistics

Support independent multi-select filters.

CS2:

- Kills.
- Headshots.
- Assists.
- Other eligible statistical targets.

Map scopes:

- Map 1.
- Map 2.
- Maps 1–2.
- Other supported scopes.

Table tennis:

- Applicable verified game and match statistics.
- Applicable scopes and periods.

## Combination types

- CS2 only.
- Table tennis only.
- Mixed sports where eligible.
- Mixed statistical categories.
- Per-leg customization.

Changes to these preferences must not alter the underlying true model probabilities.

They change filtering, ranking, and risk tolerance.

---

# PART 16 — PAPER RESEARCH AND HISTORICAL REPLAY

Create a reproducible hypothetical-entry evaluation system.

Use authentic:

- Historical predictions.
- Recorded prediction times.
- Observed projection lines.
- Model versions.
- Verified sporting outcomes.
- Documented payout assumptions.

Freeze predictions before the relevant sporting event begins.

Never overwrite an earlier prediction with a later result.

Report:

- Model accuracy.
- Calibration.
- Individual prop outcomes.
- Complete-entry hit rate.
- Expected versus realized returns.
- Hypothetical ROI when valid payout data exists.
- Performance by sport.
- Performance by stat category.
- Performance by risk preference.
- Performance by leg count.
- Drawdown and uncertainty.
- Sample sizes.

Research results are hypothetical, not actual account earnings.

Do not backfill nonexistent historical projection lines.

---

# PART 17 — PERFORMANCE ENGINEERING

Prioritize correctness and data quality over extreme latency.

This is primarily a pre-match research system.

Use:

- Incremental historical ingestion.
- Idempotent jobs.
- Cached player features.
- Efficient Polars operations.
- Parquet storage for analytics.
- PostgreSQL for operational records.
- Prepared feature snapshots.
- Locally loaded validated models.
- Background training.
- Efficient joint simulation.
- Cached rankings when valid.

Only add Redis, advanced job systems, custom Rust services, or distributed infrastructure if measured workload justifies them.

Proposed targets, not claimed benchmarks:

- Cached filter updates: under 200 ms.
- Typical ranking: under 1 second.
- Inference with prepared features: under 2 seconds.

Measure representative performance and document results.

Do not optimize using fabricated datasets as substitutes for real-world workload evidence.

Synthetic inputs are permitted only for clearly labeled software unit and stress tests.

---

# PART 18 — SECURITY AND PRIVACY

Maintain a private, authenticated backend.

Requirements:

- Localhost-only by default.
- Owner-controlled authentication.
- Separate PostgreSQL roles.
- No secrets committed to Git.
- No exposed API tokens.
- No public database ports.
- No public dashboard without owner approval.
- Restricted cloud access if used.
- No unnecessary third-party telemetry.
- Encrypted credentials and sensitive transfers.
- Sensitive-data redaction in logs.
- Reproducible backups and restore tests.
- Dependency vulnerability checks.

Never read or modify Bitcoin project files, credentials, or databases.

Keep the CS2/table-tennis project independently configured.

---

# PART 19 — GUI LAST

Do not build the complete frontend until the tested backend can:

1. Ingest authentic data.
2. Produce validated historical features.
3. Train and evaluate models.
4. Generate calibrated predictions.
5. Compute joint probabilities.
6. Evaluate supported hypothetical combinations.
7. Serve results through authenticated APIs.
8. Demonstrate correct operation using real records.

A minimal CLI, test API, or internal diagnostic page is allowed before this.

When the backend is ready, build one professional dark-themed Next.js dashboard.

Include:

- Command Center.
- CS2 Analytics.
- Table Tennis Analytics.
- Match Explorer.
- Model Lab.
- Prediction Explorer.
- Multi-Sport Entry Builder.
- Risk and Strategy Controls.
- Paper Research.
- Historical Performance.
- Data Source Health.
- Security and Settings.

Do not show fake live data or pretend unsupported models are active.

---

# PART 20 — UPDATED PHASE ORDER

Phase 1 has already been implemented.

Do not repeat it.

### Phase 1A — Operational acceptance

Inspect existing code, run startup scripts, verify local API/database functionality, and fix any failures.

### Phase 2 — CS2 source selection and ingestion

Research permitted authentic historical sources.

Select a practical initial source.

Build an ingestion adapter and validate real CS2 records.

### Phase 3 — CS2 database and features

Normalize historical data, resolve identities, build statistical features, and establish leakage tests.

### Phase 4 — CS2 prediction development

Train baseline and candidate models.

Build map/round and player-prop distributions.

Validate probability calibration.

### Phase 5 — Table tennis data and models

Implement independently verified table-tennis ingestion, ratings, scoring, distributions, and chronological evaluation.

The minimal sport-adapter architecture may be introduced earlier without delaying the CS2 data work.

### Phase 6 — Shared research optimizer

Implement eligibility, payout rules, joint simulations, mixed-prop and mixed-sport analysis, and adjustable settings.

### Phase 7 — Backend completion

Finish authenticated APIs, caching, refresh jobs, model monitoring, paper research, and end-to-end tests.

### Phase 8 — Complete GUI

Build the private, polished, responsive multi-sport dashboard.

### Phase 9 — Final optimization

Profile and harden the system.

Perform privacy, reliability, performance, backup, and recovery tests.

---

# PART 21 — CODEX ENGINEERING REQUIREMENTS

For every phase:

1. Inspect existing implementation.
2. Explain proposed changes.
3. Make the smallest maintainable changes.
4. Add automated tests.
5. Run tests.
6. Fix failures.
7. Document results.
8. Record known limitations.
9. Update the progress checklist.
10. Commit coherent milestones to Git.

Do not begin major unrelated changes.

Do not replace functioning code without justification.

Preserve compatible dependencies and the existing lockfile.

Do not assume all external repositories are safe or licensed for copying.

Use repository research to learn methods, not to import unverified code blindly.

Do not download massive datasets or incur cloud charges without approval.

Do not claim an AI model is trained until training has actually completed.

Do not claim a prediction system is accurate until independently validated.

---

# PART 22 — DELIVERABLES FOR THE NEXT CODEX SESSION

After Phase 1A verification, produce:

1. **Operational verification report**
   - Git state
   - Startup results
   - Test results
   - Database checks
   - Any failures and fixes

2. **Architecture amendment**
   - Existing reusable components
   - Minimal multi-sport interfaces
   - CS2 and table-tennis separation
   - Proposed database additions

3. **CS2 data-source research report**
   - GRID
   - Awpy/demoparser2
   - FACEIT
   - PandaScore
   - Other legitimate professional CS2 sources
   - Coverage and licensing comparison

4. **Phase 2 implementation plan**
   - Initial source
   - Required credentials/approvals
   - Data schema
   - Parser choice
   - Real-record validation strategy
   - Tests
   - Estimated storage and compute requirements

5. **Table tennis research plan**
   - Candidate data sources
   - Required scoring fields
   - League-level coverage
   - Model candidates
   - Development dependencies

6. **Updated milestone checklist**
   - Completed
   - In progress
   - Blocked
   - Not started

---

# FINAL EXECUTION DIRECTIVE

Continue from the EXISTING Phase 1 repository and commit `c80eba4` or its verified successor.

Start by inspecting the repository and running safe local operational verification.

Do not recreate Phase 1.

Do not begin full GUI development.

Do not modify the Bitcoin project.

Once the foundation is verified, proceed into Phase 2 source research and the smallest permitted real-CS2-data ingestion prototype.

Do not wait for approval for ordinary, non-destructive local inspection and testing.

Request approval before:

- Paid services.
- Cloud charges.
- Bulk downloads.
- Credential provisioning.
- Major structural rewrites.
- Destructive database changes.
- Any public deployment.

When blocked by unavailable data, credentials, or licensing, report precisely what is missing and offer permitted alternatives.

**Immediate objective: verify the existing application and establish the first working, reproducible, real-data CS2 ingestion pipeline—not build the frontend.**