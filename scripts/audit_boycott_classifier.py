#!/usr/bin/env python3
"""Audit the boycott classifier by sampling random examples."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def sample_boycott_examples(n: int = 50, is_boycott: bool = True) -> pd.DataFrame:
    """
    Sample random examples where is_boycott is True or False.
    
    Args:
        n: Number of examples to sample
        is_boycott: If True, sample boycott examples; if False, sample non-boycott
    
    Returns:
        DataFrame with sample mentions
    """
    con = connect_brandwatch(read_only=True)
    
    query = f"""
    SELECT
      brand,
      ts,
      page_type,
      sentiment,
      language,
      country_code,
      url,
      domain,
      engagement_total
    FROM silver.brandwatch_mentions
    WHERE is_boycott = {str(is_boycott).upper()}
    ORDER BY random()
    LIMIT {n}
    """
    
    df = con.execute(query).df()
    con.close()
    
    return df


def main():
    """Sample and save boycott and non-boycott examples."""
    print("=" * 70)
    print("AUDITING BOYCOTT CLASSIFIER")
    print("=" * 70)
    print()
    
    # Sample boycott examples
    print(f"Sampling 50 random boycott examples (is_boycott = TRUE)...")
    boycott_samples = sample_boycott_examples(n=50, is_boycott=True)
    print(f"  Found {len(boycott_samples)} examples")
    
    # Sample non-boycott examples
    print(f"Sampling 50 random non-boycott examples (is_boycott = FALSE)...")
    non_boycott_samples = sample_boycott_examples(n=50, is_boycott=False)
    print(f"  Found {len(non_boycott_samples)} examples")
    print()
    
    # Save to CSV
    output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    boycott_path = output_dir / "classifier_audit_boycott_samples.csv"
    non_boycott_path = output_dir / "classifier_audit_non_boycott_samples.csv"
    
    boycott_samples.to_csv(boycott_path, index=False)
    non_boycott_samples.to_csv(non_boycott_path, index=False)
    
    print("=" * 70)
    print("SAMPLING COMPLETE")
    print("=" * 70)
    print(f"\n✓ Saved boycott examples: {boycott_path}")
    print(f"✓ Saved non-boycott examples: {non_boycott_path}")
    print()
    print("Next steps:")
    print("  1. Open both CSV files in Excel/Numbers")
    print("  2. Review boycott samples - mark false positives")
    print("  3. Review non-boycott samples - mark false negatives")
    print("  4. Note patterns in errors to improve classifier")
    print()
    print("Sample preview:")
    print("\n--- BOYCOTT SAMPLES (first 3) ---")
    for idx, row in boycott_samples.head(3).iterrows():
        print(f"\n[{idx+1}] {row['brand']} | {row['ts']} | {row['page_type']} | {row['sentiment']}")
        print(f"    URL: {row.get('url', '')[:80]}")
        print(f"    Language: {row.get('language', '')} | Country: {row.get('country_code', '')}")
    
    print("\n--- NON-BOYCOTT SAMPLES (first 3) ---")
    for idx, row in non_boycott_samples.head(3).iterrows():
        print(f"\n[{idx+1}] {row['brand']} | {row['ts']} | {row['page_type']} | {row['sentiment']}")
        print(f"    URL: {row.get('url', '')[:80]}")
        print(f"    Language: {row.get('language', '')} | Country: {row.get('country_code', '')}")
    
    print("\nNote: Full text (title/snippet) is in the raw CSV files.")
    print("      Use the URL to look up the original text if needed.")


if __name__ == "__main__":
    main()

