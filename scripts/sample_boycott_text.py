#!/usr/bin/env python3
"""Sample boycott text from Brandwatch mentions for qualitative analysis."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.brandwatch.text_sampling import sample_boycott_text_per_event


def main() -> None:
    """Sample boycott text for all events."""
    print("=" * 70)
    print("SAMPLING BOYCOTT TEXT FROM BRANDWATCH")
    print("=" * 70)
    print()
    
    df = sample_boycott_text_per_event(n_per_event=50)
    
    print("\n" + "=" * 70)
    print("SAMPLING COMPLETE")
    print("=" * 70)
    print(f"\nTotal samples: {len(df)}")
    print(f"Events covered: {df['week_start'].nunique()}")
    print(f"Brands: {', '.join(df['brand'].unique())}")
    print(f"\nOutput: data/processed/boycott_text_samples.csv")


if __name__ == "__main__":
    main()

