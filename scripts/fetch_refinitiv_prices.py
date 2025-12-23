#!/usr/bin/env python3
"""Fetch Refinitiv prices and build returns panel."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.refinitiv.prices import save_returns_panel


def main():
    """Fetch prices for all brands and save returns panel."""
    print("=" * 70)
    print("FETCHING REFINITIV PRICES")
    print("=" * 70)
    print()

    # Fetch from 2019-01-01 to today
    save_returns_panel(
        start_date="2019-01-01",
        end_date=None,  # Today
    )


if __name__ == "__main__":
    main()

