"""Append-only feed revisions. Observed time never gets backdated to match time."""

import hashlib
import json
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    func,
    insert,
    select,
    text,
)

metadata = MetaData()
observations = Table(
    "feed_observations",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("provider", String(32), nullable=False),
    Column("sport", String(32), nullable=False),
    Column("source_id", String(128), nullable=False),
    Column("stream", String(32), nullable=False),
    Column("payload_hash", String(64), nullable=False),
    Column("payload", JSON, nullable=False),
    Column("permission_id", String(128), nullable=False),
    Column("adapter_version", String(64), nullable=False),
    Column("observed_at", DateTime(timezone=True), nullable=False, index=True),
    Column("provider_updated_at", DateTime(timezone=True)),
    Column("scheduled_at", DateTime(timezone=True), nullable=False),
    Column("lifecycle", String(32), nullable=False),
    Column("validation", String(32), nullable=False),
    Column("training_eligible", Boolean, nullable=False),
)
jobs = Table(
    "feed_jobs",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("provider", String(32), nullable=False),
    Column("cursor", String(1024)),
    Column("complete", Boolean, nullable=False, default=False),
    Column("last_success_at", DateTime(timezone=True)),
    Column("last_error", String(64)),
    Column("last_attempt_at", DateTime(timezone=True), nullable=False),
    Column("pages", Integer, nullable=False, default=0),
)
refresh = Table(
    "feed_refresh_requests",
    metadata,
    Column("observation_id", String(64), primary_key=True),
    Column("source_id", String(128), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("status", String(64), nullable=False),
)


def digest(value) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def capture(
    connection,
    *,
    source_id,
    stream,
    payload,
    scheduled_at,
    observed_at,
    permission_id,
    version,
    lifecycle,
    provider_updated_at=None,
    provider="grid",
    sport="cs2",
):
    if sport not in {"cs2", "table_tennis"} or not provider or len(provider) > 32:
        raise ValueError("invalid_source_domain")
    if observed_at.tzinfo is None or scheduled_at.tzinfo is None:
        raise ValueError("naive_observation_timestamp")
    if provider_updated_at is not None and (
        provider_updated_at.tzinfo is None or provider_updated_at > observed_at
    ):
        raise ValueError("future_or_naive_provider_timestamp")
    if connection.dialect.name == "postgresql":
        lock_id = int(digest([provider, sport, stream, source_id])[:15], 16)
        connection.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock_id})
    hashed = digest(payload)
    latest = (
        connection.execute(
            select(observations)
            .where(
                observations.c.provider == provider,
                observations.c.sport == sport,
                observations.c.source_id == source_id,
                observations.c.stream == stream,
            )
            .order_by(observations.c.observed_at.desc())
            .limit(1)
        )
        .mappings()
        .first()
    )
    if latest and (latest["payload_hash"], latest["permission_id"], latest["adapter_version"]) == (
        hashed,
        permission_id,
        version,
    ):
        return False
    if latest:
        previous_time = latest["observed_at"]
        if previous_time.tzinfo is None:
            previous_time = previous_time.replace(tzinfo=UTC)
        if observed_at <= previous_time:
            raise ValueError("non_monotonic_observation")
    key = digest(
        [
            provider,
            sport,
            source_id,
            stream,
            hashed,
            permission_id,
            version,
            latest["id"] if latest else None,
        ]
    )
    connection.execute(
        insert(observations).values(
            id=key,
            provider=provider,
            sport=sport,
            source_id=source_id,
            stream=stream,
            payload_hash=hashed,
            payload=payload,
            permission_id=permission_id,
            adapter_version=version,
            observed_at=observed_at,
            provider_updated_at=provider_updated_at,
            scheduled_at=scheduled_at,
            lifecycle=lifecycle,
            validation="unreconciled",
            training_eligible=False,
        )
    )
    if scheduled_at > observed_at and lifecycle == "scheduled":
        connection.execute(
            insert(refresh).values(
                observation_id=key,
                source_id=source_id,
                created_at=observed_at,
                status="blocked_validation_and_model_qualification",
            )
        )
    return True


def observations_as_of(connection, cutoff, *, limit=10000):
    if cutoff.tzinfo is None or not 1 <= limit <= 10000:
        raise ValueError("invalid_snapshot_bound")
    ranked = (
        select(
            observations,
            func.row_number()
            .over(
                partition_by=[
                    observations.c.provider,
                    observations.c.sport,
                    observations.c.stream,
                    observations.c.source_id,
                ],
                order_by=[observations.c.observed_at.desc(), observations.c.id.desc()],
            )
            .label("rank"),
        )
        .where(observations.c.observed_at < cutoff)
        .subquery()
    )
    rows = (
        connection.execute(
            select(ranked).where(ranked.c.rank == 1).order_by(ranked.c.id).limit(limit + 1)
        )
        .mappings()
        .all()
    )
    if len(rows) > limit:
        raise ValueError("snapshot_limit_exceeded_no_partial_training_dataset")
    return rows


def source_health(connection, now=None, provider="grid", stale_seconds=43200):
    now = now or datetime.now(UTC)
    last = connection.scalar(
        select(func.max(jobs.c.last_success_at)).where(jobs.c.provider == provider)
    )
    if last and last.tzinfo is None:
        last = last.replace(tzinfo=UTC)
    count = connection.scalar(
        select(func.count()).select_from(observations).where(observations.c.provider == provider)
    )
    last_observed = connection.scalar(
        select(func.max(observations.c.observed_at)).where(observations.c.provider == provider)
    )
    source_updated = connection.scalar(
        select(func.max(observations.c.provider_updated_at)).where(
            observations.c.provider == provider
        )
    )
    if last_observed and last_observed.tzinfo is None:
        last_observed = last_observed.replace(tzinfo=UTC)
    latest_job = (
        connection.execute(
            select(jobs)
            .where(jobs.c.provider == provider)
            .order_by(jobs.c.last_attempt_at.desc())
            .limit(1)
        )
        .mappings()
        .first()
    )
    return {
        "provider": provider,
        "observations": count,
        "last_success_at": last,
        "age_seconds": (now - last).total_seconds() if last else None,
        "last_observed_revision_at": last_observed,
        "last_provider_updated_at": source_updated,
        "revision_age_seconds": (now - last_observed).total_seconds() if last_observed else None,
        "last_error": latest_job["last_error"] if latest_job else None,
        "status": "never_retrieved" if count == 0 else "retrieved_unreconciled",
        "stale": last is None or now < last or (now - last).total_seconds() > stale_seconds,
        "freshness_threshold_seconds": stale_seconds,
        "freshness_scope": "polling_health_only_not_event_or_stat_completeness",
        "training_ready": False,
    }


def field_paths(value, prefix=""):
    """Actual observed shape only; null is a present field, not usable statistical coverage."""
    result = set()
    if isinstance(value, dict):
        for name, item in value.items():
            path = prefix + "." + name if prefix else name
            result.add(path + (" (null)" if item is None else ""))
            result.update(field_paths(item, path))
    elif isinstance(value, list):
        for item in value:
            result.update(field_paths(item, prefix + "[]"))
    return result
