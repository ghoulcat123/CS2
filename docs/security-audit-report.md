# Security and correctness audit — 2026-11-14

## Scope and conclusion

Baseline Git revision: `4587875` (free-source evaluation milestone), clean before
this work. Audited that revision plus implementation milestone `55b8833`
(disabled collection and security hardening). No history was rewritten.
Baseline: 70 passing tests. Final: 119 passing tests, Ruff clean, 63 installed
packages compatible, no known package vulnerabilities reported by pip-audit.

Reviewed owned Python/PowerShell source, FastAPI routes, settings, both migrations,
provider transports, quota/coordinator/storage, parser/quarantine, shared sport
contracts, tests, operations scripts, dependency lock, ignore rules, secret ACLs,
Git blobs and architecture/metric/source plans. The separate Bitcoin project was
not accessed. No intrusive tests were run against any sports provider.

Confirmed flaws were corrected and tested. No unresolved confirmed critical issue
was found in the reviewed current paths. This is a local code/configuration audit,
not a penetration-test certification or an audit of all third-party native code.
Production collection remains disabled: provider permissions and actual integration
validation are still missing. There are no trained models or safe-to-train datasets.

Engineering references: [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
for resource limits, authentication and unsafe API consumption, and
[OWASP ML Security Top Ten](https://owasp.org/www-project-machine-learning-security-top-10/)
for poisoning, provenance and future artifact risks (the ML project is still a draft).
These are review frameworks,
not claims of formal compliance.

## Confirmed findings and corrections

Severity reflects realistic local exposure and impact; provider components were
disabled at baseline. “High impact when activated” does not mean an active compromise.

| ID / severity | Affected path and evidence | Correction / regression evidence |
|---|---|---|
| S1 — High impact when activated | `providers/grid.py::query` previously buffered unbounded remote JSON. A compromised provider could exhaust process memory. Sample parsing lacked common complexity limits. | Streamed 2 MB cap; compressed bodies rejected; bounded JSON depth/nodes/string sizes; duplicate keys/nonfinite values rejected. Oversized GRID, malformed JSON, compression and slow-small-chunk deadline tests. A late review caught chunk buffering that could hide a slow trickle; deadline now sees each decoded transport chunk. |
| S2 — Medium | `sports/cs2/intake.py::ingest` accepted a cached report with an empty checksum map; no artifacts were checked. Local cache tampering could falsely pass integrity checks, though training remained blocked. | Require the exact mandatory artifact inventory, reject extra/traversal names, verify every checksum and safe path. Tests reproduce empty and escaping inventories plus corrupted Parquet bytes. |
| S3 — Medium | Native demo parsing ran in the importing CLI process without CPU/memory/wall bounds. A malformed authorized local file could hang/exhaust the host process. | CLI now starts a Windows Job Object worker: 2 GiB process memory, 120 CPU seconds, one active process, kill-on-close, 180-second parent timeout. No shell; secret environment prefixes removed; output suppressed. Installed native parser rejected a malformed synthetic demo through the bounded worker. This is resource containment, not a security sandbox. |
| S4 — Medium correctness | Storage helpers were GRID-specific; latest revisions/freshness could conflate providers when reused for Cito/TT. | Provider/sport identities included in capture and as-of partitions; provider-scoped health; source transaction locks and unique observation-time index. Cross-provider isolation and cutoff/idempotence tests. |
| S5 — Medium defense in depth | Local API had authentication but no explicit Host/origin/body/header/query resource boundary. No demonstrated auth bypass. | Trusted loopback hosts, rejected cross-origin traffic, no bodies/query inputs for current routes, bounded auth headers, restrictive response headers, Uvicorn limits, bounded DB pool/timeouts. Tests assert rejection and no reflected secret. |
| S6 — Medium confidentiality | Invalid settings/CLI parsing could render input values in exception output. No credential exposure found by the scan. | Pydantic settings hide validation input; operational collection/sample/demo failures use fixed redacted messages. Test verifies malformed settings do not echo synthetic secrets. |
| S7 — Medium, new code caught before activation | Publishing an ETag cache before committing observations could cause a crash followed by 304 to skip evidence storage. | Cache, observations and job checkpoint commit together. Rejected-page test verifies neither cache nor cursor advances; 304 refunds require verified cached payload hash. |
| S8 — Medium, new code caught before activation | Unconfigured-provider jobs could occupy the due-job limit; malformed long Retry-After could overflow time arithmetic. | Filter configured provider/sport pairs before selection, validate retry horizon, persist deferrals. Tests cover starvation and enormous Retry-After. |
| S9 — Low/medium resource correctness | As-of helper returned an unbounded list, and field inventory mixed provider observations. | Bounded as-of result that fails explicitly on overflow; provider-scoped inventory capped at 1,000 with truncation flag; API diagnostics capped and statement timeouts. Snapshot truncation rejection tested. |

The original 70 assertions/tests remain present. Existing TestClient fixtures now
use the permitted `127.0.0.1` host; authentication was not bypassed to accommodate
the host checks. GRID selectors, manual date-window ingestion and permission gates
remain. Only its separate frequent watch loop was retired in favor of the shared
six-hour coordinator.

## Threat model

Trust boundaries: owner/private configuration → local authenticated API/runtime DB
role; public provider response → bounded validator → immutable quarantine; authorized
local demo → bounded native worker → hash-checked artifacts. Neither a provider
response nor a dataset can authorize system commands, installs or credential changes.

| Threat / entry point | Impact and current controls | Gaps / verification |
|---|---|---|
| 1. Stolen API keys / configuration | Backend-only SecretStr values, owner ACL, no CLI key arguments, no key in reports | Same-user malware/admin can read secrets; scan found no known exposed value; no key rotated |
| 2. DB credential exposure / URL or errors | Private `.env` and admin file, in-memory migration URL, fixed API outage error | Owner/admin compromise remains; real outage response and scan checked |
| 3. Unauthorized local API access | Bearer constant-time comparison on every data/config/schema route | Liveness intentionally public; missing/invalid token tests and real HTTP smoke |
| 4. Public exposure / launch or rebinding | API/DB loopback; allowed hosts; proxy headers disabled | Owner can manually launch differently; host/origin tests, loopback process verification |
| 5. Compromised provider | Identity/scope/schema checks and quarantine limit fabricated records reaching models | Provider truth not independently established; no automatic promotion |
| 6. Hostile JSON/GraphQL | Size/complexity limits; reject partial GraphQL and malformed envelopes | Tests cover duplicate keys, depth, nonfinite numbers, partial responses |
| 7. Malformed demos / native parser | Permission, size/header/hash checks and resource-limited worker | Native exploit could retain owner's file/network privileges; resource wrapper is not an OS isolation boundary |
| 8. CSV/Parquet corruption | Bounded sample reads; schema/counter checks; parser artifact inventory/hashes | No general external Parquet importer; matching hashes alone cannot prove valid or truthful data |
| 9. Dependencies / native supply chain | Existing locked hashes, installed inventory, pip-audit, no unneeded upgrades | Advisories cannot detect unknown compromise; PostgreSQL/native binaries not source-audited |
| 10. SQL injection / identifiers and payloads | SQLAlchemy parameters; psycopg Identifier for generated audit DB/table names; no request SQL endpoint | Static code review and DB constraints/role tests; no provider data interpolated into SQL |
| 11. SSRF / URLs from records | Exact Cito/GRID/sample hosts and route constructors; no URL-following from payloads | Endpoint escape/composite-filter tests; outbound firewall not added |
| 12. Redirect attacks | Redirects disabled, HTTPS certificate verification unchanged, trust_env false | Injected test clients are trusted test seams; real client defaults reviewed |
| 13. Unbounded response | Stream/deadline/2 MB and compression rejection | Transport tests; deadline can overshoot by one socket read timeout, not a precise real-time guarantee |
| 14. Denial of service / local clients | Uvicorn concurrency/header/keepalive limits, DB connection/statement bounds | No distributed rate limiter; authenticated local resource abuse remains possible |
| 15. Runaway background work | Bounded cycles/jobs/pages/retries and exclusive worker lock | No registered background job; PC restart recovery simulated by persisted running/checkpoint state |
| 16. Quota exhaustion | Durable pre-request reservation, per-account categories/reserve, suspension and backoff | Other clients' usage cannot be controlled; headers/health reconcile conservatively |
| 17. Historical poisoning | Raw revision hashes, permission/adapter metadata, quarantined eligibility | No independent per-player statistical validation yet; none is used for training |
| 18. Player alias errors | Source IDs scoped by sport/provider; duplicate player-map scopes rejected | Canonical identity/substitution mapping not implemented; aliases do not prove identity |
| 19. Future leakage | First-observed timestamps; strict pre-cutoff snapshots; future-provider timestamps rejected | Date-only TT cannot establish intraday order; normalization/temporal dataset manifests still pending |
| 20. Unsafe model artifacts | No pickle/joblib/PyTorch loading or model download route exists | Future implementation must validate trusted artifact hash/version and use controlled serialization |
| 21. DB corruption / concurrent jobs | Transactions, source locks, unique/FK/check constraints, separate migration role | Eight concurrent reservations and duplicate-worker blocking tested in real PostgreSQL |
| 22. Accidental deletion / migration | Additive migration; runtime lacks DELETE; downgrade refuses; private verified backup | Recovery against live DB requires a separate reviewed decision; no automatic purge |
| 23. Sensitive logs / exceptions | No API access log, fixed codes, no response body logging, redacted CLI | Unknown secrets not exhaustively detectable; same-user files/logs remain private |
| 24. Embedded external instructions | External strings remain data; no eval/shell execution or dynamic packages | Human/tooling must continue treating source pages as untrusted content |
| 25. Future GUI | No GUI/file-serving/upload/admin routes; restrictive origin/CSP today | Future GUI needs an explicit local origin/auth/CSRF/XSS design before relaxing controls |

## API endpoint audit

`GET /health/live` exposes process liveness only. `/health/ready`, `/v1/system`,
`/v1/data-sources`, `/v1/settings/defaults` and `/openapi.json` require authentication.
Swagger/Redoc are disabled. No mutation, file-serving, arbitrary resource-ID or
administrative endpoint exists. Unknown paths cannot select a database object.
Defaults retain three legs, risk 35, both sports, paper mode and no real-money action.
Database failures return fixed 503 messages without SQL/URLs. Actual local HTTP auth,
readiness and database-down behavior were exercised; no public listener was created.

## Secrets, dependencies and repository review

Local scanner inspected 80 baseline Git blobs, known current local secrets and selected
private-key/AWS patterns, plus text files in owned source/docs/work directories.
No matching known secret or selected credential pattern was found in Git history;
no known-secret working-file hit was found. Private secret stores were intentionally
excluded from exposure findings. `.env` and `.secrets` ACL inspection showed only
the owner grant. `.gitignore` excludes secrets, samples, artifacts, tools and DB data.
The scanner is deliberately limited, not proof that every possible unknown secret
is absent. No exposure requiring credential rotation was established.

The 63-package environment and lockfile were preserved. No dependency was installed
or upgraded. `uv pip check` passed and `pip-audit --local --skip-editable` reported no
known vulnerabilities. Package license metadata is recorded in existing and audit
inventories; metadata absence is not license clearance. The editable application is
excluded from advisory scanning and reviewed here. Native parser/toolchain trust,
publisher identity and future vulnerabilities remain residual risks. Bandit, Semgrep,
CodeQL and new scanners were not installed solely for this audit.

## Database, scheduler and sports integrity

Migration `0002_collection` was tested after a verified backup restore, applied twice
in that disposable DB, then twice on the existing CS2 DB. Original table fingerprints
matched before/after; no synthetic project rows remained. Runtime cannot create
schema objects, update/delete source evidence or delete quota/job tables. Collection
events are append-only. Mutable operational cache/checkpoints are intentionally
separate from immutable observations. The audit DB alone was removed; original tables
were neither dropped nor recreated. See [recovery procedure](collection-operations.md).

No provider polling happens from API requests. Authentication/permissions and quotas
are independent per handler/account. Running-job recovery, conservative crash costs,
atomic checkpoint/cache publication and clock rollback were exercised. No scheduled
task or service was created. There is no automatic rotation, backup-retention deletion,
background retraining, forecast generation or real-money submission.

CS2 checks preserve unknown/null versus zero; kills/headshots/assists remain separate
provider metrics. Regulation/overtime, substitutions, assist/flash-assist definitions,
official finality and professional competition mapping require independent review.
No headshot/assist equality across providers is assumed. Optional demo counts remain
provisional rather than official settlement statistics.

TT date-only sample IDs, match formats, retirements/walkovers, individual games,
points and publication order are unresolved. Supplied Elo/model columns remain ignored.
No point-total prop model can be trained from that sample. GRID and Sportradar are
preserved future licensed candidates; no access agreement is claimed.

## Acceptance and residual risk

Local code/test/database gates passed. **Provider activation gate remains closed.**
Resolve source access, intended-use rights, retention and actual schema/accuracy;
approve a small read-only pilot before recurring collection. Confirm real header
costs and revise scope/budget from evidence. No claim of six-hour real operation is made.

Before ML work: normalized qualified data, immutable dataset manifests, canonical IDs,
chronological feature/label separation, calibration split and untouched holdout,
trusted artifacts, versioned forecasts, uncertainty/drift checks and rollback are
required. These are future requirements, not existing model capabilities.

Remaining technical limits include same-user compromise, native parser privileges,
finite pilot coverage and backlog caps, provider latency/corrections beyond the watch
window, unimplemented licensed retention cleanup and no verified full statistical
reconciliation. A powered-off PC cannot collect. The audit does not certify the
application as completely secure.
