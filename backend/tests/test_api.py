import pytest
from cs2_intelligence.api import create_app
from cs2_intelligence.settings import Settings
from fastapi.testclient import TestClient
from pydantic import ValidationError

# Synthetic authentication and unreachable DB fixtures; never training records.
TOKEN = "test-only-" + "x" * 40


@pytest.fixture
def client():
    settings = Settings(
        _env_file=None,
        api_token=TOKEN,
        database_url="postgresql+psycopg://fixture:fixture@127.0.0.1:1/fixture",
    )
    with TestClient(create_app(settings), base_url="http://127.0.0.1") as client:
        yield client


def test_liveness_does_not_claim_model_readiness(client):
    assert client.get("/health/live").json() == {"status": "ok", "scope": "process_only"}


@pytest.mark.parametrize(
    "path",
    [
        "/v1/system",
        "/v1/settings/defaults",
        "/health/ready",
        "/openapi.json",
    ],
)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
def test_private_routes_require_token(client, path, headers):
    response = client.get(path, headers=headers)
    assert response.status_code == 401
    assert TOKEN not in response.text


def test_unavailable_data_is_explicit(client):
    result = client.get("/v1/system", headers={"Authorization": f"Bearer {TOKEN}"}).json()
    assert result["qualified_models"] == 0
    assert result["predictions_available"] is False
    assert result["data_sources"] == "not_configured"


def test_defaults_do_not_assert_contest_eligibility(client):
    result = client.get(
        "/v1/settings/defaults", headers={"Authorization": f"Bearer {TOKEN}"}
    ).json()
    assert (result["entry_size"], result["risk_preference"]) == (3, 35)
    assert result["paper_mode"] is True
    assert result["real_money_submission"] is False
    assert result["eligible_leg_counts"] == []
    assert result["requested_leg_range"] == [2, 3, 4, 5, 6]
    assert result["sport_filters"] == ["cs2", "table_tennis"]


def test_database_failure_is_redacted(client):
    response = client.get("/health/ready", headers={"Authorization": f"Bearer {TOKEN}"})
    assert response.status_code == 503
    assert response.json() == {"error": {"message": "Database unavailable"}}


def test_weak_configuration_fails_closed():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, api_token="short", database_url="unused")


def test_schema_is_available_to_owner(client):
    response = client.get("/openapi.json", headers={"Authorization": f"Bearer {TOKEN}"})
    assert response.status_code == 200
    assert "/v1/system" in response.json()["paths"]
