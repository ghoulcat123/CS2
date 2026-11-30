"""Isolated account verification. One health attempt; no automatic data calls or retries.

Only sanitized account metadata and attempt counts are persisted, never credentials
or raw provider responses. Production quota/configuration tables are not used.
"""

import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import httpx
from pydantic import SecretStr

from cs2_intelligence.providers.cito import BASE
from cs2_intelligence.providers.safety import read_response, safe_path, strict_json


def integer(value):
    if isinstance(value, str) and value.isdecimal() and len(value) <= 12:
        value = int(value)
    return value if type(value) is int and 0 <= value <= 10**12 else None


def health_summary(body, headers):
    if not isinstance(body, dict) or not isinstance(body.get("key"), dict):
        raise ValueError("invalid_authenticated_health")
    if body["key"].get("valid") is not True:
        raise ValueError("personal_key_not_authenticated")
    tier = headers.get("x-cito-tier", body.get("tier"))
    tier = tier.upper() if isinstance(tier, str) else None
    if tier not in {"FREE", "STARTER", "PRO", "BUSINESS", "SCALE", "ENTERPRISE", "TRIAL"}:
        tier = "unrecognized_or_absent"
    limits = body.get("rateLimit", {})
    limits = limits if isinstance(limits, dict) else {}
    monthly = limits.get("monthly", {})
    monthly = monthly if isinstance(monthly, dict) else {}
    per_minute = limits.get("perMinute", {})
    per_minute = per_minute if isinstance(per_minute, dict) else {}
    limit = integer(headers.get("x-ratelimit-monthly-limit", monthly.get("limit")))
    remaining = integer(headers.get("x-ratelimit-monthly-remaining", monthly.get("remaining")))
    reset = integer(headers.get("x-ratelimit-monthly-reset"))
    reset_at = None
    if reset is not None:
        try:
            reset_at = datetime.fromtimestamp(reset, UTC).isoformat()
        except (ValueError, OverflowError, OSError):
            pass
    if reset_at is None and isinstance(monthly.get("resetsAt"), str):
        try:
            stamp = datetime.fromisoformat(monthly["resetsAt"].replace("Z", "+00:00"))
            if stamp.tzinfo is not None:
                reset_at = stamp.astimezone(UTC).isoformat()
        except ValueError:
            pass
    if remaining is not None and limit is not None and remaining > limit:
        raise ValueError("inconsistent_quota_metadata")
    return {
        "authenticated": True,
        "tier": tier,
        "monthly_limit": limit,
        "monthly_remaining": remaining,
        "monthly_reset_at": reset_at,
        "published_per_minute": integer(per_minute.get("published")),
        "reported_per_minute_limit": integer(headers.get("x-ratelimit-limit")),
        "authenticated_health_only": True,
        "cs2_endpoint_permissions": "not_tested",
        "retention_and_training_permissions": "not_established_by_authentication",
    }


def reject_secret_echo(body, key):
    pending = [body]
    while pending:
        value = pending.pop()
        if isinstance(value, str) and key in value:
            raise ValueError("credential_echo_rejected")
        if isinstance(value, dict):
            pending.extend(value.keys())
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)


class PersonalPilot:
    def __init__(self, key: SecretStr, ledger: Path, client=None):
        if not key.get_secret_value() or key.get_secret_value().startswith("pk_demo_"):
            raise ValueError("personal_key_required")
        self.key, self.ledger = key, safe_path(ledger)
        self.client = client or httpx.Client(
            timeout=httpx.Timeout(20, connect=10),
            follow_redirects=False,
            trust_env=False,
        )

    def close(self):
        self.client.close()

    def save(self, state):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.ledger.parent, delete=False) as f:
                temporary = Path(f.name)
                f.write(json.dumps(state, indent=2).encode())
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary, self.ledger)
        finally:
            if temporary and temporary.exists():
                temporary.unlink()

    @contextmanager
    def locked_state(self):
        marker = safe_path(self.ledger.with_suffix(".lock"))
        descriptor = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            os.close(descriptor)
            fingerprint = hashlib.sha256(self.key.get_secret_value().encode()).hexdigest()
            if self.ledger.exists():
                state = strict_json(safe_path(self.ledger, max_bytes=65536).read_bytes())
                if not isinstance(state, dict) or state.get("key_fingerprint") != fingerprint:
                    raise ValueError("pilot_account_changed_review_required")
            else:
                state = {
                    "version": 1,
                    "key_fingerprint": fingerprint,
                    "health_attempts": 0,
                    "data_attempts": [],
                    "data_approved": False,
                    "production_data_modified": False,
                    "automatic_collection_enabled": False,
                }
            yield state
        finally:
            marker.unlink()

    def health(self):
        with self.locked_state() as state:
            if state.get("health_attempts") != 0:
                raise ValueError("health_already_attempted_no_automatic_retry")
            state["health_attempts"] = 1
            state["health_attempted_at"] = datetime.now(UTC).isoformat()
            state["health_outcome"] = "reserved_before_request"
            self.save(state)
            try:
                with self.client.stream(
                    "GET",
                    BASE + "/health",
                    follow_redirects=False,
                    headers={
                        "x-api-key": self.key.get_secret_value(),
                        "Accept-Encoding": "identity",
                    },
                ) as response:
                    state["health_http_status"] = response.status_code
                    if response.status_code != 200:
                        raise ValueError("health_http_rejected")
                    body = strict_json(read_response(response))
                    reject_secret_echo(body, self.key.get_secret_value())
                    summary = health_summary(body, response.headers)
                state["health"] = summary
                state["health_outcome"] = "authenticated"
                self.save(state)
                return summary
            except (httpx.HTTPError, ValueError, TypeError, KeyError):
                state["health_outcome"] = "failed_or_rejected_no_retry"
                self.save(state)
                raise ValueError("health_verification_failed_no_retry") from None
