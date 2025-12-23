#!/usr/bin/env python3
"""Audit the boycott classifier with full text from CSV files."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.brandwatch.text_sampling import get_brandwatch_csv_path
from boycott_risk.config import PROJECT_ROOT


def sample_with_text(n: int = 50, is_boycott: bool = True) -> pd.DataFrame:
    """
    Sample random examples with full text from CSV files.
    
    Args:
        n: Number of examples to sample
        is_boycott: If True, sample boycott examples; if False, sample non-boycott
    
    Returns:
        DataFrame with sample mentions including full text
    """
    con = connect_brandwatch(read_only=True)
    
    # First, get random samples
    query_samples = f"""
    SELECT
      brand,
      ts,
      page_type,
      sentiment,
      language,
      country_code,
      url,
      domain,
      EXTRACT(YEAR FROM ts) AS year
    FROM silver.brandwatch_mentions
    WHERE is_boycott = {str(is_boycott).upper()}
    ORDER BY random()
    LIMIT {n}
    """
    
    samples = con.execute(query_samples).df()
    
    if len(samples) == 0:
        con.close()
        return pd.DataFrame()
    
    # For each sample, try to get text from CSV
    all_rows = []
    
    for _, row in samples.iterrows():
        brand = row["brand"]
        year = int(row["year"])
        url = row["url"]
        
        try:
            csv_path = get_brandwatch_csv_path(brand, year)
            
            # Try to get text from CSV
            csv_query = f"""
            SELECT
              "Full Text" AS full_text,
              Title AS title,
              Snippet AS snippet
            FROM read_csv_auto(
              '{csv_path}',
              AUTO_DETECT=TRUE,
              SAMPLE_SIZE=50000,
              IGNORE_ERRORS=TRUE
            )
            WHERE Url = '{url.replace("'", "''")}'
            LIMIT 1
            """
            
            text_df = con.execute(csv_query).df()
            
            if len(text_df) > 0:
                # Merge text with sample row
                merged = row.to_dict()
                merged.update(text_df.iloc[0].to_dict())
                all_rows.append(merged)
            else:
                # No text found, use sample row without text
                merged = row.to_dict()
                merged["full_text"] = None
                merged["title"] = None
                merged["snippet"] = None
                all_rows.append(merged)
        
        except Exception as e:
            # CSV not found or error, use sample row without text
            merged = row.to_dict()
            merged["full_text"] = None
            merged["title"] = None
            merged["snippet"] = None
            all_rows.append(merged)
    
    con.close()
    
    return pd.DataFrame(all_rows)


def main():
    """Sample and save boycott and non-boycott examples with text."""
    print("=" * 70)
    print("AUDITING BOYCOTT CLASSIFIER (WITH TEXT)")
    print("=" * 70)
    print()
    
    # Sample boycott examples
    print(f"Sampling 50 random boycott examples (is_boycott = TRUE)...")
    print("  (This may take a minute - joining to CSV files for text)")
    boycott_samples = sample_with_text(n=50, is_boycott=True)
    print(f"  Found {len(boycott_samples)} examples")
    print(f"  With text: {(boycott_samples['full_text'].notna() | boycott_samples['title'].notna()).sum()}")
    
    # Sample non-boycott examples
    print(f"\nSampling 50 random non-boycott examples (is_boycott = FALSE)...")
    print("  (This may take a minute - joining to CSV files for text)")
    non_boycott_samples = sample_with_text(n=50, is_boycott=False)
    print(f"  Found {len(non_boycott_samples)} examples")
    print(f"  With text: {(non_boycott_samples['full_text'].notna() | non_boycott_samples['title'].notna()).sum()}")
    print()
    
    # Save to CSV
    output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    boycott_path = output_dir / "classifier_audit_boycott_samples_with_text.csv"
    non_boycott_path = output_dir / "classifier_audit_non_boycott_samples_with_text.csv"
    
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
        title = row.get('title', '') or row.get('snippet', '') or row.get('full_text', '')
        if title:
            print(f"    Text: {str(title)[:150]}")
        else:
            print(f"    URL: {row.get('url', '')[:80]}")
    
    print("\n--- NON-BOYCOTT SAMPLES (first 3) ---")
    for idx, row in non_boycott_samples.head(3).iterrows():
        print(f"\n[{idx+1}] {row['brand']} | {row['ts']} | {row['page_type']} | {row['sentiment']}")
        title = row.get('title', '') or row.get('snippet', '') or row.get('full_text', '')
        if title:
            print(f"    Text: {str(title)[:150]}")
        else:
            print(f"    URL: {row.get('url', '')[:80]}")


if __name__ == "__main__":
    main()

