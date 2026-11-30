"""One foreground coordinator, persisted checkpoints and bounded missed-run catch-up."""

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import insert, select, text, tuple_, update

from cs2_intelligence.providers.budget import Deferred
from cs2_intelligence.providers.cito import LISTS
from cs2_intelligence.providers.collection_store import accounts, aware, events, queue
from cs2_intelligence.providers.grid import ProviderError
from cs2_intelligence.providers.storage import capture, digest
from cs2_intelligence.providers.sync import timestamp

STREAMS = (
    "upcoming_schedules",
    "match_status",
    "rosters",
    "maps",
    "round_scores",
    "player_statistics",
    "final_results",
    "historical_records",
)


@contextmanager
def worker_lock(engine):
    """Same lock as the legacy GRID CLI; never run two collection entry points together."""
    if engine.dialect.name != "postgresql":
        raise ValueError("production_worker_requires_postgresql")
    with engine.connect() as connection:
        if not connection.scalar(text("SELECT pg_try_advisory_lock(7281142)")):
            raise Deferred("worker_already_running")
        try:
            yield
        finally:
            connection.execute(text("SELECT pg_advisory_unlock(7281142)"))


def enqueue(
    conn,
    *,
    provider,
    sport,
    account,
    kind,
    stream,
    scope,
    arguments,
    bucket,
    priority,
    now,
    interval=21600,
    stop_at=None,
):
    if stream not in STREAMS or sport not in {"cs2", "table_tennis"}:
        raise ValueError("invalid_stream_or_sport")
    identity = digest([provider, sport, account, kind, stream, scope, arguments])
    if not conn.scalar(select(queue.c.id).where(queue.c.id == identity)):
        conn.execute(
            insert(queue).values(
                id=identity,
                provider=provider,
                sport=sport,
                account_id=account,
                kind=kind,
                stream=stream,
                scope=scope,
                arguments=arguments,
                bucket=bucket,
                priority=priority,
                interval_seconds=interval,
                next_due=now,
                cycle_due=now,
                stop_at=stop_at,
                checkpoint={},
                state="pending",
                missed_windows=0,
            )
        )
    return identity


def seed_cito(conn, account, events, now, interval=21600):
    if not 1 <= len(events) <= 10:
        raise ValueError("explicit_professional_events_required")
    for event in sorted(events):
        for kind, stream, bucket, seconds in (
            ("today", "match_status", "baseline", interval),
            ("upcoming", "upcoming_schedules", "detail", 86400),
            ("past", "final_results", "correction", 86400),
        ):
            enqueue(
                conn,
                provider="cito",
                sport="cs2",
                account=account,
                kind=kind,
                stream=stream,
                scope=event,
                arguments={"eventId": event},
                bucket=bucket,
                priority=0,
                now=now,
                interval=seconds,
            )


class CitoWorker:
    def __init__(self, adapter, events, interval=21600):
        self.adapter, self.events, self.interval = adapter, set(events), interval

    def collect(self, job, now):
        checkpoint = dict(job["checkpoint"])
        arguments = dict(job["arguments"])
        if job["kind"] in LISTS and job["kind"] != "live":
            if not checkpoint:
                if job["kind"] == "today":
                    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
                    end = start + timedelta(days=1) - timedelta(microseconds=1)
                elif job["kind"] == "upcoming":
                    start, end = now, now + timedelta(days=3)
                else:
                    start, end = now - timedelta(days=7), now
                checkpoint = {
                    "from": arguments.get("from", start.isoformat()),
                    "to": arguments.get("to", end.isoformat()),
                    "page": 1,
                    "seen": [],
                }
            arguments.update({k: checkpoint[k] for k in ("from", "to", "page")})
            arguments["limit"] = 50
        result = self.adapter.fetch(job["kind"], arguments, job["bucket"])
        body, data = result["body"], result["body"]["data"]
        more = False
        if job["kind"] in LISTS and job["kind"] != "live":
            meta = body.get("meta", {})
            if type(meta.get("hasNext")) is bool:
                more = meta["hasNext"]
            elif type(meta.get("totalPages")) is int and 0 <= meta["totalPages"] <= 20:
                more = checkpoint["page"] < meta["totalPages"]
            else:
                raise ValueError("pagination_metadata_required")
            hashed = digest(data)
            if hashed in checkpoint["seen"]:
                raise ValueError("repeated_page")
            if more and (not data or checkpoint["page"] >= 20):
                raise ValueError("page_limit_or_empty_continuation")
            checkpoint["seen"].append(hashed)
            checkpoint["page"] += 1
        rows = data if job["kind"] in LISTS else [data]
        expected = job["arguments"].get("id")
        if job["kind"] in {"maps", "players"}:
            for record in data:
                if record.get("matchId") != expected:
                    raise ValueError("detail_identity_mismatch")
        elif job["kind"] in {"match", "roster"} and data.get("id") != expected:
            raise ValueError("detail_identity_mismatch")
        elif job["kind"] == "rounds" and data.get("mapId") != expected:
            raise ValueError("detail_identity_mismatch")
        if job["kind"] in LISTS:
            for row in rows:
                if row.get("eventId") not in self.events or row.get("eventId") != job["scope"]:
                    raise ValueError("unapproved_competition")
        return {
            **result,
            "rows": rows,
            "more": more,
            "checkpoint": checkpoint,
            "records_available": bool(data),
        }

    def store(self, conn, job, result, now):
        self.adapter.require()
        changes = 0
        rows = result["rows"]
        if not result["unchanged"]:
            for row in rows:
                source_id = row["id"] if job["kind"] in LISTS else job["scope"]
                scheduled = (
                    timestamp(row["startsAt"])
                    if job["kind"] in LISTS
                    else aware(job["source_scheduled_at"])
                )
                if scheduled is None:
                    raise ValueError("source_schedule_required")
                state = row.get("status") if isinstance(row, dict) else None
                if state is None:
                    state = job["source_lifecycle"]
                life = (
                    "provider_finished"
                    if state in {"completed", "finished"}
                    else "live"
                    if state in {"live", "in_progress"}
                    else "scheduled"
                )
                updated = (
                    timestamp(row["lastSyncedAt"])
                    if isinstance(row, dict) and row.get("lastSyncedAt")
                    else None
                )
                if updated and updated > now:
                    raise ValueError("future_provider_update")
                changes += capture(
                    conn,
                    provider="cito",
                    sport="cs2",
                    source_id=source_id,
                    stream=job["stream"],
                    payload=row,
                    scheduled_at=scheduled,
                    observed_at=result["observed_at"],
                    permission_id=self.adapter.permission.permission_id,
                    version=self.adapter.version,
                    lifecycle=life,
                    provider_updated_at=updated,
                )
        # Watchlist is bounded, persists after list pages disappear, and expires explicitly.
        if job["kind"] in LISTS:
            for row in rows[:5]:
                scheduled = timestamp(row["startsAt"])
                if row.get("status") in {"cancelled", "postponed"}:
                    continue
                stop = now + timedelta(days=7 if row["status"] in {"completed", "finished"} else 14)
                for kind, stream in (
                    ("match", "match_status"),
                    ("maps", "maps"),
                    ("players", "player_statistics"),
                ):
                    enqueue(
                        conn,
                        provider="cito",
                        sport="cs2",
                        account=job["account_id"],
                        kind=kind,
                        stream=stream,
                        scope=row["id"],
                        arguments={"id": row["id"]},
                        bucket="correction"
                        if row["status"] in {"completed", "finished"}
                        else "detail",
                        priority=0,
                        now=now,
                        interval=self.interval,
                        stop_at=stop,
                    )
                # Exact source schedule retained separately from when the job was queued.
                conn.execute(
                    update(queue)
                    .where(
                        queue.c.provider == "cito",
                        queue.c.scope == row["id"],
                        queue.c.account_id == job["account_id"],
                    )
                    .values(source_scheduled_at=scheduled, source_lifecycle=row["status"])
                )
                for identity in (row.get("team1Id"), row.get("team2Id")):
                    if identity:
                        key = enqueue(
                            conn,
                            provider="cito",
                            sport="cs2",
                            account=job["account_id"],
                            kind="roster",
                            stream="rosters",
                            scope=identity,
                            arguments={"id": identity},
                            bucket="detail",
                            priority=0,
                            now=now,
                            interval=self.interval,
                            stop_at=stop,
                        )
                        conn.execute(
                            update(queue)
                            .where(queue.c.id == key)
                            .values(source_scheduled_at=scheduled, source_lifecycle=row["status"])
                        )
        if job["kind"] == "maps" and isinstance(result["body"]["data"], list):
            for row in result["body"]["data"][:9]:
                if isinstance(row.get("id"), str):
                    key = enqueue(
                        conn,
                        provider="cito",
                        sport="cs2",
                        account=job["account_id"],
                        kind="rounds",
                        stream="round_scores",
                        scope=row["id"],
                        arguments={"id": row["id"]},
                        bucket="detail",
                        priority=1,
                        now=now,
                        interval=self.interval,
                        stop_at=now + timedelta(days=7),
                    )
                    conn.execute(
                        update(queue)
                        .where(queue.c.id == key)
                        .values(
                            source_scheduled_at=job["source_scheduled_at"],
                            source_lifecycle=job["source_lifecycle"],
                        )
                    )
        self.adapter.accept_cache(conn, result)
        return changes


def step(engine, handlers, *, now=None, max_jobs=8):
    """Caller holds worker_lock for the whole invocation (including HTTP and commits)."""
    now = now or (lambda: datetime.now(UTC))
    if not 1 <= max_jobs <= 20:
        raise ValueError("bounded_job_count_required")
    current = now()
    if not handlers:
        return []
    if current.tzinfo is None:
        raise ValueError("aware_clock_required")
    with engine.begin() as conn:
        # Exclusive advisory lock means any surviving running job belongs to a crashed run.
        conn.execute(update(queue).where(queue.c.state == "running").values(state="pending"))
        due = (
            conn.execute(
                select(queue)
                .where(
                    queue.c.state == "pending",
                    queue.c.next_due <= current,
                    tuple_(queue.c.provider, queue.c.sport).in_(list(handlers)),
                )
                .order_by(queue.c.priority, queue.c.next_due, queue.c.id)
                .limit(max_jobs)
            )
            .mappings()
            .all()
        )
    outcomes = []
    for job in due:
        handler = handlers.get((job["provider"], job["sport"]))
        if handler is None:
            outcomes.append({"job": job["id"], "status": "provider_not_configured"})
            continue
        at = now()
        if job["last_attempt"] and at < aware(job["last_attempt"]):
            raise Deferred("clock_moved_backwards")
        if job["stop_at"] and at >= aware(job["stop_at"]):
            with engine.begin() as conn:
                conn.execute(
                    update(queue)
                    .where(queue.c.id == job["id"])
                    .values(state="expired", error="watch_window_expired_review_required")
                )
                conn.execute(
                    insert(events).values(
                        id=uuid4().hex,
                        job_id=job["id"],
                        occurred_at=at,
                        outcome="expired",
                        reason="watch_window_expired_review_required",
                    )
                )
            continue
        with engine.begin() as conn:
            conn.execute(
                update(queue)
                .where(queue.c.id == job["id"])
                .values(state="running", last_attempt=at)
            )
        try:
            result = handler.collect(job, at)
            with engine.begin() as conn:
                changed = handler.store(conn, job, result, now())
                complete = not result["more"]
                interval = timedelta(seconds=job["interval_seconds"])
                missed = max(0, int((at - aware(job["cycle_due"])) / interval)) if complete else 0
                values = dict(
                    state="complete"
                    if complete and job["stream"] == "historical_records"
                    else "pending",
                    checkpoint={} if complete else result["checkpoint"],
                    next_due=at + interval if complete else at + timedelta(minutes=1),
                    error="watchlist_selection_limited"
                    if len(result["rows"]) > 5 and job["kind"] in LISTS
                    else None,
                )
                if complete:
                    values.update(
                        last_success=now(),
                        cycle_due=at + interval,
                        missed_windows=job["missed_windows"] + missed,
                    )
                if (
                    result.get("records_available", bool(result["rows"]))
                    and not result["unchanged"]
                ):
                    values["last_record"] = result["observed_at"]
                if changed:
                    values["last_change"] = result["observed_at"]
                conn.execute(update(queue).where(queue.c.id == job["id"]).values(**values))
                conn.execute(
                    insert(events).values(
                        id=uuid4().hex,
                        job_id=job["id"],
                        occurred_at=now(),
                        outcome="complete" if complete else "checkpointed",
                        reason=values["error"],
                    )
                )
            outcomes.append(
                {
                    "job": job["id"],
                    "status": "complete" if complete else "checkpointed",
                    "new_revisions": changed,
                }
            )
        except (ValueError, KeyError, TypeError, ProviderError) as exc:
            # Never store arbitrary provider exception bodies; codes here are local constants.
            code = str(exc) if isinstance(exc, Deferred) else "response_or_integrity_rejected"
            access_denied = isinstance(exc, ProviderError) and str(exc) == "access_denied"
            if access_denied:
                code = "access_denied_review_required"
            until = exc.until if isinstance(exc, Deferred) else None
            with engine.begin() as conn:
                conn.execute(
                    update(queue)
                    .where(queue.c.id == job["id"])
                    .values(
                        state="paused" if access_denied else "pending",
                        error=code,
                        next_due=until or at + timedelta(hours=6),
                    )
                )
                conn.execute(
                    insert(events).values(
                        id=uuid4().hex,
                        job_id=job["id"],
                        occurred_at=now(),
                        outcome="deferred",
                        reason=code,
                    )
                )
            outcomes.append({"job": job["id"], "status": "deferred", "reason": code})
    return outcomes


class GridWorker:
    """Bridge to the original GRID page transactions; no competing polling loop."""

    def __init__(self, engine, adapter, permission, events, title_id):
        self.engine, self.adapter, self.permission = engine, adapter, permission
        self.events, self.title_id = events, title_id

    def collect(self, job, now):
        from cs2_intelligence.providers.sync import sync_window

        checkpoint = job["checkpoint"] or {
            "start": (now - timedelta(hours=18)).isoformat(),
            "end": (now + timedelta(hours=6)).isoformat(),
        }
        result = sync_window(
            self.engine,
            self.adapter,
            timestamp(checkpoint["start"]),
            timestamp(checkpoint["end"]),
            self.permission,
            self.events,
            self.title_id,
            max_pages=1,
        )
        return {
            "rows": [],
            "records_available": False,
            "unchanged": False,
            "observed_at": now,
            "checkpoint": checkpoint,
            "more": result["status"] == "partial_resume_required",
            "changes": result["new_observations"],
        }

    def store(self, conn, job, result, now):
        return result["changes"]


def diagnostics(conn, now=None, stale_seconds=43200):
    now = now or datetime.now(UTC)
    rows = (
        conn.execute(
            select(queue).order_by(queue.c.provider, queue.c.stream, queue.c.id).limit(101)
        )
        .mappings()
        .all()
    )
    details = []
    for row in rows[:100]:
        success = aware(row["last_success"])
        details.append(
            {
                "id": row["id"],
                "provider": row["provider"],
                "sport": row["sport"],
                "stream": row["stream"],
                "scope": row["scope"],
                "state": row["state"],
                "next_due": row["next_due"],
                "last_successful_check": success,
                "last_record_received": row["last_record"],
                "last_changed": row["last_change"],
                "stale": success is None
                or now < success
                or (now - success).total_seconds() > stale_seconds,
                "warning_after_seconds": stale_seconds,
                "missed_windows": row["missed_windows"],
                "error": row["error"],
                "checkpoint_pending": bool(row["checkpoint"]),
                "training_ready": False,
            }
        )
    budgets = (
        conn.execute(
            select(
                accounts.c.id,
                accounts.c.provider,
                accounts.c.remaining,
                accounts.c.reset_at,
                accounts.c.allocations,
                accounts.c.used,
                accounts.c.not_before,
                accounts.c.suspended,
                accounts.c.reason,
            ).limit(100)
        )
        .mappings()
        .all()
    )
    covered = {r["stream"] for r in rows}
    return {
        "streams": details,
        "unconfigured_streams": sorted(set(STREAMS) - covered),
        "truncated": len(rows) > 100,
        "budgets": [dict(r) for r in budgets],
        "freshness_scope": "successful_endpoint_checks_not_verified_official_statistics",
    }
