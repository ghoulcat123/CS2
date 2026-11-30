"""Project-local stdio bridge. Read the private key at startup, never from CLI/config."""

import argparse
import os
import subprocess
import sys

from cs2_intelligence.providers.safety import safe_path
from cs2_intelligence.settings import ROOT
from dotenv import dotenv_values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--node", required=True)
    args = parser.parse_args()
    config = dotenv_values(safe_path(ROOT / ".env", max_bytes=65536))
    key = config.get("CS2_CITO_API_KEY") or config.get("CITO_API_KEY") or ""
    # No application DB/API credentials or Node preload options reach the third-party process.
    allowed = {
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "PATH",
        "USERPROFILE",
        "LOCALAPPDATA",
        "APPDATA",
    }
    environment = {k: v for k, v in os.environ.items() if k.upper() in allowed}
    environment.update(CITO_API_KEY=key, CITO_API_BASE="https://api.citoapi.com/api/v1")
    entry = ROOT / ".tools/cito-mcp/node_modules/cito-mcp/dist/index.js"
    result = subprocess.run(
        [str(safe_path(args.node, max_bytes=300_000_000)), str(entry)],
        cwd=ROOT,
        env=environment,
        stdin=sys.stdin.buffer,
        stdout=sys.stdout.buffer,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        check=False,
    )
    return result.returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        # stderr may be surfaced by the MCP client. Do not expose exception inputs.
        sys.exit(1)
