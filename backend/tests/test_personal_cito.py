"""Synthetic-only tests for the personal-account pilot and local key handling."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from cs2_intelligence.local_secret import save_cito_key
from cs2_intelligence.providers.personal_pilot import PersonalPilot
from pydantic import SecretStr


def setup_module_under_test():
    path = Path(__file__).parents[2] / "scripts/configure_cito_key.py"
    spec = importlib.util.spec_from_file_location("private_setup_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("returncode", [0, 1])
def test_acl_guard_uses_native_access_rules_without_failing_security_module(
    monkeypatch, returncode
):
    module = setup_module_under_test()

    def check(arguments, **kwargs):
        command = arguments[-1]
        assert "Get-Acl" not in command and "Import-Module" not in command
        assert "GetAccessControl" in command and "GetAccessRules" in command
        assert "-ne $ownerSid" in command
        assert "-NonInteractive" in arguments and kwargs["capture_output"] is True
        return SimpleNamespace(returncode=returncode)

    monkeypatch.setattr(module.subprocess, "run", check)
    if returncode:
        with pytest.raises(ValueError, match="owner_only_acl_check_failed"):
            module.check_private_acl()
    else:
        assert len(module.check_private_acl()) == 2


def test_key_save_preserves_other_settings_and_disables_collection(tmp_path, capsys):
    env = tmp_path / ".env"
    private = tmp_path / ".secrets"
    private.mkdir()
    env.write_bytes(b"CS2_API_TOKEN=existing\r\nCS2_GRID_ENABLED=false\r\nCS2_CITO_API_KEY=old\r\n")
    save_cito_key(env, private, "synthetic-personal-key-value")
    value = env.read_bytes()
    assert value.startswith(b"CS2_API_TOKEN=existing\r\nCS2_GRID_ENABLED=false\r\n")
    assert value.count(b"CS2_CITO_API_KEY=") == 1
    assert b"CS2_CITO_ENABLED=false" in value
    assert not list(private.iterdir())
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("key", ["short", "pk_demo_" + "x" * 30, "key\nOTHER=value", "x" * 513])
def test_invalid_key_never_changes_env(tmp_path, key):
    env = tmp_path / ".env"
    env.write_text("untouched")
    with pytest.raises(ValueError, match="personal_key_format_invalid"):
        save_cito_key(env, tmp_path, key)
    assert env.read_text() == "untouched"


def health_body():
    return {
        "key": {"valid": True},
        "tier": "FREE",
        "email": "private@example.invalid",
        "rateLimit": {"monthly": {"limit": 500, "remaining": 490}, "perMinute": {"published": 10}},
    }


def test_health_makes_one_request_and_redacts_unrelated_account_data(tmp_path):
    calls = []

    def handle(request):
        calls.append(request)
        assert str(request.url) == "https://api.citoapi.com/api/v1/health"
        assert request.headers["x-api-key"] == "synthetic-personal-key-value"
        return httpx.Response(200, json=health_body())

    ledger = tmp_path / "pilot.json"
    pilot = PersonalPilot(
        SecretStr("synthetic-personal-key-value"),
        ledger,
        httpx.Client(transport=httpx.MockTransport(handle)),
    )
    result = pilot.health()
    assert result["authenticated"] and result["monthly_remaining"] == 490
    assert result["cs2_endpoint_permissions"] == "not_tested"
    state = json.loads(ledger.read_text())
    assert state["data_attempts"] == [] and state["data_approved"] is False
    assert "private@example" not in ledger.read_text()
    assert "synthetic-personal-key-value" not in ledger.read_text()
    with pytest.raises(ValueError, match="already_attempted"):
        pilot.health()
    assert len(calls) == 1


@pytest.mark.parametrize("status", [301, 401, 403, 429, 500])
def test_health_errors_count_as_attempts_without_retry(tmp_path, status):
    calls = []

    def handle(request):
        calls.append(request)
        return httpx.Response(
            status,
            headers={"Location": "https://evil.invalid"},
            text="synthetic-personal-key-value",
        )

    pilot = PersonalPilot(
        SecretStr("synthetic-personal-key-value"),
        tmp_path / "pilot.json",
        httpx.Client(transport=httpx.MockTransport(handle)),
    )
    with pytest.raises(ValueError, match="health_verification_failed_no_retry"):
        pilot.health()
    assert len(calls) == 1
    with pytest.raises(ValueError, match="already_attempted"):
        pilot.health()
    assert len(calls) == 1


def test_secret_echo_never_persists(tmp_path):
    body = health_body() | {"unexpected": "synthetic-personal-key-value"}
    ledger = tmp_path / "pilot.json"
    pilot = PersonalPilot(
        SecretStr("synthetic-personal-key-value"),
        ledger,
        httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, json=body))),
    )
    with pytest.raises(ValueError, match="health_verification_failed_no_retry"):
        pilot.health()
    assert "synthetic-personal-key-value" not in ledger.read_text()


def test_pilot_lock_blocks_concurrent_request(tmp_path):
    pilot = PersonalPilot(
        SecretStr("synthetic-personal-key-value"),
        tmp_path / "pilot.json",
        httpx.Client(transport=httpx.MockTransport(lambda _: pytest.fail("unexpected request"))),
    )
    with pilot.locked_state():
        with pytest.raises(FileExistsError):
            pilot.health()
