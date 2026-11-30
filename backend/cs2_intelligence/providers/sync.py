"""Bounded page transactions; only fully captured pages advance the cursor."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import insert, select, update

from cs2_intelligence.providers.grid import FeedAdapter, ProviderError
from cs2_intelligence.providers.storage import capture, digest, jobs


def timestamp(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if result.tzinfo is None:
            raise ValueError
        return result
    except (AttributeError, TypeError, ValueError):
        raise ProviderError("invalid_timestamp") from None


def lifecycle(state):
    if type(state.get("started")) is not bool or type(state.get("finished")) is not bool:
        raise ProviderError("invalid_lifecycle")
    if state["finished"] and not state["started"]:
        raise ProviderError("inconsistent_lifecycle")
    return "provider_finished" if state["finished"] else "live" if state["started"] else "scheduled"


def sync_window(
    engine,
    adapter: FeedAdapter,
    start,
    end,
    permission,
    tournaments,
    title_id,
    *,
    max_pages=5,
    refresh_complete=False,
    now=lambda: datetime.now(UTC),
):
    if (
        start.tzinfo is None
        or end.tzinfo is None
        or not timedelta(0) < end - start <= timedelta(days=1)
    ):
        raise ProviderError("pilot_requires_aware_window_up_to_one_day")
    if not 1 <= max_pages <= 5 or not tournaments:
        raise ProviderError("pilot_requires_bounded_pages_and_tournaments")
    if permission.provider != "grid":
        raise ProviderError("wrong_permission_provider")
    # Permission allowed_uses is a set: canonicalize it for stable resume keys.
    job_id = digest(
        [
            "grid",
            start.isoformat(),
            end.isoformat(),
            permission.permission_id,
            permission.evidence_sha256,
            sorted(tournaments),
            title_id,
            "grid-oa-pilot-v1",
        ]
    )
    with engine.begin() as conn:
        job = conn.execute(select(jobs).where(jobs.c.id == job_id)).mappings().first()
        if not job:
            conn.execute(
                insert(jobs).values(
                    id=job_id, provider="grid", complete=False, last_attempt_at=now(), pages=0
                )
            )
            cursor, complete = None, False
        else:
            cursor, complete = job["cursor"], job["complete"]
        if complete and not refresh_complete:
            return {"job_id": job_id, "status": "already_complete", "new_observations": 0}
        if complete:
            cursor = None
        conn.execute(
            update(jobs)
            .where(jobs.c.id == job_id)
            .values(
                complete=False,
                last_attempt_at=now(),
                last_error=None,
            )
        )
    new_count, visited = 0, {cursor}
    try:
        for _ in range(max_pages):
            try:
                permission.require(now(), "automatic_api", "retain_raw", "retain_derived")
            except ValueError:
                raise ProviderError("permission_expired_or_insufficient") from None
            page = adapter.page(start, end, cursor)
            try:
                info, edges = page["pageInfo"], page["edges"]
                more, next_cursor = info["hasNextPage"], info["endCursor"]
                if type(more) is not bool or not isinstance(edges, list) or len(edges) > 2:
                    raise ValueError
                if more and (
                    not isinstance(next_cursor, str) or not next_cursor or next_cursor in visited
                ):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                raise ProviderError("invalid_or_repeated_cursor") from None
            # Capture a page only after every selected series response validates.
            captured = []
            for edge in edges:
                try:
                    series = edge["node"]
                    if (
                        str(series["title"]["id"]) != title_id
                        or series["title"]["nameShortened"].lower() != "cs2"
                    ):
                        raise ProviderError("sport_mismatch")
                    if str(series["tournament"]["id"]) not in tournaments:
                        continue
                    source_id = series["id"]
                    if not isinstance(source_id, str) or not source_id:
                        raise ValueError
                    scheduled = timestamp(series["startTimeScheduled"])
                    if not start <= scheduled <= end:
                        raise ProviderError("out_of_window_record")
                except (KeyError, TypeError, ValueError, AttributeError):
                    raise ProviderError("invalid_central_record") from None
                central_seen = now()
                permission.require(now(), "automatic_api", "retain_raw", "retain_derived")
                state = adapter.state(source_id)
                validate_counters(state)
                state_seen = now()
                state_lifecycle = lifecycle(state)
                updated = timestamp(state["updatedAt"]) if state.get("updatedAt") else None
                if updated and updated > state_seen:
                    raise ProviderError("future_provider_update")
                captured.extend(
                    [
                        (source_id, "central", series, scheduled, central_seen, "scheduled", None),
                        (
                            source_id,
                            "state",
                            state,
                            scheduled,
                            state_seen,
                            state_lifecycle,
                            updated,
                        ),
                    ]
                )
            page_count = 0
            permission.require(now(), "automatic_api", "retain_raw", "retain_derived")
            with engine.begin() as conn:
                for (
                    source_id,
                    stream,
                    payload,
                    scheduled,
                    seen,
                    state_lifecycle,
                    updated,
                ) in captured:
                    page_count += capture(
                        conn,
                        source_id=source_id,
                        stream=stream,
                        payload=payload,
                        scheduled_at=scheduled,
                        observed_at=seen,
                        permission_id=permission.permission_id,
                        version="grid-oa-pilot-v1",
                        lifecycle=state_lifecycle,
                        provider_updated_at=updated,
                    )
                conn.execute(
                    update(jobs)
                    .where(jobs.c.id == job_id)
                    .values(
                        cursor=next_cursor,
                        complete=not more,
                        pages=jobs.c.pages + 1,
                        last_success_at=now(),
                        last_error=None,
                    )
                )
            new_count += page_count
            if not more:
                return {
                    "job_id": job_id,
                    "status": "window_complete",
                    "new_observations": new_count,
                }
            cursor = next_cursor
            visited.add(cursor)
        return {
            "job_id": job_id,
            "status": "partial_resume_required",
            "new_observations": new_count,
        }
    except ProviderError as error:
        with engine.begin() as conn:
            conn.execute(update(jobs).where(jobs.c.id == job_id).values(last_error=str(error)))
        raise


def validate_counters(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"kills", "deaths", "headshots", "killAssistsGiven"} and item is not None:
                if type(item) is not int or item < 0:
                    raise ProviderError("invalid_stat_counter")
            validate_counters(item)
    elif isinstance(value, list):
        for item in value:
            validate_counters(item)
