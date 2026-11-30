# Verified project recovery backup — 2026-11-30

Saved in the private repository ghoulcat123/CS2.

- Source snapshot: local checkpoint e6e52270c0bba5cd4703eaec8d229bf7d9313e04, uploaded as GitHub commit 6ec48a550165721a1c3e534570b971ece80d52ba.
- Full original Git history: pre-reset-complete-2026-11-30.bundle. Local Git bundle verification passed.
- Encrypted private backup: private-recovery-2026-11-30.aes.zip; 1,365 files; 9,121,396 bytes. Includes credentials, database cluster/WAL, quarantined datasets and recovery evidence.
- Both uploaded files were fetched through GitHub and their blob identities matched local git hash-object results exactly.
- AES-256 encryption, authenticated decryption/byte comparison, and wrong-password rejection passed locally. The password is not saved here; keep it outside the PC being reset.
- Latest backend suite: 134 passing tests. Encryption helper self-test and lint passed separately.

| File | SHA-256 | Verified Git blob SHA |
|---|---|---|
| private-recovery-2026-11-30.aes.zip | e98dbfcece331aa3eef0ef10708a94ba37a435d21e94e9d865d257fe25ec0f39 | af912736c847d6b1952beb1629bdcf34ae663b9b |
| pre-reset-complete-2026-11-30.bundle | 9f6447dacf88ca91a5816f154cc818a044bf90efcd0b579cd3b156d923d91c54 | 639dc5a829095d2ce2a5f13cbeae4d1e7ff120a4 |

## Restore after resetting

1. Sign in to GitHub and clone/download this repository.
2. Read docs/reset-recovery.md. To recover the original local Git history, download the bundle and run `git clone pre-reset-complete-2026-11-30.bundle CS2-PrizePicks-Bot` in a new empty destination.
3. Download the encrypted ZIP, verify its SHA-256, and decrypt with your password using an AES-ZIP-compatible application such as 7-Zip. Extract its private-recovery.tar only into a private local folder. Never upload the decrypted contents.
4. Reapply owner-only permissions for the new Windows account; recreate runtimes from the version records and dependency locks. Restore the database with compatible PostgreSQL 18 binaries. Do not initialize over the recovered database.
5. Check PRIVATE-MANIFEST.json file hashes, run existing tests, and resume from the saved handoff. Cito authentication remains unresolved; collection and model training remain disabled.

Scope: this is a backup of this CS2 + table-tennis project, not other PC files or the Bitcoin bot. Reinstallable tools/caches are omitted. PostgreSQL was offline and its full cluster plus WAL was captured, but pg_controldata timed out and a fresh database restore/startup drill was not completed. Archive integrity verification does not replace database restore validation.
