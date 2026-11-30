"""Local-only secret/history and dependency inventory. Never print matching values."""

import importlib.metadata
import json
import re
import subprocess

from cs2_intelligence.settings import ROOT, Settings
from sqlalchemy.engine import make_url


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    settings = Settings()
    known = [
        settings.api_token.get_secret_value(),
        make_url(settings.database_url.get_secret_value()).password,
        (ROOT / ".secrets/database-admin.txt").read_text().strip(),
    ]
    # Any future provider keys in the private config are checked without being displayed.
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and ("API_KEY" in line.split("=", 1)[0]):
            known.append(line.split("=", 1)[1].strip().strip('"'))
    known = [v.encode() for v in known if v and len(v) >= 12]
    findings, blobs = [], 0
    for item in git("rev-list", "--objects", "--all").decode().splitlines():
        identity, _, name = item.partition(" ")
        if git("cat-file", "-t", identity).strip() != b"blob":
            continue
        blobs += 1
        content = git("cat-file", "blob", identity)
        if any(secret in content for secret in known):
            findings.append({"path": name, "object": identity, "type": "known_private_secret"})
        if re.search(
            rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[A-Z0-9]{16}", content
        ):
            findings.append({"path": name, "object": identity, "type": "credential_pattern_review"})
    working_hits = []
    for folder in ("backend", "scripts", "docs", "work"):
        for path in (ROOT / folder).rglob("*"):
            if (
                path.is_file()
                and not path.is_symlink()
                and path.suffix in {".py", ".ps1", ".md", ".txt", ".json", ".log"}
                and path.stat().st_size <= 10_000_000
            ):
                if any(secret in path.read_bytes() for secret in known):
                    working_hits.append(str(path.relative_to(ROOT)))
    packages = [
        {
            "name": d.metadata["Name"],
            "version": d.version,
            "license": d.metadata.get("License-Expression") or d.metadata.get("License"),
            "direct_url_present": d.read_text("direct_url.json") is not None,
        }
        for d in importlib.metadata.distributions()
    ]
    report = {
        "revision": git("rev-parse", "HEAD").decode().strip(),
        "history_blobs_scanned": blobs,
        "history_findings": findings,
        "working_known_secret_hits": working_hits,
        "limitations": (
            "Known local values and selected credential patterns; "
            "not proof of absence of unknown secrets. Private stores excluded."
        ),
        "packages": packages,
    }
    output = ROOT / "work/security-inventory.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "history_blobs": blobs,
                "history_findings": len(findings),
                "working_hits": len(working_hits),
                "installed_packages": len(packages),
            }
        )
    )


if __name__ == "__main__":
    main()
