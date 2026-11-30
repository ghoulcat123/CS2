"""Local-only intake CLI; see docs/phase-2-plan.md for manifest and permission requirements."""

import argparse
from pathlib import Path

from cs2_intelligence.sports.cs2.worker import run_bounded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("demo", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("permission_evidence", type=Path)
    args = parser.parse_args()
    try:
        run_bounded(args.demo, args.manifest, args.permission_evidence)
    except (ValueError, OSError):
        raise SystemExit("Demo intake stopped safely; no training promotion") from None
    print("Parsed in bounded worker; results quarantined, NOT training eligible")


if __name__ == "__main__":
    main()
