# Phase 2 plan and intake usage

## Implemented, with limited acceptance

Local permission-gated intake reads one Source 2 demo, validates SHA256 and supplied
metadata, verifies the permission-evidence file hash, captures raw bytes, parses
Awpy rounds/kills/damage/players/stats, and writes Parquet plus provenance. It computes
provisional enemy-kill/headshot counts under the metric dictionary. Output is always
`datasets/quarantine/<content-and-version-key>/`, never training-eligible.

Metadata/version changes get a new directory. Identical inputs reuse verified cached
outputs; changed cached bytes fail integrity checks. Temporary directories prevent
publishing partial runs; failed runs can be retried. This is single-process/single-map
intake, not a concurrent production scheduler. File size limit is 2 GiB. No network
download, raw-event inference, model training, or promotion occurs in the CLI.

The permission record is a human review record, not an automatic legal determination.
Do not fabricate a grant or fill it from a mere public URL. Evidence must establish
local_parse, retain_raw and retain_derived rights for the provider/sample. Later
training and prop-comparison rights require separate review.

## Run after an approved sample exists

Create a manifest matching `docs/demo-manifest.schema.json`, with authentic source
provider/event/reference, timezone-aware event and retrieval timestamps, the source
checksum, expected map name/index, and permission details/evidence hash. Set
available_at to null when the historical publication time cannot be verified; never
backdate it to event time as a guess. Unknown availability blocks point-in-time use.

```powershell
Set-Location 'C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot'
.\.venv\Scripts\python.exe scripts\import_demo.py <demo.dem> <manifest.json> <permission-evidence-file>
.\scripts\check.ps1
```

No completed or authorized sample manifest is supplied because no source is approved.
Synthetic test fixtures are explicitly labeled and live only in temporary test storage.

## Next acceptance gates

1. Choose owner/organizer demo route or authorized provider route. Obtain exact rights,
   source identifiers, timestamps and independent reference counts; credentials stay local.
2. Import one authentic professional map. Inspect parser schema, round continuity,
   match completion, identity resolution and raw-data integrity. Record actual sizes/time.
3. Reconstruct recorded assists independently; compare every player K/HS/A and rounds
   to an authorized reference, investigating definitions rather than correcting silently.
4. Store reconciliation evidence with independent provenance. Only then design/apply
   the initial normalized Alembic schema and promotion policy. Mismatches stay quarantined.
5. Expand to a 3–5-map sample with different maps/formats and overtime if available.
   Test interrupted runs, repeated imports, corrections, and missing data on real records.
6. Approve broader acquisition only after real-data gates pass. No training yet.

## Resource estimate (planning bounds, not benchmarks)

For a 3–5-map pilot at the 2 GiB per-file cap, raw capture alone is at most 6–10 GiB;
reserve another comparable allowance for derived/temporary data, then measure. Avoid
tick-by-tick snapshots initially. Run one parser worker on this 32 GB machine and
measure peak memory. CPU is sufficient for first tests; no GPU/cloud service required.
The cap is an operational prototype bound, not a statistical qualification threshold.

## Tests and remaining limits

27 tests pass across foundation and intake. Intake tests cover identity/round rules,
permission expiry/use, checksum/evidence tampering, wrong sport, atomic quarantine,
idempotence, output corruption, map mismatch and cutoff checks. Real Awpy rejects a
deliberately corrupt synthetic file. Mocked successful parse tests validate storage
logic only. **Zero authentic demos parsed, zero official counts reconciled.**
Phase 2 real-data acceptance is blocked, not complete. Missing independent reference
statistics also blocks promotion even after a demo becomes available.
