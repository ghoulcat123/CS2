"""Atomic local dotenv update. No network, logging or credential return values."""

import os
import re
import tempfile
from pathlib import Path

from cs2_intelligence.providers.safety import safe_path


def save_cito_key(env_path: Path, private_dir: Path, key: str):
    if not re.fullmatch(r"[A-Za-z0-9_./+=-]{16,512}", key) or key.startswith("pk_demo_"):
        raise ValueError("personal_key_format_invalid")
    env_path = safe_path(env_path, max_bytes=65536)
    private_dir = safe_path(private_dir)
    if not private_dir.is_dir():
        raise ValueError("existing_private_directory_required")
    original = env_path.read_bytes()
    source = original.decode("utf-8")
    preserved = []
    for line in source.splitlines(keepends=True):
        if re.match(r"^\s*(?:export\s+)?CS2_CITO_(?:API_KEY|ENABLED)\s*=", line):
            continue
        preserved.append(line)
    body = "".join(preserved)
    if body and not body.endswith(("\n", "\r")):
        body += "\n"
    body += f'CS2_CITO_API_KEY="{key}"\nCS2_CITO_ENABLED=false\n'
    temporary = None
    try:
        # Caller verifies the existing Windows owner-only ACL on this private directory.
        with tempfile.NamedTemporaryFile(dir=private_dir, prefix="cito-env-", delete=False) as f:
            temporary = Path(f.name)
            f.write(body.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        if env_path.read_bytes() != original:
            raise ValueError("configuration_changed_during_input")
        os.replace(temporary, env_path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
