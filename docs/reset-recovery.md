# Recovery after a PC reset

Prepared 2026-11-30. This document preserves the handoff independently of chat history.

## Do not reset until both backups are verified off this PC

1. A private GitHub repository must contain the latest checkpoint commit, source,
   tests, plans, dependency locks and Git history. A local commit or Git bundle on
   the same PC does not protect against a reset. Verify the remote commit after push.
2. Separately keep an encrypted private backup of `.env`, `.secrets/`,
   `database/data/` (with PostgreSQL stopped), and `datasets/`. Keep the encryption
   password outside this PC. Plaintext copies must never be committed or uploaded to GitHub. The owner has authorized uploading a password-encrypted recovery archive to the private GitHub repository.
   Preserve other ignored research files in `work/` if they are needed as evidence.
   Verify the copied backup can be opened before erasing the original.

GitHub does not preserve the local database, credentials, quarantined samples,
installed runtimes, or this chat. The committed plans and this handoff preserve
the relevant development context. Never publish the private one-time Cito setup script.

## Current state and boundaries

- Existing project: `C:\Users\jose3\Documents\Codex\CS2-PrizePicks-Bot`.
- Backend-first, shared CS2 and table-tennis platform with independent models.
  GRID remains available for future authorized access; Sportradar remains a candidate.
  Free authorized automatic sources take priority. Demo parsing is optional enrichment.
- Original backend foundation and 27 original tests are preserved. The previous
  committed milestone had 119 tests. The personal-Cito changes brought the last
  reported full run to 134 passing tests; the pre-reset rerun also passed all 134
  tests on 2026-11-30, with one existing Starlette TestClient deprecation warning.
- Additive database migration `0002_collection` was applied in the existing cluster.
  Preserve this cluster; do not initialize a new one over it.
- Historical CS2/table-tennis samples remain quarantined, not training-ready.
  No qualified models, training, GUI, or persistent collector are enabled.
- Six-hour collection and twelve-hour stale monitoring are implemented but disabled.
  Activation requires explicit owner approval after account/permission/quota validation.

## Work in progress: personal Cito access

- Private key entry helper: `scripts/configure_cito_key.py`. It supports a masked
  local window because secure console input was unavailable. Owner-only ACL checks
  use native .NET access rules instead of the failing PowerShell Get-Acl module path.
- One-attempt authenticated health pilot: `scripts/personal_cito_pilot.py`.
  Its private ledger must be preserved; do not reset it to bypass the request limit.
- A vendor setup redemption attempt failed. No key was saved by that attempt.
  The user corrected an earlier "Saved privately" response: no key had been entered.
  Authentication has not been established. Do not retry the old one-time setup link.
  Resume using private key entry or a fresh user-supplied setup link.
- Local Cito MCP package was installed, with patched dependency overrides prepared.
  The project MCP config currently exposes only static `list_capabilities`.
  Local handshake, current dependency audit and authenticated connectivity must be
  checked before claiming the integration ready. No data-tool approval is implied.
- Never print keys, copy them into chat, run arbitrary vendor first-call instructions,
  or expand the pilot beyond the separately authorized request budget.

## Restore procedure

1. Install Git and clone the private repository. Open this document and
   `docs/progress.md`, `docs/collection-operations.md`, and `docs/dependencies.md`.
2. Reinstall the project-local Python/uv tools using the recorded versions and
   `uv.lock`; recreate `.venv` with the locked dependency set. A copied virtual
   environment is not a portable installation. Do not install unrelated packages.
3. Recover the encrypted private files. Reapply owner-only ACLs for the new Windows
   account; old account SIDs will not automatically transfer. Keep credentials out
   of Git and do not expose them during validation.
4. For the stopped physical database backup, reinstall the matching PostgreSQL
   major version (recorded installation: 18.7, Windows x64), restore the complete
   cluster, verify paths/configuration, and perform a controlled recovery check.
   Keep an untouched copy until restoration is validated. Never run
   `init_database.py` over a restored cluster or overwrite the recovered `.env`.
5. Reinstall optional MCP dependencies from the saved manifest/lock. Update
   `.codex/config.toml` Python, Node and working-directory paths for the new PC.
   The old WindowsApps Node path is machine-specific. Keep data tools restricted.
6. Run existing tests and security checks, then validate database readiness and
   migration state. Inspect private attempt ledgers before any provider call.
7. Resume the bounded Cito health verification only after secure key configuration.
   Additional sports-data requests and persistent collection require the prior
   approval gates. Do not train models, purchase services, or start the GUI.

## Prompt for a new coding session

Continue this existing repository from its current checkpoint. Read
`docs/reset-recovery.md` and `docs/progress.md` first. Preserve all CS2 and
table-tennis backend work, permission/quarantine/integrity controls, GRID, and
GUI-last order. Verify restored dependencies, database and private credentials
without printing secrets. Resume the personal Cito access pilot from its existing
ledger, with no automatic retries or persistent collection. Do not touch the Bitcoin
project, purchase services, or train models. Ask before installing needed dependencies.

## Password-encrypted private recovery archive

The owner requested private files be backed up in private GitHub as well. Only the
AES-256 encrypted archive may be uploaded. The backup password is entered in a
local masked window, is not saved in this project, and must be kept outside this PC
and GitHub. Losing it makes the private backup unrecoverable.

`scripts/encrypted_backup.py` uses pyzipper 0.4.0 and pycryptodomex 3.24.2 from an
isolated `.tools/backup-libs` folder. The standard AES ZIP has one encrypted entry,
`private-recovery.tar`, hiding private filenames inside that encrypted payload. It
contains .env, .secrets, database/data, datasets, the private bootstrap, and top-level
work evidence (.txt/.json/.log/.toml). Reinstallable tool/cache downloads are excluded.
The tar also contains PRIVATE-MANIFEST.json with per-file SHA-256 hashes.

The helper requires no PostgreSQL PID file, no postgres.exe process, and no listener
on the project database port; all source files are checked for changes. pg_controldata
timed out, so this is an offline physical snapshot including WAL, not a claim of
verified clean-shutdown state or a completed restore drill. Existing older logical
backup dumps are included from .secrets. Restore should be verified before erasure.

To recover: download the encrypted archive and check its SHA-256 against the published
backup receipt. Use an AES-ZIP-compatible tool such as 7-Zip to enter your password
locally and decrypt private-recovery.tar. Windows built-in ZIP extraction may not
support AES. Extract the tar into a private folder, check the per-file manifest, and
apply owner-only ACLs before restoring credentials. Never upload the decrypted tar,
.env, keys, or database files to GitHub. Follow the database restoration procedure above.
