"""Add feed staging only; no destructive downgrade or historical promotion."""

from alembic import op

revision = "0001_feeds"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Frozen schema snapshot; do not import evolving application metadata here.
    op.execute("""
    CREATE TABLE feed_observations (
        id varchar(64) PRIMARY KEY, provider varchar(32) NOT NULL, sport varchar(32) NOT NULL,
        source_id varchar(128) NOT NULL, stream varchar(32) NOT NULL,
        payload_hash varchar(64) NOT NULL, payload json NOT NULL,
        permission_id varchar(128) NOT NULL, adapter_version varchar(64) NOT NULL,
        observed_at timestamptz NOT NULL, provider_updated_at timestamptz,
        scheduled_at timestamptz NOT NULL, lifecycle varchar(32) NOT NULL,
        validation varchar(32) NOT NULL, training_eligible boolean NOT NULL,
        CHECK (NOT training_eligible), CHECK (validation = 'unreconciled'),
        CHECK (lifecycle IN ('scheduled', 'live', 'provider_finished'))
    )
    """)
    op.execute("CREATE INDEX ix_feed_observations_observed_at ON feed_observations(observed_at)")
    op.execute(
        "CREATE INDEX ix_feed_source ON feed_observations(provider,stream,source_id,observed_at)"
    )
    op.execute("""
    CREATE TABLE feed_jobs (
        id varchar(64) PRIMARY KEY, provider varchar(32) NOT NULL, cursor varchar(1024),
        complete boolean NOT NULL, last_success_at timestamptz, last_error varchar(64),
        last_attempt_at timestamptz NOT NULL, pages integer NOT NULL
    )
    """)
    op.execute("""
    CREATE TABLE feed_refresh_requests (
        observation_id varchar(64) PRIMARY KEY REFERENCES feed_observations(id),
        source_id varchar(128) NOT NULL, created_at timestamptz NOT NULL,
        status varchar(64) NOT NULL
    )
    """)
    op.execute("GRANT SELECT, INSERT ON feed_observations, feed_refresh_requests TO cs2_app")
    op.execute("GRANT SELECT, INSERT, UPDATE ON feed_jobs TO cs2_app")


def downgrade():
    raise RuntimeError("Destructive downgrade requires a separately reviewed recovery plan")
