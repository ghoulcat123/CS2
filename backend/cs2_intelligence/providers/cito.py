"""Disabled-until-configured REST adapter. No SSE, composite calls or URL following."""

import re
import time
from datetime import UTC, datetime, timedelta

import httpx
from pydantic import SecretStr
from sqlalchemy import insert, select, update

from cs2_intelligence.providers.budget import Deferred
from cs2_intelligence.providers.collection_store import aware, cache
from cs2_intelligence.providers.safety import read_response, retry_seconds, strict_json
from cs2_intelligence.providers.storage import digest
from cs2_intelligence.providers.sync import timestamp

BASE = "https://api.citoapi.com/api/v1"
LISTS = {
    "today": "cs2/matches/today",
    "upcoming": "cs2/matches/upcoming",
    "past": "cs2/matches/past",
    "live": "cs2/live",
}
DETAILS = {
    "match": ("match", "cs2/matches/{id}"),
    "maps": ("match", "cs2/matches/{id}/maps"),
    "players": ("match", "cs2/matches/{id}/player-stats"),
    "rounds": ("map", "cs2/maps/{id}/rounds"),
    "roster": ("team", "cs2/teams/{id}"),
}


def endpoint(kind, arguments):
    arguments = dict(arguments)
    if kind == "health" and not arguments:
        return "health", {}
    if kind in LISTS:
        if set(arguments) - {"eventId", "from", "to", "page", "limit"}:
            raise ValueError("unsupported_query")
        for key in ("from", "to"):
            if key in arguments:
                timestamp(arguments[key])
        if "eventId" in arguments and not re.fullmatch(
            r"cs2-event-[0-9]{1,12}", arguments["eventId"]
        ):
            raise ValueError("invalid_event_id")
        for key, limit in (("page", 20), ("limit", 100)):
            if key in arguments and (
                type(arguments[key]) is not int or not 1 <= arguments[key] <= limit
            ):
                raise ValueError("invalid_pagination")
        if kind == "live" and arguments:
            raise ValueError("unverified_live_filters")
        return LISTS[kind], arguments
    if kind not in DETAILS or set(arguments) != {"id"}:
        raise ValueError("unsupported_endpoint")
    identity_type, path = DETAILS[kind]
    pattern = (
        r"cs2-match-[0-9]{1,12}-map-[1-9]"
        if identity_type == "map"
        else rf"cs2-{identity_type}-[0-9]{{1,12}}"
    )
    if not isinstance(arguments["id"], str) or not re.fullmatch(pattern, arguments["id"]):
        raise ValueError("invalid_source_id")
    return path.format(id=arguments["id"]), {}


def validate_body(body, kind):
    if not isinstance(body, dict) or body.get("success") is not True or "data" not in body:
        raise ValueError("invalid_cito_envelope")
    if not isinstance(body.get("meta", {}), dict):
        raise ValueError("invalid_metadata")
    data = body["data"]
    if kind in {*LISTS, "maps", "players"}:
        if not isinstance(data, list) or len(data) > 200:
            raise ValueError("invalid_list_schema")
        if any(not isinstance(row, dict) for row in data):
            raise ValueError("invalid_record_schema")
    elif not isinstance(data, dict):
        raise ValueError("invalid_detail_schema")
    if kind in LISTS:
        seen = set()
        for row in data:
            identity = row.get("id")
            if not isinstance(identity, str) or not re.fullmatch(
                r"cs2-match-[0-9]{1,12}", identity
            ):
                raise ValueError("invalid_match_id")
            if identity in seen:
                raise ValueError("duplicate_match_id")
            seen.add(identity)
            timestamp(row.get("startsAt"))
            if row.get("status") not in {
                "upcoming",
                "scheduled",
                "live",
                "in_progress",
                "completed",
                "finished",
                "postponed",
                "cancelled",
            }:
                raise ValueError("unknown_match_status")
    if kind == "players":
        scopes = set()
        for row in data:
            scope = (row.get("mapId"), row.get("playerId"))
            if not all(isinstance(v, str) and v for v in scope) or scope in scopes:
                raise ValueError("invalid_or_duplicate_player_scope")
            scopes.add(scope)
    pending = [data]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key
                    in {"kills", "deaths", "headshots", "assists", "flashAssists", "roundsPlayed"}
                    and item is not None
                ):
                    if type(item) is not int or item < 0:
                        raise ValueError("invalid_stat_counter")
                pending.append(item)
            if (
                type(value.get("headshots")) is int
                and type(value.get("kills")) is int
                and value["headshots"] > value["kills"]
            ):
                raise ValueError("headshots_exceed_kills")
        elif isinstance(value, list):
            pending.extend(value)
    return body


class CitoAdapter:
    provider, sport, version = "cito", "cs2", "cito-rest-v1"

    def __init__(
        self,
        key: SecretStr,
        permission,
        evidence,
        budget,
        *,
        enabled=False,
        client=None,
        sleep=time.sleep,
    ):
        import hashlib

        if not enabled or not key.get_secret_value().strip():
            raise ValueError("cito_disabled_or_missing_key")
        if (
            permission.provider != self.provider
            or hashlib.sha256(evidence).hexdigest() != permission.evidence_sha256
        ):
            raise ValueError("permission_evidence_mismatch")
        self.key, self.permission, self.budget = key, permission, budget
        self.client = client or httpx.Client(timeout=30, trust_env=False, follow_redirects=False)
        self.sleep = sleep
        self.require()

    def require(self):
        self.permission.require(self.budget.now(), "automatic_api", "retain_raw", "retain_derived")

    def close(self):
        self.client.close()

    def fetch(self, kind, arguments, bucket):
        path, params = endpoint(kind, arguments)
        self.require()
        now = self.budget.now()
        cache_id = digest(
            [
                self.budget.account_id,
                self.permission.permission_id,
                self.permission.evidence_sha256,
                path,
                params,
                now.date().isoformat(),
            ]
        )
        saved = None
        if kind == "today":
            with self.budget.engine.connect() as conn:
                saved = conn.execute(select(cache).where(cache.c.id == cache_id)).mappings().first()
            if saved and digest(saved["payload"]) != saved["payload_hash"]:
                raise ValueError("cache_integrity_failure")
        for attempt in range(3):
            self.require()
            try:
                ticket = self.budget.reserve(
                    "health" if kind == "health" else bucket, cost=0 if kind == "health" else 1
                )
            except Deferred as exc:
                wait = (exc.until - self.budget.now()).total_seconds() if exc.until else 999
                if str(exc) != "account_rate_wait" or not 0 <= wait <= 31:
                    raise
                self.sleep(wait)
                ticket = self.budget.reserve(
                    "health" if kind == "health" else bucket, cost=0 if kind == "health" else 1
                )
            headers = {"x-api-key": self.key.get_secret_value(), "Accept-Encoding": "identity"}
            if saved:
                headers["If-None-Match"] = saved["etag"]
            try:
                self.require()
                with self.client.stream(
                    "GET", BASE + "/" + path, params=params, headers=headers, follow_redirects=False
                ) as response:
                    status, received = response.status_code, response.headers
                    raw = read_response(response) if status == 200 else b""
            except (httpx.TransportError, ValueError):
                self.budget.settle(ticket, None, {}, error="transport_or_response_rejected")
                if attempt == 2:
                    raise ValueError("transport_or_response_rejected") from None
                self.sleep(2**attempt)
                continue
            self.budget.settle(
                ticket, status, received, unchanged=status == 304 and saved is not None
            )
            if status in (401, 403):
                raise Deferred("access_denied_account_suspended")
            if status == 429 or 500 <= status < 600:
                delay = retry_seconds(
                    received.get("Retry-After", str(2**attempt)), self.budget.now()
                )
                if delay > 31 * 86400:
                    raise ValueError("invalid_retry_horizon")
                until = self.budget.now() + timedelta(seconds=delay)
                self.budget.defer(until, "provider_backoff")
                if delay > 30 or attempt == 2:
                    raise Deferred("provider_backoff", until)
                self.sleep(delay)
                continue
            if status == 304:
                if saved is None:
                    raise ValueError("304_without_verified_cache")
                self.require()
                return {
                    "body": validate_body(saved["payload"], kind),
                    "unchanged": True,
                    "observed_at": aware(saved["observed_at"]),
                }
            if status != 200:
                raise ValueError("provider_http_rejected")
            body = strict_json(raw)
            self.require()
            if kind == "health":
                if (
                    not isinstance(body, dict)
                    or not isinstance(body.get("key"), dict)
                    or body["key"].get("valid") is not True
                ):
                    raise ValueError("invalid_authenticated_health")
                try:
                    remaining = int(received["x-ratelimit-monthly-remaining"])
                    reset = datetime.fromtimestamp(int(received["x-ratelimit-monthly-reset"]), UTC)
                except (KeyError, ValueError, OverflowError):
                    raise ValueError("missing_health_quota_headers") from None
                self.budget.confirm_reset(remaining, reset)
                return {"quota_confirmed": True}
            validate_body(body, kind)
            observed = self.budget.now()
            etag = received.get("etag")
            candidate = None
            if kind == "today" and etag and len(etag) <= 512 and not any(ord(c) < 32 for c in etag):
                candidate = dict(
                    id=cache_id,
                    etag=etag,
                    payload=body,
                    payload_hash=digest(body),
                    observed_at=observed,
                )
            return {
                "body": body,
                "unchanged": False,
                "observed_at": observed,
                "cache_candidate": candidate,
            }
        raise ValueError("request_retry_exhausted")

    def accept_cache(self, conn, result):
        candidate = result.get("cache_candidate")
        if candidate:
            key = candidate["id"]
            if conn.scalar(select(cache.c.id).where(cache.c.id == key)):
                conn.execute(update(cache).where(cache.c.id == key).values(**candidate))
            else:
                conn.execute(insert(cache).values(**candidate))
