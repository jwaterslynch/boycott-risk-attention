#!/usr/bin/env python3
"""Build coding template for boycott text samples."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Build coding template with empty coding columns."""
    print("=" * 70)
    print("BUILDING BOYCOTT CODING TEMPLATE")
    print("=" * 70)
    print()
    
    # Load text samples
    samples_path = PROJECT_ROOT / "data" / "processed" / "boycott_text_samples.csv"
    
    if not samples_path.exists():
        raise FileNotFoundError(
            f"Text samples not found: {samples_path}\n"
            "Run: python scripts/sample_boycott_text.py"
        )
    
    print(f"Loading {samples_path}...")
    df = pd.read_csv(samples_path)
    print(f"  Loaded {len(df)} samples")
    print(f"  Events: {df['week_start'].nunique()}")
    print(f"  Brands: {', '.join(df['brand'].unique())}")
    print()
    
    # Add empty coding columns
    coding_columns = {
        "theme_primary": "",
        "theme_secondary": "",
        "ideology": "",
        "trigger_type": "",
        "notes": "",
    }
    
    for col in coding_columns:
        if col not in df.columns:
            df[col] = ""
            print(f"  Added column: {col}")
        else:
            print(f"  Column already exists: {col} (preserving existing values)")
    
    # Save template
    template_path = PROJECT_ROOT / "data" / "processed" / "boycott_text_coding_template.csv"
    df.to_csv(template_path, index=False)
    
    print()
    print("=" * 70)
    print("CODING TEMPLATE CREATED")
    print("=" * 70)
    print(f"\nSaved to: {template_path}")
    print(f"Total rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print()
    print("Next steps:")
    print("  1. Open the CSV in Excel/Numbers")
    print("  2. Fill in coding columns:")
    print("     - theme_primary: labour, food_safety_health, lgbtq_gender, etc.")
    print("     - theme_secondary: (optional)")
    print("     - ideology: left, right, religious, nationalist, non_political, unclear")
    print("     - trigger_type: labour_conditions, geopolitics, identity_culture_war, etc.")
    print("     - notes: (optional)")
    print("  3. Save the CSV")
    print("  4. Run: python scripts/aggregate_boycott_coding.py")


if __name__ == "__main__":
    main()

