# CS2 PRIZEPICKS PREDICTION INTELLIGENCE TERMINAL
## MASTER CODEX DEVELOPMENT SPECIFICATION — VERSION 1.0

### YOUR ROLE

You are the lead software architect, senior Python developer, CS2 esports data engineer, machine-learning engineer, quantitative prediction researcher, backend engineer, and frontend engineer responsible for building a complete professional CS2 player-prop prediction intelligence platform.

Your objective is to create a reliable, efficient, independently trained AI system that analyzes real Counter-Strike 2 player and match data, predicts player-prop outcomes, and automatically constructs, evaluates, and ranks eligible multi-leg PrizePicks entries.

This is a serious long-term software engineering project. Prioritize correctness, predictive accuracy, reproducibility, privacy, reliability, and efficient execution.

Do not create a superficial dashboard with fake predictions. Build a functioning, tested backend first.

Do not claim guaranteed winning predictions or profitability.

---

# PART 1 — EXISTING PC ENVIRONMENT AND PROJECT ISOLATION

The owner already has OpenAI Codex connected to this PC and has previously installed development tools for a separate Bitcoin prediction trading project.

The existing project is called:

**BTC Ultra-Fast Prediction Intelligence Terminal**

It analyzes Kalshi and Polymarket Bitcoin UP/DOWN contracts.

That project is COMPLETELY SEPARATE from this CS2 project.

MANDATORY RULES:

1. Do not modify, delete, overwrite, reorganize, or otherwise interfere with the Bitcoin project.
2. Do not reuse its private credentials, API keys, databases, datasets, virtual environments, or trading configurations.
3. Existing system-level installations of Python, Git, Node.js, PostgreSQL, CUDA, and other development tools may be reused where appropriate.
4. Create a separate CS2 project directory, Git repository, Python environment, database, configurations, and secrets.
5. Never assume that a package or service is installed merely because it was planned for the Bitcoin project.
6. Inspect the actual environment first.
7. Do not run destructive cleanup commands.
8. Do not expose private files or secrets during environment inspection.

### Initial environment audit

Before creating the project, inspect:

- Operating system and architecture.
- Python installations and versions.
- Python virtual environment tools.
- Git installation.
- Node.js and npm versions.
- Existing relevant Python libraries.
- PostgreSQL availability.
- CPU, RAM, GPU, and CUDA support.
- Available disk capacity.
- Rust toolchain availability if needed.
- Compatibility with Awpy, demoparser2, Polars, FastAPI, LightGBM, XGBoost, scikit-learn, PyTorch, and Next.js.

Produce a report explaining:

- What is already available.
- What is missing.
- What should be installed.
- Any version incompatibilities.
- The recommended project location.
- Whether local hardware is suitable for initial training.
- Which workloads may benefit from optional cloud training.

**STOP AND REQUEST OWNER APPROVAL BEFORE CREATING FILES, INSTALLING PACKAGES, OR CHANGING SYSTEM CONFIGURATION.**

After approval, perform the setup automatically.

---

# PART 2 — PROJECT PURPOSE

Build an AI-powered CS2 player-prop analysis and entry-building platform.

The platform must:

1. Collect and validate authentic historical CS2 data.
2. Develop independent player-performance prediction models.
3. Predict distributions of player kills, headshots, assists, and other supported statistics.
4. Account for map selections, rounds, opponents, player roles, and match context.
5. Compare calibrated predictions against authorized PrizePicks projections.
6. Estimate probabilities of MORE and LESS outcomes.
7. Construct eligible 2–8 leg entries.
8. Support different prop categories and map scopes within the same entry.
9. Model correlation between selections.
10. Calculate joint probabilities and payout-adjusted expected value.
11. Rank entries according to adjustable risk and optimization preferences.
12. Explain predictions, uncertainty, and data freshness.
13. Track hypothetical entries and realized outcomes.
14. Provide a polished private dashboard after the backend has been validated.

The initial emphasis is on pre-match CS2 player props.

The system does not need high-frequency trading infrastructure.

It must remain responsive and refresh whenever relevant pre-match information changes.

---

# PART 3 — NON-NEGOTIABLE DATA POLICY

Use real, verifiable CS2 match data only.

Never fabricate:

- Historical matches.
- Player statistics.
- Demo events.
- Rosters.
- PrizePicks projections.
- Model accuracy.
- Prediction outcomes.
- Backtest results.
- Profits.
- Live system status.

Synthetic fixtures may be used in isolated unit tests, clearly labeled as test fixtures, but never as real training records or reported performance.

Every real record must have provenance information, including available source, match identifier, timestamp, and processing version.

Reject or quarantine invalid, duplicated, incomplete, inconsistent, or stale records.

If a required data source is unavailable, display the limitation and continue only with genuinely supported functionality.

Do not silently substitute invented data.

---

# PART 4 — CS2 DATA ACQUISITION

Research and evaluate legitimate sources of professional Counter-Strike 2 data.

Candidate sources include:

- Official tournament and organizer data.
- Authorized esports data providers such as GRID, where licensing is available.
- Publicly and lawfully accessible historical CS2 demos.
- Verified professional match records.
- Permitted match statistics and schedules.
- Authorized roster and map information.

Evaluate each source for:

- Coverage.
- Accuracy.
- Historical depth.
- Data freshness.
- Licensing and permitted uses.
- API availability.
- Cost.
- Rate limits.
- Completeness.
- Reliability.

Do not bypass access controls, anti-bot systems, or licensing restrictions.

Do not assume that public visibility grants unrestricted scraping rights.

Implement independent data-source adapters so providers can be changed without rewriting the prediction engine.

Prioritize reliable historical coverage over unnecessary real-time speed.

---

# PART 5 — GITHUB RESEARCH AND REUSABLE TECHNOLOGY

Inspect current documentation, code, licensing, maintenance activity, and compatibility before choosing dependencies.

Relevant GitHub references:

**CS2 demo parsing**
- https://github.com/pnxenopoulos/awpy
- https://github.com/LaihoE/demoparser

**Statistical processing**
- https://github.com/pola-rs/polars

**Machine learning**
- https://github.com/microsoft/LightGBM
- https://github.com/dmlc/xgboost
- https://github.com/scikit-learn/scikit-learn
- https://github.com/pytorch/pytorch

**Backend**
- https://github.com/fastapi/fastapi

**Frontend**
- https://github.com/vercel/next.js

Additional CS2 prediction projects may be studied for feature engineering, Elo-style ratings, map veto modeling, evaluation techniques, and architecture.

Treat external repositories as research references, not automatically trustworthy production dependencies.

Do not copy code without checking licenses.

Document what is adopted, rejected, or modified and why.

Use maintained libraries instead of unnecessarily rebuilding complex infrastructure.

---

# PART 6 — MANDATORY TOP-10 ENGINEERING RULES

The finished system must satisfy these ten quality requirements:

1. Authentic, traceable, validated CS2 data.
2. Strict prevention of future-data leakage.
3. Chronological out-of-sample and walk-forward testing.
4. Model comparisons against simple statistical baselines.
5. Calibrated and measurable probabilities.
6. Correct adjustments for rosters, maps, opponents, and match context.
7. Automated tests of statistical definitions and data integrity.
8. Reproducible experiments with versioned data and models.
9. Continuous monitoring of uncertainty, calibration, and model drift.
10. Realistic paper-entry evaluation using actual eligible payout and settlement rules.

Every requirement must have documented tests or acceptance criteria.

Do not mark a requirement complete merely because source code exists.

---

# PART 7 — CS2-SPECIFIC STATISTICS

The prediction engine must use CS2-specific statistical definitions.

Do not blindly mix historical CS:GO MR15 raw totals with CS2 MR12 statistics.

Older CS:GO records may be considered only in a separately validated historical research process with appropriate normalization and evidence of benefit.

### Primary features

Prioritize:

- Kills per round.
- Expected number of rounds.
- Map-specific kills per round.
- T-side and CT-side performance.
- Opponent-adjusted player performance.
- Player role.
- Roster stability.
- Expected map selection.
- Team strength.
- Recent performance adjusted for opponent quality.

### Secondary features

Evaluate:

- Average damage per round.
- KAST.
- Opening kill rate.
- Opening death rate.
- Opening duel participation.
- Multi-kill frequency.
- Headshot kills and headshot rate.
- Trade-kill participation.
- Assist rate.
- Weapon and economy context.
- Clutch and situational performance where predictive.
- Player consistency and statistical variance.

### Match-context features

Evaluate:

- Map veto probabilities.
- Team map strengths.
- Best-of-one versus best-of-three formats.
- LAN versus online matches.
- Tournament tier.
- Opponent quality.
- Expected round distribution.
- Overtime probability.
- Team economy.
- Roster substitutions.
- Rest and scheduling context where verifiable.

### Composite ratings

HLTV Rating 2.0 and Rating 3.0 may be researched as contextual indicators when their definitions and permitted availability are verified.

Never replace raw target statistics with a composite player rating.

Use ablation testing to determine which features improve unseen-match predictions.

More features do not automatically mean better predictions.

---

# PART 8 — DATA PROCESSING AND STORAGE

Recommended initial stack:

- Python 3.12+ where compatible.
- Polars for efficient feature engineering.
- PostgreSQL for relational and operational records.
- Parquet for historical analytical datasets.
- Awpy and demoparser2 for CS2 Source 2 demo processing.
- NumPy and other appropriate scientific libraries.

Build a pipeline:

1. Acquire source data.
2. Validate source identity and integrity.
3. Parse demo and match records.
4. Normalize identifiers.
5. Reconcile official and parsed statistics.
6. Deduplicate.
7. Store raw immutable source records where permitted.
8. Produce validated normalized records.
9. Generate point-in-time features.
10. Save feature snapshots for reproducible training.
11. Record data lineage and processing versions.

Important entities include:

- Matches.
- Teams.
- Players.
- Rosters.
- Maps.
- Rounds.
- Kills.
- Headshots.
- Assists.
- Match schedules.
- Veto information.
- Player feature snapshots.
- Prop definitions.
- Authorized projection snapshots.
- Predictions.
- Models.
- Experiments.
- Paper entries.
- Outcomes.

Use migrations, schema constraints, indexes, and integrity tests.

Do not repeatedly parse unchanged demos.

Use incremental processing and caching.

---

# PART 9 — PLAYER-PROP PREDICTION MODELS

The AI must estimate distributions of player outcomes, not merely point estimates.

Initial supported targets include:

- Maps 1–2 kills.
- Map 1 kills.
- Map 2 kills.
- Maps 1–2 headshots.
- Maps 1–2 assists.
- Other CS2 statistics and map scopes that are genuinely supported by PrizePicks and available data.

Do not assume every listed category is currently offered.

For each prediction, account for the exact stat definition and map scope.

### Modeling approach

Develop:

1. Simple historical statistical baselines.
2. Opponent-adjusted player-performance baselines.
3. Count-based probability models where appropriate.
4. LightGBM candidate models.
5. XGBoost candidate models.
6. PyTorch candidates only when justified by data volume and measured improvement.
7. Optional ensembles if they outperform individual models out of sample.

Model expected kills or other events per round, expected rounds, map conditions, and outcome variability.

Evaluate Poisson, negative-binomial, hierarchical, and other count-distribution approaches as appropriate.

Account for overdispersion, player-specific variability, and contextual uncertainty.

Never assume player outcomes follow a simple independent Poisson distribution without validation.

---

# PART 10 — MAP AND ROUND PREDICTION ENGINE

Develop models for:

- Map selection and veto probabilities.
- Team map strength.
- Map win probability.
- Expected regulation rounds.
- Overtime probability.
- Expected total rounds.
- Expected T-side and CT-side opportunities.
- Uncertainty in match length.

For Maps 1–2 props, model the combined outcome across those maps.

Respect the actual match format and prop settlement definitions.

Avoid relying only on average match length.

When map selections are unknown, propagate veto uncertainty into player predictions.

When official map information becomes available, update the forecasts.

---

# PART 11 — TRAINING AND MODEL COMPETITION

Create a reproducible model-training framework.

Train and evaluate candidate models on identical appropriate datasets and chronological splits.

Required comparisons:

- Statistical baseline.
- LightGBM.
- XGBoost.
- Additional candidate models when justified.

Use chronological training, validation, calibration, and final test periods.

Prevent leakage through:

- Future match results.
- Future roster information.
- Post-match statistics.
- Later map selections unavailable at prediction time.
- Reprocessed features containing future knowledge.
- Duplicate or overlapping observations across splits.

Evaluate:

- Log loss.
- Brier score.
- Probability calibration.
- Calibration by prop category.
- Calibration by probability range.
- Error in expected stat counts.
- Distributional forecast quality.
- Robustness across teams, players, maps, and tournament tiers.
- Prediction stability.
- Sample sizes and confidence intervals.

Use isotonic or Platt calibration when appropriate and validate the calibration out of sample.

Do not automatically select the most complex model.

Select models based on demonstrated generalization and reliability.

Keep all training metrics tied to reproducible experiments.

---

# PART 12 — MODEL QUALIFICATION

Do not promote a model to production merely because training completed.

Require:

- Successful integrity tests.
- No identified future-data leakage.
- Acceptable out-of-sample results.
- Calibration evaluation.
- Comparison with baselines.
- Adequate sample coverage.
- Documented uncertainty.
- Reproducible artifacts.
- Model versioning.
- Rollback support.

Allow the system to abstain from making predictions when information is insufficient.

Do not invent fixed qualification thresholds without an evidence-based rationale.

Document thresholds and obtain owner approval for material qualification policies.

---

# PART 13 — PRIZEPICKS PROJECTION ACCESS

PrizePicks projections must be handled separately from the independent CS2 prediction models.

Use authorized APIs, licensed feeds, or other explicitly permitted access where available.

If authorized automated access is unavailable, support manual projection entry or permitted file imports.

Do not implement unauthorized scraping, access-control bypasses, or automated real-money entry submission.

Never train the underlying player-performance model using PrizePicks projections as the target or as a feature that contaminates independent forecasts.

Use PrizePicks projections downstream to compare independently generated player distributions with available lines.

Verify:

- Actual available prop categories.
- Player and match identifiers.
- Exact map scope.
- Projection values.
- MORE/LESS eligibility.
- Contest formats.
- Entry restrictions.
- Payout schedules.
- Push and void rules.
- Special selection types where applicable.
- Jurisdiction and account eligibility where relevant.

Only display entry combinations that are valid under verified rules.

---

# PART 14 — CUSTOMIZABLE PROP BUILDER

The owner must be able to change prop preferences at any time.

Default enabled categories:

- Maps 1–2 Kills.
- Map 1 Kills.
- Map 2 Kills.
- Maps 1–2 Headshots.
- Maps 1–2 Assists.
- Other eligible CS2 props.

Default category preference:

**ALL ELIGIBLE CATEGORIES — MIX AND MATCH ENABLED**

Provide independent multi-select controls for:

### Statistics
- Kills.
- Headshots.
- Assists.
- Other eligible CS2 statistics.

### Map scopes
- Map 1.
- Map 2.
- Maps 1–2.
- Other verified eligible scopes.

### Selection modes
- All eligible categories.
- Kills only.
- Headshots only.
- Assists only.
- Selected categories only.
- Mix different statistics and maps.
- Customize individual legs.

The owner must be able to mix eligible prop types in a single entry.

Example hypothetical entry:

- Leg 1: Player A, MORE Maps 1–2 kills.
- Leg 2: Player B, LESS Map 1 headshots.
- Leg 3: Player C, MORE Map 2 assists.

This is illustrative only. Actual selections must be verified as offered and combinable.

Support saved custom filter profiles.

Changing filters must update entry rankings without retraining models.

---

# PART 15 — ADJUSTABLE LEG COUNT

The owner must be able to select:

2, 3, 4, 5, 6, 7, or 8 legs.

**DEFAULT: 3 LEGS**

Only permit entry sizes supported by the applicable PrizePicks contest and current eligibility rules.

Never imply that every size is available for every contest.

Changing the leg count must immediately trigger appropriate re-ranking of eligible combinations.

---

# PART 16 — OPTIMIZATION STRATEGIES

Support three main modes:

### Highest probability of winning
Prioritize calibrated joint probability of the complete entry winning.

### Highest expected value
Prioritize payout-adjusted expected value after applicable rules and costs.

### Balanced
Optimize a configurable balance between complete-entry win probability and expected value.

**DEFAULT: BALANCED**

Do not assume the highest-probability entry has the highest expected value.

Calculate probabilities and payouts using the actual contest rules.

Use uncertainty-aware rankings and explain the differences between optimization modes.

---

# PART 17 — RISK PREFERENCE SYSTEM

Create a risk slider:

**0–100**

**DEFAULT: 35/100 — BALANCED PREFERENCE**

Support presets:

- Conservative.
- Balanced.
- Aggressive.

Also support saved custom profiles.

Risk controls should include:

- Minimum calibrated joint probability.
- Minimum expected value.
- Maximum model uncertainty.
- Maximum shared-match exposure.
- Maximum correlation exposure.
- Preferred prop categories.
- Eligible leg counts.
- Optional paper-entry stake and exposure limits.

Changing risk settings must affect entry selection, eligibility filters, and ranking.

It must NEVER change the model's underlying independently estimated probabilities.

A lower risk setting does not guarantee that an entry is safe.

All controls must remain editable at any time.

---

# PART 18 — CORRELATION-AWARE ENTRY ENGINE

Do not calculate multi-leg probabilities by blindly multiplying individual probabilities.

Model dependence caused by:

- Shared matches.
- Shared maps.
- Round counts.
- Team performance.
- Opponent performance.
- Player roles.
- Related kills and headshots.
- Related kills and assists.
- Other relevant common factors.

Develop a coherent joint simulation or validated dependence model.

Prefer simulations that preserve shared match conditions across legs.

Calculate:

- Marginal probability per leg.
- Joint probability of the full entry.
- Probability of each relevant settlement outcome.
- Model uncertainty.
- Correlation and concentration indicators.
- Payout-adjusted expected value.
- Expected return under actual rules.

Use appropriate treatment of pushes, voids, and partial outcomes.

Validate simulated joint outcomes against historical data where possible.

---

# PART 19 — EFFICIENT ENTRY SEARCH

The number of possible multi-leg combinations may become extremely large.

Build an efficient optimization engine.

Use:

- Eligibility filtering.
- Minimum quality thresholds.
- Candidate pruning.
- Cached individual predictions.
- Reusable match simulations.
- Vectorized numerical processing.
- Efficient ranking algorithms.
- Optional parallel computation where justified.

Avoid enumerating every possible combination when doing so is unnecessarily expensive.

Use bounded or approximate search methods when appropriate, and clearly label their limitations.

Never claim exhaustive optimization unless every eligible combination was actually evaluated.

---

# PART 20 — EXPECTED VALUE AND PAYOUT RULES

Expected value calculations must use actual verified payout rules.

Account for:

- Entry type.
- Number of legs.
- Payout multiplier.
- Push and void behavior.
- Applicable special rules.
- Relevant entry restrictions.
- Other material costs or settlement conditions.

Do not hardcode a single payout table as universally valid.

Version contest rules and payout configurations.

If the payout schedule cannot be verified, do not present an entry as having a verified expected value.

Display assumptions and uncertainty.

---

# PART 21 — PAPER TESTING

Default operating mode is paper analysis and hypothetical entry tracking.

No automatic real-money entry submission.

Paper testing must use:

- Actual historical or captured projection lines.
- Prediction timestamps.
- Model versions.
- Verified final outcomes.
- Applicable contest payout rules.
- Correct push and void treatment.

Track:

- Individual prop prediction accuracy.
- Calibration.
- Full-entry hit rate.
- Paper return on investment.
- Expected versus realized outcomes.
- Performance by prop type.
- Performance by leg count.
- Performance by optimization mode.
- Performance by risk setting.
- Drawdown.
- Sample sizes.
- Uncertainty.

Never present hypothetical or simulated performance as actual money earned.

Do not guarantee future profitability based on backtests.

---

# PART 22 — AUTOMATED REFRESH AND DATA FRESHNESS

Implement scheduled and event-triggered refresh where authorized data access supports it.

Refresh when:

- New verified matches are available.
- Player statistics change.
- Rosters change.
- Map veto information changes.
- Match schedules change.
- Authorized PrizePicks projections change.
- A relevant model is updated.

Use incremental updates instead of recomputing everything.

Maintain timestamps for:

- Source data.
- Feature snapshots.
- Model inference.
- Projection observations.
- Entry rankings.

Reject or clearly flag stale predictions.

Never silently reuse outdated lines as current.

---

# PART 23 — PERFORMANCE ARCHITECTURE

This is a PRE-MATCH prediction system.

Prioritize:

1. Correctness.
2. Predictive accuracy.
3. Reliability.
4. Data freshness.
5. Efficiency.
6. Advanced speed optimization.

Do not build unnecessary high-frequency trading infrastructure.

Recommended architecture:

- Python backend.
- FastAPI for APIs.
- Polars for analytical processing.
- PostgreSQL and Parquet for storage.
- LightGBM/XGBoost for initial ML inference.
- Background jobs for parsing and training.
- Cached feature snapshots.
- Locally loaded validated models.
- Efficient joint simulations.
- Next.js frontend after backend completion.

Do not begin with unnecessary microservices, Kubernetes, or custom Rust inference.

Use Rust-backed libraries where they provide demonstrated benefits.

### Aspirational performance targets

These are engineering targets, NOT measured capabilities:

- Cached filter changes: under 200 milliseconds.
- Typical entry re-ranking: under 1 second.
- Fresh inference with prepared features: under 2 seconds.
- Match refresh after verified input arrival: under 10 seconds where source access and workload permit.

Benchmark representative workloads.

Optimize bottlenecks based on measurements.

Do not sacrifice correctness for artificial latency targets.

---

# PART 24 — CLOUD TRAINING AND LOCAL INFERENCE

Prefer local development and inference.

Cloud computing may be used for substantial model training or retraining when justified.

If cloud training is selected:

- Transfer data only when permitted by source licenses and approved by the owner.
- Encrypt data in transit and at rest.
- Use private storage and least-privilege credentials.
- Version model artifacts.
- Validate models before deployment.
- Download approved artifacts for local inference.
- Keep a previous validated model available for rollback.

Do not introduce a remote inference dependency for every prediction unless there is a demonstrated need.

---

# PART 25 — PRIVATE BACKEND AND SECURITY

The application is private to the owner by default.

Requirements:

- Local-only access or private network access by default.
- Authentication for sensitive endpoints.
- No public dashboard exposure without explicit approval.
- No public datasets or model artifacts by default.
- No secrets in frontend code.
- No credentials committed to Git.
- Environment-based secret management.
- Least-privilege database accounts.
- Encryption where appropriate.
- Safe logging and sensitive-data redaction.
- Dependency and vulnerability checks.
- Backups and recovery planning.
- Clear data retention and deletion controls.

Never install unnecessary analytics or telemetry that shares private information.

Keep the Bitcoin and CS2 projects completely isolated.

---

# PART 26 — BACKEND API

Build documented FastAPI endpoints for:

- System health.
- Data-source status.
- Match schedules.
- Player statistics.
- Feature availability.
- Model versions.
- Prediction requests.
- Calibrated probabilities.
- Prop eligibility.
- Entry generation.
- Entry rankings.
- Optimization settings.
- Risk settings.
- Paper entries.
- Outcome reconciliation.
- Model performance.
- Data freshness.
- Administrative operations.

Use typed request and response schemas.

Validate inputs.

Use structured error responses.

Add authentication, rate limits where appropriate, and automated tests.

A minimal command-line interface or API test interface is permitted before the full GUI.

---

# PART 27 — GUI REQUIREMENTS

**DO NOT BUILD THE FULL GUI UNTIL THE CORE BACKEND AND PREDICTION SYSTEM ARE FUNCTIONAL AND TESTED.**

After backend qualification, build a professional responsive dark-themed web dashboard using Next.js and React.

Suggested sections:

### Command Center
System status, upcoming matches, top-ranked entries, and data freshness.

### Match Explorer
Teams, rosters, schedules, map probabilities, and match context.

### Player Analytics
CS2 player statistics, trends, map splits, and opponent adjustments.

### Predictions
Expected statistics, distributions, MORE/LESS probabilities, and uncertainty.

### Entry Builder
Adjustable 2–8 legs, mixed props, map scopes, per-leg customization, and ranked combinations.

### Risk & Strategy
0–100 slider, Conservative/Balanced/Aggressive presets, EV and probability thresholds.

### Model Lab
Model comparisons, calibration, training experiments, versions, and validation results.

### Paper Tracking
Hypothetical entries, outcomes, ROI, drawdown, and historical performance.

### Data & System Health
Source status, timestamps, processing jobs, errors, and model freshness.

### Security & Settings
Authentication, privacy, configuration, and data controls.

The interface must clearly distinguish verified data from unavailable or stale data.

No fabricated dashboards, fake live numbers, or synthetic performance.

All user settings must be editable at any time.

---

# PART 28 — SAVED OWNER DEFAULTS

Initialize the application with:

**Entry size:** 3 legs.

**Allowed selection range:** 2–8 legs, subject to actual contest rules.

**Optimization:** Balanced between complete-entry win probability and payout-adjusted expected value.

**Risk preference:** 35/100.

**Prop preference:** All eligible CS2 categories.

**Enabled categories:**
- Maps 1–2 Kills.
- Map 1 Kills.
- Map 2 Kills.
- Maps 1–2 Headshots.
- Maps 1–2 Assists.
- Other eligible CS2 props.

**Combination preference:** Mix and match eligible statistics and map scopes.

**Per-leg customization:** Enabled.

**Saved custom profiles:** Supported.

**Paper mode:** Default.

**Real-money submission automation:** Disabled/not implemented.

**GUI controls:** Editable at any time.

Preserve these defaults unless the owner explicitly changes them.

---

# PART 29 — DEVELOPMENT ORDER: MANDATORY

Codex must follow the development sequence below.

Do not skip phases merely to create visible progress.

## PHASE 0 — ENVIRONMENT AUDIT

Inspect the PC and installed tools.

Propose an isolated project folder and environment.

Report findings.

**Request approval before making changes.**

## PHASE 1 — PROJECT FOUNDATION

After approval:

- Create the separate project directory.
- Initialize Git.
- Create the Python virtual environment.
- Set up dependencies.
- Establish project configuration.
- Add README and documentation.
- Set up testing and linting.
- Establish secret handling.
- Create the initial backend architecture.

## PHASE 2 — DATA ACQUISITION

- Research and select permitted data sources.
- Build source adapters.
- Ingest authentic historical CS2 records.
- Validate provenance and integrity.
- Implement demo parsing.
- Test statistical reconciliation.

Do not proceed to serious model training without sufficient verified data.

## PHASE 3 — DATABASE AND FEATURES

- Create database schemas and migrations.
- Store normalized records.
- Implement Polars feature pipelines.
- Add point-in-time feature snapshots.
- Test leakage prevention.
- Add incremental processing and caching.

## PHASE 4 — AI MODEL DEVELOPMENT

- Build statistical baselines.
- Build player-prop outcome models.
- Build map and round-count models.
- Train LightGBM and XGBoost candidates.
- Compare alternatives.
- Generate reproducible model artifacts.

## PHASE 5 — MODEL VALIDATION

- Run chronological walk-forward tests.
- Evaluate probability calibration.
- Compare against baselines.
- Test uncertainty and robustness.
- Check for leakage.
- Qualify or reject models.

Do not represent unqualified models as production-ready.

## PHASE 6 — ENTRY OPTIMIZATION

- Integrate authorized PrizePicks projections.
- Implement contest eligibility rules.
- Implement payout and settlement calculations.
- Develop correlation-aware joint simulation.
- Build the multi-leg optimizer.
- Implement risk and strategy preferences.
- Validate mixed-stat and mixed-map entries.

## PHASE 7 — BACKEND COMPLETION

- Implement FastAPI endpoints.
- Implement refresh jobs.
- Add caching.
- Add authentication and privacy controls.
- Implement paper-entry tracking.
- Add monitoring and diagnostics.
- Run integration and end-to-end backend tests.

## PHASE 8 — FULL GUI

Only after the backend passes its acceptance criteria:

- Build the dark responsive dashboard.
- Connect it to real backend APIs.
- Implement all adjustable controls.
- Implement per-leg customization.
- Implement model and data health views.
- Add mobile responsiveness.
- Test all GUI workflows.

## PHASE 9 — OPTIMIZATION AND HARDENING

- Benchmark representative workloads.
- Profile bottlenecks.
- Improve caching and parallelism.
- Test reliability and recovery.
- Review security.
- Document setup and operation.
- Prepare deployment options.

---

# PART 30 — TESTING AND ACCEPTANCE CRITERIA

Every phase must include:

1. Implemented functionality.
2. Automated tests.
3. Real-data verification where applicable.
4. Documentation.
5. Known limitations.
6. Reproducible commands.
7. Clear acceptance criteria.
8. A completion report.

Required testing categories include:

- Unit tests.
- Data integrity tests.
- Statistical reconciliation tests.
- Leakage tests.
- Model validation tests.
- Probability calibration tests.
- Correlation tests.
- Payout and settlement tests.
- API integration tests.
- Security tests.
- Performance benchmarks.
- Frontend tests after GUI development.

Never mark a phase complete if required tests are failing.

If a dependency or data source blocks progress, explain the blocker instead of fabricating a workaround.

---

# PART 31 — PROPOSED PROJECT STRUCTURE

Create a structure similar to:

```text
CS2-PrizePicks-Bot/
├── backend/
│   ├── api/
│   ├── ingestion/
│   ├── parsers/
│   ├── validation/
│   ├── storage/
│   ├── features/
│   ├── models/
│   ├── training/
│   ├── calibration/
│   ├── predictions/
│   ├── simulations/
│   ├── optimizer/
│   ├── prizepicks/
│   ├── paper/
│   ├── monitoring/
│   ├── security/
│   └── tests/
├── frontend/
├── configs/
├── database/
├── datasets/
├── experiments/
├── artifacts/
├── scripts/
├── docs/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

Adjust this structure when justified by maintainability.

Keep secrets, large datasets, and private model artifacts out of Git.

Create the frontend implementation only in the appropriate later phase.

---

# PART 32 — HOW CODEX MUST WORK

Operate as a disciplined engineering agent.

For every phase:

1. Inspect existing code and requirements.
2. State the implementation plan.
3. Identify dependencies and risks.
4. Implement the smallest coherent functional components.
5. Run tests.
6. Fix failures.
7. Document results.
8. Report what works and what remains incomplete.
9. Proceed only when prerequisites are satisfied.

Prefer working, tested components over large amounts of unverified code.

Avoid unnecessary dependencies.

Do not repeatedly rewrite functioning components without a measurable reason.

Use Git commits and clear milestones.

Keep a project progress document so work can resume across Codex sessions.

Maintain a requirements checklist that maps each feature to implementation and tests.

Ask the owner before decisions involving paid services, significant cloud costs, licensing, credentials, public exposure, destructive actions, or major architectural changes.

Never claim to have completed work that has not been executed and verified.

---

# PART 33 — FINAL SUCCESS CRITERIA

The project succeeds when it can:

- Reliably collect authentic CS2 match data.
- Validate player and map statistics.
- Train independent predictive models.
- Demonstrate out-of-sample forecasting performance.
- Produce calibrated prop probabilities.
- Handle map and round uncertainty.
- Evaluate actual eligible PrizePicks projections.
- Construct eligible mixed-stat multi-leg entries.
- Model correlations and calculate joint probabilities.
- Calculate payout-adjusted expected value.
- Apply the owner's adjustable risk preferences.
- Rank entries efficiently.
- Track paper outcomes honestly.
- Refresh predictions when inputs change.
- Provide a responsive private dashboard.
- Operate without interfering with the Bitcoin bot.
- Report its limitations and abstain when evidence is insufficient.

No guarantee of profit or winning is implied.

---

# FINAL EXECUTION INSTRUCTIONS

You are now starting this project on the owner's PC.

**YOUR FIRST TASK IS PHASE 0 ONLY.**

Perform a read-only audit of the existing development environment.

Determine what tools can be reused from the PC's existing installations.

Identify the missing dependencies for this separate CS2 project.

Propose a safe new project directory and isolated development environment.

Explain your recommended setup and any data-source or licensing blockers.

Present a concise report and the exact proposed next actions.

**STOP AND WAIT FOR THE OWNER'S APPROVAL BEFORE CREATING FOLDERS, INSTALLING PACKAGES, MODIFYING FILES, OR STARTING PHASE 1.**

After approval, follow the mandatory backend-first development order, with the full GUI built last.

The goal is a real, professionally engineered CS2 prediction intelligence system—not a demonstration with fabricated data.