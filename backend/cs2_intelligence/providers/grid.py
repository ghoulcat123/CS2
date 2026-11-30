"""GRID OA pilot using documented queries and entitled schema discovery."""

import json
import random
import time
from datetime import datetime
from typing import Protocol

import httpx
from pydantic import SecretStr

from cs2_intelligence.providers.safety import read_response, retry_seconds, strict_json


class ProviderError(Exception):
    """Only fixed error codes escape the transport; bodies/keys are not logged."""


class FeedAdapter(Protocol):
    def page(self, start: datetime, end: datetime, cursor: str | None) -> dict: ...
    def state(self, series_id: str) -> dict: ...


TYPE_REF = "kind name ofType { kind name ofType { kind name ofType { kind name } } }"
SCHEMA_QUERY = (
    "{ __schema { queryType { name } types { name kind fields { name "
    "args { name defaultValue type { " + TYPE_REF + " } } type { " + TYPE_REF + " } } } } }"
)
STATE_FIELDS = {
    "startedAt": None,
    "updatedAt": None,
    "started": None,
    "finished": None,
    "teams": {
        "id": None,
        "name": None,
        "won": None,
        "score": None,
        "kills": None,
        "deaths": None,
        "players": {
            "id": None,
            "name": None,
            "kills": None,
            "deaths": None,
            "headshots": None,
            "killAssistsGiven": None,
        },
    },
    "games": {
        "sequenceNumber": None,
        "started": None,
        "finished": None,
        "map": {"name": None},
        "teams": {
            "id": None,
            "score": None,
            "kills": None,
            "deaths": None,
            "players": {
                "id": None,
                "kills": None,
                "deaths": None,
                "headshots": None,
                "killAssistsGiven": None,
            },
        },
        "segments": {
            "sequenceNumber": None,
            "type": None,
            "started": None,
            "finished": None,
            "teams": {"id": None, "side": None, "won": None, "kills": None},
        },
    },
}


def named_type(ref: dict) -> str:
    while ref.get("ofType"):
        ref = ref["ofType"]
    return ref["name"]


def select_fields(schema: dict, type_name: str, desired: dict) -> str:
    """Never request unsupported fields or fields requiring unsupplied arguments."""
    types = {item["name"]: item for item in schema["types"]}
    available = {f["name"]: f for f in types[type_name].get("fields") or []}
    selected = []
    for name, children in desired.items():
        field = available.get(name)
        if field is None or any(
            a["type"]["kind"] == "NON_NULL" and a.get("defaultValue") is None
            for a in field.get("args", [])
        ):
            continue
        if children is None:
            target = types.get(named_type(field["type"]), {})
            if target.get("kind") in {"SCALAR", "ENUM"}:
                selected.append(name)
        else:
            nested = select_fields(schema, named_type(field["type"]), children)
            if nested:
                selected.append(name + " { " + nested + " }")
    return " ".join(selected)


class GridAdapter:
    provider = "grid"
    sport = "cs2"
    version = "grid-oa-pilot-v1"

    def __init__(
        self, key: SecretStr, title_id: str, client=None, sleep=time.sleep, authorize=None
    ):
        if not key.get_secret_value().strip() or not title_id.strip():
            raise ProviderError("missing_configuration")
        self.key, self.title_id = key, title_id
        self.client = client or httpx.Client(timeout=30, follow_redirects=False, trust_env=False)
        self.sleep = sleep
        self.state_selection = None
        self.authorize = authorize

    def close(self):
        self.client.close()

    def query(self, stream: str, query: str) -> dict:
        path = {"central": "central-data/graphql", "state": "live-data-feed/series-state/graphql"}
        for attempt in range(3):
            # Conservative OA pilot: below Central, total State, and per-series State limits.
            self.sleep(11)
            if self.authorize:
                self.authorize()
            try:
                with self.client.stream(
                    "POST",
                    "https://api-op.grid.gg/" + path[stream],
                    headers={
                        "x-api-key": self.key.get_secret_value(),
                        "Accept-Encoding": "identity",
                    },
                    json={"query": query},
                    follow_redirects=False,
                ) as response:
                    raw = read_response(response) if response.status_code == 200 else b""
            except ValueError as exc:
                raise ProviderError(str(exc)) from None
            except httpx.TransportError:
                if attempt == 2:
                    raise ProviderError("transport_failed") from None
                self.sleep(2**attempt + random.random())
                continue
            if response.status_code in (401, 403):
                raise ProviderError("access_denied")
            if response.status_code == 429 or 500 <= response.status_code <= 599:
                delay = 2**attempt + random.random()
                if "Retry-After" in response.headers:
                    retry = response.headers["Retry-After"]
                    try:
                        delay = max(delay, retry_seconds(retry))
                    except ValueError:
                        raise ProviderError("invalid_retry_after") from None
                if delay > 60 or attempt == 2:
                    raise ProviderError("retry_deferred")
                self.sleep(max(0, delay))
                continue
            if response.status_code != 200:
                raise ProviderError("http_failed")
            try:
                body = strict_json(raw)
            except ValueError:
                raise ProviderError("invalid_json") from None
            if (
                not isinstance(body, dict)
                or body.get("errors")
                or not isinstance(body.get("data"), dict)
            ):
                raise ProviderError("graphql_failed_or_partial")
            return body["data"]
        raise ProviderError("retry_exhausted")

    def page(self, start: datetime, end: datetime, cursor: str | None) -> dict:
        q = (
            "{ allSeries(first: 2, after: " + json.dumps(cursor) + ", orderBy: StartTimeScheduled, "
            "filter: {titleId: "
            + json.dumps(self.title_id)
            + ", startTimeScheduled: {gte: "
            + json.dumps(start.isoformat())
            + ", lte: "
            + json.dumps(end.isoformat())
            + "}}) { "
            "edges { node { id startTimeScheduled title { id nameShortened } "
            "teams { baseInfo { id name } } tournament { id name } } } "
            "pageInfo { endCursor hasNextPage } } }"
        )
        data = self.query("central", q).get("allSeries")
        if not isinstance(data, dict):
            raise ProviderError("invalid_series_page")
        return data

    def state(self, series_id: str) -> dict:
        if self.state_selection is None:
            try:
                schema = self.query("state", SCHEMA_QUERY)["__schema"]
                root = next(t for t in schema["types"] if t["name"] == schema["queryType"]["name"])
                field = next(f for f in root["fields"] if f["name"] == "seriesState")
                self.state_selection = select_fields(
                    schema, named_type(field["type"]), STATE_FIELDS
                )
                if not {"started", "finished"}.issubset(self.state_selection.split()):
                    raise ProviderError("missing_lifecycle_fields")
            except (KeyError, TypeError, StopIteration):
                raise ProviderError("schema_unavailable") from None
        data = self.query(
            "state",
            "{ seriesState(id: " + json.dumps(series_id) + ") { " + self.state_selection + " } }",
        ).get("seriesState")
        if not isinstance(data, dict):
            raise ProviderError("state_unavailable")
        return data
