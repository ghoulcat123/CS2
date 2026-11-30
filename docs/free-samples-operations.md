# Free-sample evaluator

Backend evaluation utility, not a configured production feed. Existing dependencies
suffice. Remote operations are GET only; existing database and GRID code are untouched.

`providers/free_samples.py` has two readers: `esportsodds_sample` follows only a match
returned by an allowlisted sample event; `tt_elo_sample` reads one pinned-commit CSV.
Neither can access current matches, arbitrary hosts, paid endpoints or scraped pages.

Supply the existing `PermissionRecord` schema: matching provider/evidence SHA256,
valid review/expiry and `automatic_api`, `evaluate`, `retain_raw`, `retain_derived`.
The file documents a reviewed public grant; it cannot create rights. Pilot reviews
identify Codex's public-terms review under the owner's free-evaluation instruction,
not fictional owner approval of production/training. They expire after seven days;
review current terms before future runs. Evidence/permission files remain private.

```powershell
# Existing project root; no installation required.
.venv/Scripts/python.exe scripts/evaluate_free_sample.py esportsodds_sample --permission work/free-first/esportsodds_sample-permission.json --evidence work/free-first/terms.txt
.venv/Scripts/python.exe scripts/evaluate_free_sample.py tt_elo_sample --permission work/free-first/tt_elo_sample-permission.json --evidence work/free-first/ttlicense_pinned.txt
```

Each run creates a new UUID directory in `datasets/quarantine/free-samples/` and
refuses reuse. Raw response files use exclusive creation and SHA256 names. Evidence,
permission and report record URL, hashes, retrieval/first-observed time and permission
ID. No raw records are printed to shared logs. `eo_sample_public` is the explicitly
published evaluation credential, not a private secret.

Limits: 12 HTTP attempts/run, at most three/resource, 2MB decompressed response limit,
30s HTTP timeout, 1.1s between requests. 401/403/redirects stop; short numeric
Retry-After honored; long/date-form waits defer. Transport/429/5xx retries bounded.
Redirects and proxy environment disabled. Fixed samples are not live polling workers.

Reports preserve nulls, partial pagination and inconsistencies. `evaluation_completed`
means execution completed, not data qualified. Every observation/report is training
ineligible. Errors retain prior quarantine evidence; no normalization or promotion.
Raw hashes must be checked before any later transformation. TT format/status/points
are not inferred; precomputed features ignored. CS2 map and series totals stay separate.

Attribution: lathise2025, *Table Tennis Pre-Match Elo Ratings*,
https://github.com/lathise2025/table-tennis-elo-dataset, CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/. Raw sample unchanged; summaries are new
analyses. EsportsOdds raw samples are private, excluded from Git and deliverable datasets.
