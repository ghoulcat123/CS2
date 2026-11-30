"""Back up CS2, restore to a disposable local DB, migrate and test there, then migrate CS2.

No network provider calls. No synthetic rows are committed in the real project database.
The only database dropped is the uniquely named test database created by this invocation.
"""

import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import psycopg
from alembic import command
from alembic.config import Config
from cs2_intelligence.providers.budget import Budget, Deferred
from cs2_intelligence.providers.collection_store import accounts, events, queue, requests
from cs2_intelligence.providers.coordinator import enqueue, worker_lock
from cs2_intelligence.settings import ROOT, Settings
from psycopg import sql
from sqlalchemy import create_engine, func, insert, select, text, update
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError


def upgrade(engine):
    with engine.begin() as conn:
        config = Config(str(ROOT / "alembic.ini"))
        config.attributes["connection"] = conn
        command.upgrade(config, "head")


def fingerprints(connection, names=None):
    names = names or [
        r[0]
        for r in connection.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' "
            "AND tablename <> 'alembic_version' ORDER BY tablename"
        )
    ]
    output = {}
    for name in names:
        rows = connection.execute(
            sql.SQL("SELECT row_to_json(t)::text FROM {} t").format(sql.Identifier(name))
        ).fetchall()
        canonical = "\n".join(sorted(r[0] for r in rows)).encode()
        output[name] = {"rows": len(rows), "sha256": hashlib.sha256(canonical).hexdigest()}
    return output


def main():
    url = make_url(Settings().database_url.get_secret_value())
    if (url.host, url.port, url.database, url.username) != ("127.0.0.1", 55432, "cs2", "cs2_app"):
        raise ValueError("isolated_cs2_database_required")
    password = (ROOT / ".secrets/database-admin.txt").read_text().strip()
    admin_url = url.set(username="cs2_admin", password=password)
    params = dict(host=url.host, port=url.port, user="cs2_admin", password=password)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    backup = ROOT / ".secrets" / f"cs2-before-collection-{stamp}.dump"
    executable = ROOT / ".tools/postgresql/pgsql/bin"
    environment = os.environ | {"PGPASSWORD": password}

    def pg(program, *args):
        result = subprocess.run(
            [
                str(executable / (program + ".exe")),
                "--host=127.0.0.1",
                "--port=55432",
                "--username=cs2_admin",
                "--no-password",
                *args,
            ],
            env=environment,
            capture_output=True,
            timeout=120,
            check=False,
        )
        if result.returncode:
            raise ValueError("local_database_tool_failed_no_secret_output")

    with psycopg.connect(dbname="cs2", **params) as conn:
        before = fingerprints(conn)
    pg("pg_dump", "--format=custom", f"--file={backup}", "cs2")
    temporary = "cs2_collection_audit_" + uuid4().hex
    created = False
    test_engine = None
    with psycopg.connect(dbname="postgres", autocommit=True, **params) as admin:
        try:
            admin.execute(
                sql.SQL("CREATE DATABASE {} OWNER cs2_admin").format(sql.Identifier(temporary))
            )
            created = True
            pg("pg_restore", "--exit-on-error", f"--dbname={temporary}", str(backup))
            with psycopg.connect(dbname=temporary, **params) as restored:
                assert fingerprints(restored, list(before)) == before
            migration_engine = create_engine(admin_url.set(database=temporary))
            try:
                upgrade(migration_engine)
                upgrade(migration_engine)
            finally:
                migration_engine.dispose()
            with psycopg.connect(dbname=temporary, **params) as restored:
                assert fingerprints(restored, list(before)) == before
            test_engine = create_engine(url.set(database=temporary), pool_size=5)
            with test_engine.connect() as conn:
                for table in ("feed_observations", "feed_refresh_requests", "collection_events"):
                    for privilege in ("UPDATE", "DELETE"):
                        assert not conn.scalar(
                            text("SELECT has_table_privilege(current_user,:table,:privilege)"),
                            {"table": table, "privilege": privilege},
                        )
                assert not conn.scalar(
                    text("SELECT has_schema_privilege(current_user,'public','CREATE')")
                )
                for table in (accounts, requests, queue):
                    assert not conn.scalar(
                        text("SELECT has_table_privilege(current_user,:table,'DELETE')"),
                        {"table": table.name},
                    )
            with worker_lock(test_engine):
                try:
                    with worker_lock(test_engine):
                        raise AssertionError("duplicate_worker_allowed")
                except Deferred as exc:
                    assert str(exc) == "worker_already_running"
            now = datetime.now(UTC)
            budget = Budget(test_engine, "synthetic-audit-only", lambda: now, spacing=0)
            budget.configure("cito", 500, now + timedelta(days=30))
            with ThreadPoolExecutor(max_workers=4) as pool:
                reservations = list(pool.map(lambda _: budget.reserve("baseline"), range(8)))
            assert len(set(reservations)) == 8
            with test_engine.connect() as conn:
                assert (
                    conn.scalar(
                        select(accounts.c.remaining).where(accounts.c.id == budget.account_id)
                    )
                    == 492
                )
            with test_engine.begin() as conn:
                job = enqueue(
                    conn,
                    provider="cito",
                    sport="cs2",
                    account=budget.account_id,
                    kind="today",
                    stream="match_status",
                    scope="synthetic",
                    arguments={},
                    bucket="baseline",
                    priority=0,
                    now=now,
                )
            with test_engine.connect() as conn:
                transaction = conn.begin()
                conn.execute(update(queue).where(queue.c.id == job).values(checkpoint={"page": 2}))
                conn.execute(
                    insert(events).values(
                        id=uuid4().hex, job_id=job, occurred_at=now, outcome="synthetic"
                    )
                )
                transaction.rollback()
                assert conn.scalar(select(queue.c.checkpoint).where(queue.c.id == job)) == {}
                assert conn.scalar(select(func.count()).select_from(events)) == 0
            # PostgreSQL enforces referential integrity and the training quarantine gate.
            for statement in (
                "INSERT INTO collection_events VALUES ('bad','missing',now(),'test',NULL)",
                "INSERT INTO feed_observations (id,provider,sport,source_id,stream,payload_hash,"
                "payload,permission_id,adapter_version,observed_at,scheduled_at,lifecycle,"
                "validation,training_eligible) VALUES ('bad','test','cs2','bad','test','hash',"
                "'{}','test','test',now(),now(),'live','unreconciled',true)",
            ):
                rejected = False
                try:
                    with test_engine.begin() as conn:
                        conn.execute(text(statement))
                except DBAPIError:
                    rejected = True
                assert rejected
        finally:
            if test_engine:
                test_engine.dispose()
            if created:
                # Identifier is generated above, never supplied by a user or provider.
                assert temporary.startswith("cs2_collection_audit_") and temporary != "cs2"
                admin.execute(
                    sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(temporary))
                )
    production = create_engine(admin_url)
    try:
        upgrade(production)
        upgrade(production)
    finally:
        production.dispose()
    with psycopg.connect(dbname="cs2", **params) as conn:
        assert fingerprints(conn, list(before)) == before
        assert (
            conn.execute("SELECT version_num FROM alembic_version").fetchone()[0]
            == "0002_collection"
        )
    report = {
        "checked_at": stamp,
        "backup_file": backup.name,
        "backup_sha256": hashlib.sha256(backup.read_bytes()).hexdigest(),
        "original_tables": before,
        "restore_verified": True,
        "migration_repeat_safe": True,
        "concurrent_reservations": 8,
        "duplicate_worker_blocked": True,
        "foreign_key_and_training_gate_enforced": True,
        "checkpoint_event_rollback_verified": True,
        "existing_data_unchanged": True,
        "disposable_database_removed": True,
        "project_migration": "0002_collection",
        "synthetic_rows_in_project": 0,
    }
    (ROOT / "work/collection-db-audit.json").write_text(json.dumps(report, indent=2))
    print(
        "PASS: verified private backup/restore, additive migration, roles, concurrency, "
        "rollback, constraints; original rows unchanged; disposable test DB removed"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Database audit failed; no credential values printed") from None
