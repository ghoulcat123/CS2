"""Read-only checks against the already-running local API; never log secrets."""

import argparse

import httpx
from cs2_intelligence.settings import Settings
from sqlalchemy import create_engine, inspect


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database-down", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    headers = {"Authorization": "Bearer " + settings.api_token.get_secret_value()}
    with httpx.Client(base_url="http://127.0.0.1:8765", trust_env=False, timeout=10) as client:
        assert client.get("/health/live").json() == {"status": "ok", "scope": "process_only"}
        for path in ("/health/ready", "/v1/system", "/v1/settings/defaults", "/openapi.json"):
            assert client.get(path).status_code == 401
            assert client.get(path, headers={"Authorization": "Bearer wrong"}).status_code == 401
        ready = client.get("/health/ready", headers=headers)
        if args.database_down:
            assert ready.status_code == 503
            assert ready.json() == {"error": {"message": "Database unavailable"}}
        else:
            assert ready.status_code == 200
            engine = create_engine(settings.database_url.get_secret_value())
            print("Application tables:", inspect(engine).get_table_names(schema="public"))
            engine.dispose()
        assert client.get("/openapi.json", headers=headers).status_code == 200
    print("PASS: real HTTP authentication, liveness, schema, and expected readiness state")


if __name__ == "__main__":
    main()
