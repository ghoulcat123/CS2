"""Limits for untrusted feed/file data; errors contain fixed codes only."""

import json
import math
import stat
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

MAX_BYTES = 2_000_000


def strict_json(raw: bytes):
    if len(raw) > MAX_BYTES:
        raise ValueError("response_too_large")
    try:
        source = raw.decode("utf-8")
        depth, quoted, escaped = 0, False, False
        for char in source:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char in "[{":
                depth += 1
                if depth > 32:
                    raise ValueError("json_complexity")
            elif char in "]}":
                depth -= 1

        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate_json_key")
                result[key] = value
            return result

        def invalid_constant(_):
            raise ValueError("nonfinite_json")

        result = json.loads(source, object_pairs_hook=unique, parse_constant=invalid_constant)
        pending, count = [result], 0
        while pending:
            value = pending.pop()
            count += 1
            if count > 100_000:
                raise ValueError("json_complexity")
            if isinstance(value, dict):
                pending.extend(value.keys())
                pending.extend(value.values())
            elif isinstance(value, list):
                pending.extend(value)
            elif isinstance(value, str) and len(value) > 65536:
                raise ValueError("json_string_limit")
            elif isinstance(value, float) and not math.isfinite(value):
                raise ValueError("nonfinite_json")
        return result
    except (UnicodeError, RecursionError, json.JSONDecodeError):
        raise ValueError("invalid_json") from None


def read_response(response, *, maximum=MAX_BYTES, seconds=35):
    if response.headers.get("content-encoding", "identity").lower() != "identity":
        raise ValueError("compressed_response_rejected")
    started = time.monotonic()
    chunks, size = [], 0
    # Do not buffer to a minimum chunk size: slow trickles must reach the deadline check.
    for chunk in response.iter_bytes():
        size += len(chunk)
        if size > maximum:
            raise ValueError("response_too_large")
        if time.monotonic() - started > seconds:
            raise ValueError("response_deadline")
        chunks.append(chunk)
    return b"".join(chunks)


def retry_seconds(value, now=None):
    now = now or datetime.now(UTC)
    try:
        delay = float(value)
    except (ValueError, TypeError):
        try:
            stamp = parsedate_to_datetime(value)
            if stamp.tzinfo is None:
                raise ValueError
            delay = (stamp - now).total_seconds()
        except (ValueError, TypeError, OverflowError):
            raise ValueError("invalid_retry_after") from None
    if not math.isfinite(delay) or delay < 0:
        raise ValueError("invalid_retry_after")
    return delay


def safe_path(path: Path, *, max_bytes=None):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if part.exists() or part.is_symlink():
            info = part.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise ValueError("reparse_or_symlink_rejected")
    if max_bytes is not None:
        if not path.is_file() or path.stat().st_size > max_bytes:
            raise ValueError("file_size_or_type_rejected")
    return path
