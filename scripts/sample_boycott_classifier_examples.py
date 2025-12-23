#!/usr/bin/env python3
"""Sample 50 boycott and 50 non-boycott examples for classifier audit with text."""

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


def sample_with_text(con, n: int = 50, is_boycott: bool = True) -> pd.DataFrame:
    """
    Sample random examples with full text from CSV files.
    
    Args:
        con: DuckDB connection
        n: Number of examples to sample
        is_boycott: If True, sample boycott examples; if False, sample non-boycott
    
    Returns:
        DataFrame with sample mentions including full text
    """
    # First, get random samples with year extracted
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
        return pd.DataFrame()
    
    # For each sample, try to get text from CSV
    all_rows = []
    
    for idx, row in samples.iterrows():
        brand = row["brand"]
        year = int(row["year"])
        url = row["url"]
        
        try:
            csv_path = get_brandwatch_csv_path(brand, year)
            
            # Try to get text from CSV
            # Escape single quotes in URL for SQL
            url_escaped = url.replace("'", "''")
            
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
            WHERE Url = '{url_escaped}'
            LIMIT 1
            """
            
            text_df = con.execute(csv_query).df()
            
            # Merge text with sample row
            merged = row.to_dict()
            if len(text_df) > 0:
                merged.update(text_df.iloc[0].to_dict())
            else:
                # No text found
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
    
    return pd.DataFrame(all_rows)


def main() -> None:
    """Sample boycott and non-boycott examples with text."""
    print("=" * 70)
    print("SAMPLING BOYCOTT CLASSIFIER EXAMPLES (WITH TEXT)")
    print("=" * 70)
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # Sample 50 boycott examples
    print("Sampling 50 random boycott examples (is_boycott = TRUE)...")
    print("  (Joining to CSV files for text - this may take a minute)")
    true_df = sample_with_text(con, n=50, is_boycott=True)
    true_df["classifier_label"] = "boycott"
    
    text_count = (
        true_df["full_text"].notna() | 
        true_df["title"].notna() | 
        true_df["snippet"].notna()
    ).sum()
    print(f"  Found {len(true_df)} examples ({text_count} with text)")
    
    # Sample 50 non-boycott examples
    print("\nSampling 50 random non-boycott examples (is_boycott = FALSE)...")
    print("  (Joining to CSV files for text - this may take a minute)")
    false_df = sample_with_text(con, n=50, is_boycott=False)
    false_df["classifier_label"] = "non_boycott"
    
    text_count = (
        false_df["full_text"].notna() | 
        false_df["title"].notna() | 
        false_df["snippet"].notna()
    ).sum()
    print(f"  Found {len(false_df)} examples ({text_count} with text)")
    print()
    
    # Combine
    df = pd.concat([true_df, false_df], ignore_index=True)
    
    # Reorder columns for readability
    col_order = [
        "brand",
        "ts",
        "page_type",
        "sentiment",
        "language",
        "country_code",
        "domain",
        "url",
        "title",
        "snippet",
        "full_text",
        "classifier_label",
    ]
    # Only include columns that exist
    col_order = [c for c in col_order if c in df.columns]
    df = df[col_order]
    
    # Save
    out_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    
    # Print summary
    print("=" * 70)
    print("SAMPLING COMPLETE")
    print("=" * 70)
    print()
    print("Label distribution:")
    print(df["classifier_label"].value_counts())
    print()
    print("Brands by label:")
    print(df.groupby("classifier_label")["brand"].value_counts())
    print()
    print(f"✓ Saved: {out_path}")
    print(f"  Total rows: {len(df)}")
    print(f"  Columns: {', '.join(df.columns)}")
    print()
    print("Next steps:")
    print("  1. Open the CSV in Excel/Numbers")
    print("  2. Add 'human_label' column (boycott, non_boycott, unclear)")
    print("  3. Review boycott samples - mark false positives")
    print("  4. Review non-boycott samples - mark false negatives")
    print("  5. Save and run: python scripts/analyze_classifier_accuracy.py")
    
    # Show preview
    print()
    print("=" * 70)
    print("PREVIEW (first 3 boycott examples)")
    print("=" * 70)
    boycott_preview = df[df["classifier_label"] == "boycott"].head(3)
    for idx, row in boycott_preview.iterrows():
        print(f"\n[{idx+1}] {row['brand']} | {row['ts']} | {row['page_type']} | {row['sentiment']}")
        text = row.get('title') or row.get('snippet') or row.get('full_text', '')
        if pd.notna(text) and text:
            print(f"    Text: {str(text)[:200]}")
        else:
            print(f"    URL: {row.get('url', '')[:80]} (no text found)")
    
    con.close()


if __name__ == "__main__":
    main()

