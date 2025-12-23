#!/usr/bin/env python3
"""
Prepare boycott_classifier_samples.csv for human labeling.

Adds human_label column structure without inferring any values.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Add human_label column if missing."""
    samples_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples.csv"
    
    if not samples_path.exists():
        print(f"❌ Samples file not found: {samples_path}")
        print("   Run: python scripts/sample_boycott_classifier_examples.py")
        return
    
    df = pd.read_csv(samples_path)
    
    # Check if human_label already exists
    if "human_label" in df.columns:
        print("✓ 'human_label' column already exists")
        labeled = df["human_label"].notna() & (df["human_label"] != "")
        print(f"  Labeled rows: {labeled.sum()} / {len(df)}")
        if labeled.sum() > 0:
            print(f"  Labels: {df[labeled]['human_label'].value_counts().to_dict()}")
    else:
        # Add empty column
        df["human_label"] = ""
        df.to_csv(samples_path, index=False)
        print(f"✓ Added 'human_label' column to {samples_path}")
        print(f"  Total rows: {len(df)}")
        print()
        print("Next steps:")
        print("  1. Open CSV in Excel/Numbers")
        print("  2. Label rows as: 'boycott', 'non_boycott', or 'unclear'")
        print("  3. Save CSV")
        print("  4. Run: python scripts/analyze_classifier_accuracy.py")
    
    print()
    print("Column structure:")
    print(f"  Columns: {', '.join(df.columns)}")
    print(f"  Total rows: {len(df)}")


if __name__ == "__main__":
    main()

