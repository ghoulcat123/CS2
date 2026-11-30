"""Initialize only this project's PostgreSQL cluster; refuse existing state."""

import secrets
import socket
import subprocess
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / ".tools/postgresql/pgsql/bin"
DATA = ROOT / "database/data"
PRIVATE = ROOT / ".secrets"
PORT = 55432


def run(*args: str) -> None:
    subprocess.run(args, check=True, cwd=ROOT)


def main() -> None:
    if DATA.exists() or (ROOT / ".env").exists():
        raise SystemExit("Existing CS2 state found; refusing to overwrite")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", PORT))
    PRIVATE.mkdir(exist_ok=True)
    identity = subprocess.check_output(["whoami"], text=True).strip()
    run("icacls", str(PRIVATE), "/inheritance:r", "/grant:r", f"{identity}:(OI)(CI)F")
    DATA.parent.mkdir(exist_ok=True)
    admin_password = secrets.token_urlsafe(36)
    app_password = secrets.token_urlsafe(36)
    password_file = PRIVATE / "init-password"
    password_file.write_text(admin_password, encoding="utf-8")
    try:
        run(
            str(BIN / "initdb.exe"),
            "-D",
            str(DATA),
            "-U",
            "cs2_admin",
            "--pwfile",
            str(password_file),
            "--auth=scram-sha-256",
            "--encoding=UTF8",
            "--locale=C",
        )
    finally:
        password_file.unlink(missing_ok=True)
    run("icacls", str(DATA), "/inheritance:r", "/grant:r", f"{identity}:(OI)(CI)F")
    with (DATA / "postgresql.conf").open("a", encoding="utf-8") as config:
        config.write("\nlisten_addresses = '127.0.0.1'\nport = 55432\n")
    (PRIVATE / "database-admin.txt").write_text(admin_password, encoding="utf-8")
    run(
        str(BIN / "pg_ctl.exe"), "-D", str(DATA), "-l", str(PRIVATE / "postgres.log"), "-w", "start"
    )
    try:
        with psycopg.connect(
            host="127.0.0.1",
            port=PORT,
            user="cs2_admin",
            password=admin_password,
            dbname="postgres",
            autocommit=True,
        ) as connection:
            connection.execute(
                sql.SQL("CREATE ROLE cs2_app LOGIN PASSWORD {}").format(sql.Literal(app_password))
            )
            connection.execute("CREATE DATABASE cs2 OWNER cs2_admin")
            connection.execute("REVOKE ALL ON DATABASE cs2 FROM PUBLIC")
            connection.execute("GRANT CONNECT ON DATABASE cs2 TO cs2_app")
        with psycopg.connect(
            host="127.0.0.1",
            port=PORT,
            user="cs2_admin",
            password=admin_password,
            dbname="cs2",
            autocommit=True,
        ) as connection:
            connection.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            connection.execute("GRANT USAGE ON SCHEMA public TO cs2_app")
        env_file = ROOT / ".env"
        env_file.write_text(
            f"CS2_API_TOKEN={secrets.token_urlsafe(48)}\n"
            f"CS2_DATABASE_URL=postgresql+psycopg://cs2_app:{app_password}@127.0.0.1:{PORT}/cs2\n",
            encoding="utf-8",
        )
        run("icacls", str(env_file), "/inheritance:r", "/grant:r", f"{identity}:F")
        print("Isolated database initialized. Credentials saved privately; not displayed.")
    finally:
        run(str(BIN / "pg_ctl.exe"), "-D", str(DATA), "-w", "stop", "-m", "fast")


if __name__ == "__main__":
    main()
