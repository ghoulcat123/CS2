# Dependency decisions and installation provenance

Audit/install date: 2026-11-12, America/Phoenix.

## Installed

- uv 0.13.8: official GitHub release Windows x64 ZIP. SHA256 verified against
  GitHub release asset metadata:
  `529e78a9cec6cd7e3e014f7ecd8bda0c113969d4ed0f2efeedb85c30943325b8`.
- CPython 3.12.16: uv-managed standalone Windows distribution, project-local.
- PostgreSQL 18.7: EDB binary archive linked by the official PostgreSQL Windows
  download page. Source: `https://sbp.enterprisedb.com/getfile.jsp?fileid=1260664`.
  Download SHA256: `ead0bbc27fb678fa24dcf86b738981323042abd073c744103bf7f3aed23f9a33`.
  This is a recorded local digest, not an independently published signature check.
- Python dependencies: exact versions and distribution hashes in `uv.lock`.
  FastAPI/Uvicorn: typed local API. Pydantic-settings: validated secret configuration.
  SQLAlchemy/Alembic/Psycopg: database access and later migrations.
  pytest/HTTPX: API tests. Ruff: lint/format. pip-audit: advisory checks.

Sources: https://docs.astral.sh/uv/getting-started/installation/ and
https://www.postgresql.org/download/windows/ . No third-party source code copied.
Package license metadata inventory is in `dependency-licenses.json`; legal review
of data licenses remains separate from software licensing.

## Deferred

V2 update: Awpy 3.3.0, Polars 2.1.0, polars-runtime-32 2.1.0, Typer 0.29.1
and shellingham 1.5.4 are now installed and locked for local intake. Earlier
dependency versions were preserved. Installed parser API checked directly; no
real-demo acceptance claimed. The deferral text below records the original decision.

Awpy/demoparser2 and Polars: Phase 2, with compatible pinned versions and real-demo
reconciliation. The current Awpy documentation requires Polars 2.x; do not assume
older examples are compatible. NumPy/SciPy/scikit-learn/LightGBM/XGBoost: Phase 4.
PyTorch and a CUDA toolkit: only if measured model needs justify them.
Node/npm/Next.js: Phase 8, after backend qualification. Rust source builds are not
needed for the installed foundation. No cloud services, feeds, or paid licenses purchased.

The HTTPX TestClient path emits a Starlette deprecation warning. Current tests pass;
evaluate a supported client migration before upgrading this locked dependency set.
