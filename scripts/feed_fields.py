"""Report actual observed fields without disclosing keys or sporting values."""

import json

from cs2_intelligence.providers.storage import field_paths, observations, source_health
from cs2_intelligence.settings import Settings
from sqlalchemy import create_engine, select

engine = create_engine(Settings().database_url.get_secret_value())
try:
    with engine.connect() as connection:
        report = source_health(connection)
        fields = {}
        rows = connection.execute(
            select(observations.c.stream, observations.c.payload)
            .where(observations.c.provider == "grid")
            .order_by(observations.c.observed_at.desc())
            .limit(1001)
        ).all()
        for row in rows[:1000]:
            fields.setdefault(row.stream, set()).update(field_paths(row.payload))
        report["field_inventory_truncated"] = len(rows) > 1000
        report["actually_observed_fields"] = {key: sorted(value) for key, value in fields.items()}
        print(json.dumps(report, default=str, indent=2))
finally:
    engine.dispose()
