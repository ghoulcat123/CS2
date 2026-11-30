"""Masked local entry for an authenticated AES-256 ZIP; never saves a password."""

import hashlib
import io
import json
import os
import secrets
import socket
import subprocess
import sys
import tarfile
import threading
from pathlib import Path
from queue import Queue

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".tools/backup-libs"))
import pyzipper  # noqa: E402

OUTPUT = ROOT / "work/private-recovery-2026-11-30.aes.zip"
STATUS = ROOT / "work/private-recovery-status.json"


def encrypt_and_verify(payload, password, target):
    with pyzipper.AESZipFile(
        target, "x", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES
    ) as archive:
        archive.setpassword(password)
        archive.setencryption(pyzipper.WZ_AES, nbits=256)
        archive.writestr("private-recovery.tar", payload)
    with pyzipper.AESZipFile(target) as archive:
        info = archive.infolist()
        if not (len(info) == 1 and info[0].flag_bits & 1 and info[0].wz_aes_strength == 3):
            raise ValueError("encryption_verification_failed")
        archive.setpassword(password)
        restored = archive.read("private-recovery.tar")
        if not secrets.compare_digest(
            hashlib.sha256(restored).digest(), hashlib.sha256(payload).digest()
        ):
            raise ValueError("round_trip_verification_failed")
    with pyzipper.AESZipFile(target) as archive:
        archive.setpassword(secrets.token_bytes(48))
        try:
            archive.read("private-recovery.tar")
        except RuntimeError:
            pass
        else:
            raise ValueError("wrong_password_accepted")


def stopped_cluster():
    if (ROOT / "database/data/postmaster.pid").exists():
        raise ValueError("database_must_be_stopped")
    result = subprocess.run(
        ["tasklist.exe", "/FI", "IMAGENAME eq postgres.exe", "/FO", "CSV", "/NH"],
        capture_output=True,
        timeout=15,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        check=True,
    )
    if b"postgres.exe" in result.stdout.lower():
        raise ValueError("postgres_process_running")
    with socket.socket() as connection:
        connection.settimeout(2)
        if connection.connect_ex(("127.0.0.1", 55432)) == 0:
            raise ValueError("database_port_listening")


def create_backup(password):
    stopped_cluster()
    if OUTPUT.exists():
        raise ValueError("backup_already_exists")
    paths = [ROOT / ".env"]
    for folder in (".secrets", "database/data", "datasets"):
        base = ROOT / folder
        if not base.is_dir():
            raise ValueError("required_private_folder_missing")
        for current, directories, files in os.walk(base, followlinks=False):
            parent = Path(current)
            if parent.is_symlink() or parent.is_junction():
                raise ValueError("linked_directory_rejected")
            for name in directories:
                child = parent / name
                if child.is_symlink() or child.is_junction():
                    raise ValueError("linked_directory_rejected")
            paths.extend(parent / name for name in files)
    paths.extend(
        p
        for p in (ROOT / "work").iterdir()
        if p.is_file() and p.suffix in {".txt", ".json", ".log", ".toml"} and p != STATUS
    )
    bootstrap = ROOT / "cito-setup.mjs"
    if bootstrap.exists():
        paths.append(bootstrap)
    manifest = []
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        for path in sorted(set(paths)):
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError("unsafe_file_path")
            before = path.stat()
            data = path.read_bytes()
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError("file_changed_during_backup")
            name = path.relative_to(ROOT).as_posix()
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), 0o600
            archive.addfile(info, io.BytesIO(data))
            manifest.append(
                {"path": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            )
        data = json.dumps(
            {"files": manifest, "postgresql": "18.7", "date": "2026-11-30"}, indent=2
        ).encode()
        info = tarfile.TarInfo("PRIVATE-MANIFEST.json")
        info.size, info.mode = len(data), 0o600
        archive.addfile(info, io.BytesIO(data))
    stopped_cluster()
    for item in manifest:
        if hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("source_changed_during_backup")
    encrypt_and_verify(buffer.getvalue(), password, OUTPUT)
    status = {
        "status": "encrypted_and_verified",
        "files": len(manifest),
        "bytes": OUTPUT.stat().st_size,
        "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
        "plaintext_uploaded": False,
        "github_upload_verified": False,
    }
    STATUS.write_text(json.dumps(status, indent=2))


def window():
    import tkinter as tk

    app = tk.Tk()
    app.title("CS2 - encrypted recovery backup")
    app.resizable(False, False)
    tk.Label(
        app,
        text="Choose a NEW backup password: at least 24 characters.\n"
        "Use six or more unrelated random words, or a password manager.\n"
        "Keep it outside this PC and GitHub. It cannot be recovered if lost.",
        padx=22,
        pady=16,
    ).pack()
    tk.Label(app, text="Backup password (not your Cito API key)").pack()
    first = tk.Entry(app, show="*", width=58)
    first.pack(padx=22, pady=8)
    tk.Label(app, text="Confirm backup password").pack()
    second = tk.Entry(app, show="*", width=58)
    second.pack(padx=22, pady=8)
    saved = tk.BooleanVar(value=False)
    tk.Checkbutton(
        app, text="I saved this password outside this PC and GitHub", variable=saved
    ).pack()
    message = tk.Label(app, text="", wraplength=480, padx=22, pady=12)
    message.pack()
    queue = Queue()

    def worker(password):
        try:
            create_backup(password)
            queue.put(True)
        except Exception:
            STATUS.write_text(json.dumps({"status": "failed_do_not_upload"}))
            queue.put(False)

    def poll():
        if queue.empty():
            app.after(200, poll)
            return
        message.config(
            text=(
                "Encrypted and verified. Tell Codex: backup ready."
                if queue.get()
                else "Backup stopped safely. Tell Codex it failed; do not send your password."
            )
        )

    def start():
        value = first.get()
        if len(value) < 24 or value != second.get() or not saved.get():
            message.config(
                text="Use at least 24 characters, match both fields, "
                "and confirm the password is saved outside this PC."
            )
            return
        password = value.encode("utf-8")
        first.delete(0, tk.END)
        second.delete(0, tk.END)
        first.config(state="disabled")
        second.config(state="disabled")
        button.config(state="disabled")
        message.config(text="Encrypting and verifying locally. Please wait.")
        threading.Thread(target=worker, args=(password,), daemon=False).start()
        app.after(200, poll)

    button = tk.Button(app, text="Create encrypted backup", command=start)
    button.pack(pady=(0, 18))
    STATUS.write_text(json.dumps({"status": "waiting_for_local_password"}))
    first.focus_set()
    app.mainloop()


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        target = ROOT / "work/backup-encryption-self-test.zip"
        try:
            encrypt_and_verify(secrets.token_bytes(512), secrets.token_bytes(48), target)
            stopped_cluster()
            print(
                "AES-256 round-trip, wrong-password rejection and stopped-database checks passed."
            )
        finally:
            target.unlink(missing_ok=True)
    else:
        window()
