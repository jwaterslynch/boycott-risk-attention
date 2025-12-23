#!/usr/bin/env python3
"""Build event study data: event windows and CAR."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.models.event_study import save_event_study_data


def main():
    """Build event study data."""
    print("=" * 70)
    print("BUILDING EVENT STUDY DATA")
    print("=" * 70)
    print()

    save_event_study_data(
        window_before=5,
        window_after=5,
    )

    print("\n" + "=" * 70)
    print("EVENT STUDY DATA COMPLETE")
    print("=" * 70)
    print("\nNext steps:")
    print("  1. Inspect event_list.csv to verify event dates")
    print("  2. Analyze CAR patterns: python scripts/analyze_car.py")
    print("  3. Run regressions: news-backed vs social-only")


if __name__ == "__main__":
    main()

