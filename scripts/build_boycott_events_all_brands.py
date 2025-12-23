#!/usr/bin/env python3
"""Build boycott events table for all brands."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.features.event_definitions import save_boycott_events_all_brands


def main() -> None:
    """Build and save boycott events table."""
    output_dir = PROJECT_ROOT / "data" / "processed"
    # You can tweak these thresholds via CLI later if needed
    save_boycott_events_all_brands(output_dir=output_dir, min_mentions=50, quantile=0.9)


if __name__ == "__main__":
    main()

