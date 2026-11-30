"""Add persistent collection state without altering existing evidence."""

from alembic import op

revision = "0002_collection"
down_revision = "0001_feeds"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
CREATE TABLE collection_accounts (
	id VARCHAR(64) NOT NULL,
	provider VARCHAR(32) NOT NULL,
	capacity INTEGER NOT NULL,
	remaining INTEGER NOT NULL,
	reset_at TIMESTAMP WITH TIME ZONE NOT NULL,
	allocations JSON NOT NULL,
	used JSON NOT NULL,
	last_clock TIMESTAMP WITH TIME ZONE NOT NULL,
	not_before TIMESTAMP WITH TIME ZONE NOT NULL,
	suspended BOOLEAN NOT NULL,
	reason VARCHAR(64),
	PRIMARY KEY (id),
	CHECK (remaining >= 0 AND remaining <= capacity AND capacity > 0)
)

""")
    op.execute("GRANT SELECT, INSERT, UPDATE ON collection_accounts TO cs2_app")
    op.execute("""
CREATE TABLE collection_requests (
	id VARCHAR(64) NOT NULL,
	account_id VARCHAR(64) NOT NULL,
	bucket VARCHAR(32) NOT NULL,
	reserved_at TIMESTAMP WITH TIME ZONE NOT NULL,
	cost INTEGER NOT NULL,
	settled BOOLEAN NOT NULL,
	http_status INTEGER,
	error VARCHAR(64),
	PRIMARY KEY (id),
	CHECK (cost >= 0),
	FOREIGN KEY(account_id) REFERENCES collection_accounts (id)
)

""")
    op.execute("GRANT SELECT, INSERT, UPDATE ON collection_requests TO cs2_app")
    op.execute("""
CREATE TABLE collection_queue (
	id VARCHAR(64) NOT NULL,
	provider VARCHAR(32) NOT NULL,
	sport VARCHAR(32) NOT NULL,
	account_id VARCHAR(64) NOT NULL,
	stream VARCHAR(32) NOT NULL,
	scope VARCHAR(128) NOT NULL,
	kind VARCHAR(32) NOT NULL,
	arguments JSON NOT NULL,
	bucket VARCHAR(32) NOT NULL,
	priority INTEGER NOT NULL,
	interval_seconds INTEGER NOT NULL,
	next_due TIMESTAMP WITH TIME ZONE NOT NULL,
	cycle_due TIMESTAMP WITH TIME ZONE NOT NULL,
	source_scheduled_at TIMESTAMP WITH TIME ZONE,
	source_lifecycle VARCHAR(32),
	stop_at TIMESTAMP WITH TIME ZONE,
	checkpoint JSON NOT NULL,
	state VARCHAR(32) NOT NULL,
	last_attempt TIMESTAMP WITH TIME ZONE,
	last_success TIMESTAMP WITH TIME ZONE,
	last_record TIMESTAMP WITH TIME ZONE,
	last_change TIMESTAMP WITH TIME ZONE,
	missed_windows INTEGER NOT NULL,
	error VARCHAR(64),
	PRIMARY KEY (id),
	CHECK (interval_seconds >= 60 AND priority >= 0 AND missed_windows >= 0)
)

""")
    op.execute("CREATE INDEX ix_collection_queue_next_due ON collection_queue (next_due)")
    op.execute("GRANT SELECT, INSERT, UPDATE ON collection_queue TO cs2_app")
    op.execute("""
CREATE TABLE collection_cache (
	id VARCHAR(64) NOT NULL,
	etag VARCHAR(512) NOT NULL,
	payload JSON NOT NULL,
	payload_hash VARCHAR(64) NOT NULL,
	observed_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id)
)

""")
    op.execute("GRANT SELECT, INSERT, UPDATE ON collection_cache TO cs2_app")
    op.execute("""
CREATE TABLE collection_events (
    id VARCHAR(64) PRIMARY KEY,
    job_id VARCHAR(64) NOT NULL REFERENCES collection_queue(id),
    occurred_at TIMESTAMP WITH TIME ZONE NOT NULL,
    outcome VARCHAR(32) NOT NULL,
    reason VARCHAR(64)
)
""")
    op.execute("CREATE INDEX ix_collection_events_occurred_at ON collection_events (occurred_at)")
    op.execute("GRANT SELECT, INSERT ON collection_events TO cs2_app")
    op.execute(
        "CREATE UNIQUE INDEX ix_feed_domain_time ON "
        "feed_observations(provider,sport,stream,source_id,observed_at)"
    )


def downgrade():
    raise RuntimeError("Destructive downgrade requires a separately reviewed recovery plan")
