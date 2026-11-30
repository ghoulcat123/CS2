"""Read-only remote sample evaluation; writes only a new local quarantine directory."""

import argparse
from pathlib import Path
from uuid import uuid4

import httpx
from cs2_intelligence.providers.free_samples import SampleReader
from cs2_intelligence.providers.safety import safe_path
from cs2_intelligence.sports.contracts import PermissionRecord


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=["esportsodds_sample", "tt_elo_sample"])
    parser.add_argument("--permission", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "datasets" / "quarantine" / "free-samples" / str(uuid4())
    permission = PermissionRecord.model_validate_json(
        safe_path(args.permission, max_bytes=65536).read_bytes()
    )
    with httpx.Client(timeout=30, follow_redirects=False, trust_env=False) as client:
        reader = SampleReader(
            args.provider,
            permission,
            safe_path(args.evidence, max_bytes=2_000_000).read_bytes(),
            output,
            client,
        )
        report = reader.run()
    print(f"Evaluation completed: {report['evaluation_completed']}; training eligible: false")
    print(output / "report.json")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, httpx.HTTPError):
        raise SystemExit(
            "Sample evaluation blocked; inspect private quarantine diagnostics"
        ) from None
