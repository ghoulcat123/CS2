"""Persistent coordinator state. Evidence stays in the existing append-only store."""

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
)

from cs2_intelligence.providers.storage import metadata

accounts = Table(
    "collection_accounts",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("provider", String(32), nullable=False),
    Column("capacity", Integer, nullable=False),
    Column("remaining", Integer, nullable=False),
    Column("reset_at", DateTime(timezone=True), nullable=False),
    Column("allocations", JSON, nullable=False),
    Column("used", JSON, nullable=False),
    Column("last_clock", DateTime(timezone=True), nullable=False),
    Column("not_before", DateTime(timezone=True), nullable=False),
    Column("suspended", Boolean, nullable=False, default=False),
    Column("reason", String(64)),
    CheckConstraint("remaining >= 0 AND remaining <= capacity AND capacity > 0"),
)
requests = Table(
    "collection_requests",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("account_id", String(64), ForeignKey("collection_accounts.id"), nullable=False),
    Column("bucket", String(32), nullable=False),
    Column("reserved_at", DateTime(timezone=True), nullable=False),
    Column("cost", Integer, nullable=False),
    Column("settled", Boolean, nullable=False, default=False),
    Column("http_status", Integer),
    Column("error", String(64)),
    CheckConstraint("cost >= 0"),
)
queue = Table(
    "collection_queue",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("provider", String(32), nullable=False),
    Column("sport", String(32), nullable=False),
    Column("account_id", String(64), nullable=False),
    Column("stream", String(32), nullable=False),
    Column("scope", String(128), nullable=False),
    Column("kind", String(32), nullable=False),
    Column("arguments", JSON, nullable=False),
    Column("bucket", String(32), nullable=False),
    Column("priority", Integer, nullable=False),
    Column("interval_seconds", Integer, nullable=False),
    Column("next_due", DateTime(timezone=True), nullable=False, index=True),
    Column("cycle_due", DateTime(timezone=True), nullable=False),
    Column("source_scheduled_at", DateTime(timezone=True)),
    Column("source_lifecycle", String(32)),
    Column("stop_at", DateTime(timezone=True)),
    Column("checkpoint", JSON, nullable=False),
    Column("state", String(32), nullable=False),
    Column("last_attempt", DateTime(timezone=True)),
    Column("last_success", DateTime(timezone=True)),
    Column("last_record", DateTime(timezone=True)),
    Column("last_change", DateTime(timezone=True)),
    Column("missed_windows", Integer, nullable=False, default=0),
    Column("error", String(64)),
    CheckConstraint("interval_seconds >= 60 AND priority >= 0 AND missed_windows >= 0"),
)
cache = Table(
    "collection_cache",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("etag", String(512), nullable=False),
    Column("payload", JSON, nullable=False),
    Column("payload_hash", String(64), nullable=False),
    Column("observed_at", DateTime(timezone=True), nullable=False),
)
events = Table(
    "collection_events",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("job_id", String(64), ForeignKey("collection_queue.id"), nullable=False),
    Column("occurred_at", DateTime(timezone=True), nullable=False, index=True),
    Column("outcome", String(32), nullable=False),
    Column("reason", String(64)),
)


def aware(value):
    # SQLite test backend loses tzinfo; PostgreSQL production retains timestamptz.
    from datetime import UTC

    return value.replace(tzinfo=UTC) if value is not None and value.tzinfo is None else value
