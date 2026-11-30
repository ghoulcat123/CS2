# Architecture amendment: one application, two sports

V2 continuation specification supersedes conflicting V1 requirements. Keep repository,
package name, CS2_ environment prefix, local authentication, API factory, SQLAlchemy,
PostgreSQL cluster, scripts, and lockfile. Renaming those would add disruption without
improving the requested functionality. No second app or frontend has been created.

## Implemented boundaries

`sports/contracts.py` contains typed, versioned identity, historical provenance,
permission, feature snapshot, prop-definition and forecast-metadata contracts, plus
adapter/distribution/reconciliation protocols. Timestamps require time zones. Feature
availability must precede the prediction cutoff. These contracts are not a feature
pipeline, calibration implementation, or proof that all leakage is prevented.

`sports/cs2/intake.py` is the first local intake implementation. It stores raw bytes,
parsed Parquet and a manifest in a content/version-addressed quarantine directory.
CS2 model development stays independent of future `sports/table_tennis/` data,
scoring and ratings. Share only infrastructure and explicit common contracts.

The API now lists both sport statuses and owner sport filters. Table tennis remains
research-only. Default entry size 3, risk 35, balanced strategy, all eligible categories,
and paper-only behavior remain unchanged. Requested Player Picks sizes are now 2–6;
actual eligible sizes remain empty. Future contest-rule versions supply eligibility,
not a global upper bound. No claims about current individual projections are made.

## Database additions proposed, not applied

Update: the generic feed-observation/job/refresh-request staging tables are now applied
by Alembic `0001_feeds`. The normalized sports entities listed below are still proposed.
Automatic provider adapters in `providers/` are primary; `sports/cs2/intake.py` is an
optional demo verifier. See `automatic-feeds-plan.md` for finality and availability rules.

Add reviewed Alembic revisions before normalized data enters PostgreSQL:

1. providers, versioned source_permissions, ingestion_runs and source_objects with
   checksum, source ID, retrieval/availability/event times, status and errors;
2. competitions/tournaments, sport-scoped players/teams, canonical UUIDs and alias
   mappings unique on (sport, provider, entity type, source ID), dated rosters;
3. series/maps/rounds, kill/damage/recorded-assist events, scoped metric definitions,
   player-map stats and independent reconciliation records;
4. point-in-time schedules/veto/features, immutable dataset/model/prediction versions;
5. separate table-tennis matches/games/points with competition rule versions;
6. projection observations and paper entries/outcomes after rules verification.

Uniqueness is provider/source identity plus record revision, not player name. Index
event and availability times independently. Use conflict-aware idempotent upserts
for mutable source registries; append corrections to historical evidence/forecasts.
Never overwrite a historical forecast. Privileged migrations remain separate from
the restricted API role. No database credentials were provisioned or changed this turn.

Parquet-first quarantine is intentional: source rights and real schema validation
are unresolved. Do not manufacture a final relational schema from synthetic examples.
