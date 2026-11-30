# Table tennis research plan

**2026-11-13:** Free permitted sources now precede paid candidates. See
[free-first-source-review.md](free-first-source-review.md) for the comparison and
actual 2,000-row CC BY sample evaluation; [phase-2-plan.md](phase-2-plan.md) controls
the order. Earlier no-records/Sportradar-primary statements below are historical.
Sportradar remains a future licensed option. TT stays in this application with an
independent eventual model; no training began. The quarantined sample lacks game
scores, points and official identity mappings. GUI last.

Table tennis is part of this application, not a separate deployment. Shared typed
identifiers/provenance/contracts and API sport filters exist; no TT records/models
have been imported or trained. Implementation follows CS2 data/model milestones.

## Sources and research references

| Candidate | Finding | Decision |
|---|---|---|
| [Sportradar Table Tennis v2](https://developer.sportradar.com/table-tennis/reference/overview) | Auth required; competition/season IDs, competitor mappings, results and timelines; timeline detail depends on coverage. Season discovery returns up to three seasons | Primary licensed-feed candidate. Confirm exact regional leagues, archived game/point scores, update/publication timestamps, quota, cost, retention and permitted downstream use |
| [topspin-lab](https://github.com/Roni-quant/topspin-lab) | MIT code; author describes sequential Elo, chronological holdouts and frozen tournament evaluation | Learn methods; do not import data or transfer published accuracy. Underlying ITTF data rights remain separate |
| [table-tennis-elo-dataset](https://github.com/lathise2025/table-tennis-elo-dataset) | CC BY 4.0 applies only to 2,000-row sample/docs; full data uses a separate commercial license. README and LICENSE give inconsistent full-data counts | Possible later research sample with attribution and provenance review. Not an official identity-resolved point-score source |
| [gmalbert/table-tennis](https://github.com/gmalbert/table-tennis) | README describes precomputed/frozen predictions and correction of same-day replay leakage. No repository license identified in metadata/root tree | Study ideas only; no copied code, data, collectors or deployment. Do not adopt arbitrary release thresholds |

Repository metadata reviewed: topspin-lab pushed May 20, 2026; elo-dataset October 24,
2026; gmalbert November 12, 2026. These timestamps are not evidence of production
quality. Readme claims and reported accuracy have not been reproduced here.

The Elo sample uses day-level dates and opaque IDs; without exact order, group all
same-day matches behind a common previous-day cutoff. Do not infer within-day rest
or fresh Elo updates from row order. Precomputed third-party ratings are comparison
baselines, not this project's independently trained models.

## Competition and scoring requirements

No current table-tennis projection board was accessed. Relevant offered competitions
are therefore **unverified**. TT Elite Series, Setka Cup, TT Cup and Czech Liga Pro
appear in the dataset author's analysis, not as verified current PrizePicks coverage.
Obtain permitted lines first, then map their competition/player IDs to source coverage.

Store competition/season IDs, canonical competitor IDs and aliases, scheduled/start/
end/result-publication/retrieval times, status (completed/retired/walkover), rules
version, best-of format, ordered game point scores and match game-win totals. For
point models, obtain point sequences and serve order when available. Do not treat
provider "sets" and "games" as interchangeable without a mapping.

[ITTF statutes](https://www.ittf.com/statutes/) and its
[2026 rules](https://db.ittf.com/sites/default/files/public/2026-02/2026_Statutes_v1_consolidated_clean.pdf)
are rule references, not proof a regional league uses those rules. Validate applicable
first-to-11/win-by-two games, extended deuce, BO5/BO7 termination, impossible final
scores, post-clinch games, retirements and exact player/match point-total arithmetic.

## Models and acceptance

Start with competition-specific empirical and sequential match/set Elo baselines;
add Bradley–Terry/logistic, then compare LightGBM/XGBoost on identical chronological
splits. Tune only within earlier periods; maintain untouched calibration/final tests.
Generate predictions before updating ratings. Freeze forecasts and source availability.
Use competition-specific calibration, sample sizes, uncertainty and abstention.

Separate game-win, match-score, total-points and player-points distributions. Model
shared match length when combining props. Missing permitted point/game scores leaves
affected prop models inactive. H2H, rest and same-day frequency require timestamp
evidence and ablations. International ITTF performance cannot establish regional accuracy.

No additional TT dependencies installed. Reuse existing typed Python/Polars/storage;
add scientific/model packages only when a permitted dataset and modeling phase justify
them, with advance owner notice. Credential provisioning and paid access require approval.
