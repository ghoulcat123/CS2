"""One authorized account health check, with no production DB or data requests."""

import argparse
import json

from cs2_intelligence.providers.personal_pilot import PersonalPilot
from cs2_intelligence.providers.safety import safe_path
from cs2_intelligence.settings import ROOT
from dotenv import dotenv_values
from pydantic import SecretStr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["health"])
    parser.parse_args()
    config = dotenv_values(safe_path(ROOT / ".env", max_bytes=65536))
    if (config.get("CS2_CITO_ENABLED") or "false").lower() != "false":
        raise ValueError("automatic_collection_must_remain_disabled")
    key = SecretStr(config.get("CS2_CITO_API_KEY") or "")
    pilot = PersonalPilot(key, ROOT / ".secrets/personal-cito-pilot.json")
    try:
        print(json.dumps(pilot.health(), indent=2))
    finally:
        pilot.close()


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt):
        raise SystemExit(
            "Personal-account check stopped. No automatic retry or CS2 data request was made. "
            "Inspect sanitized pilot status; no credential or response body is displayed."
        ) from None
