#!/usr/bin/env python3
"""Step 2.2: Deduplicate Brandwatch posts to create Layer 1."""

from __future__ import annotations

import sys
from pathlib import Path
import hashlib

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

CSV_BASE = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Canonical directories only
CANONICAL_DIRS = {
    '2020 (1)': 2020,
    '2021': 2021,
    '2022': 2022,
    'Brandwatch 2023': 2023
}

BRANDS = ['Starbucks', 'Chipotle', 'Wendy', 'Krispy Kreme', 'Deliveroo']


def normalize_text(text):
    """Normalize text for fingerprinting."""
    if pd.isna(text) or text == '':
        return ''
    # Take first 200 chars, lowercase, normalize whitespace
    text = str(text)[:200].lower()
    text = ' '.join(text.split())  # normalize whitespace
    return text


def compute_fingerprint(text):
    """Compute hash of normalized text."""
    normalized = normalize_text(text)
    if normalized == '':
        return None
    return hashlib.md5(normalized.encode()).hexdigest()


def deduplicate_brand_year(df, brand, year):
    """
    Deduplicate a single brand-year dataframe.
    Returns deduplicated df with echo_count column.
    """
    original_count = len(df)
    
    # Add fingerprint
    print(f"    Computing text fingerprints...", end=" ", flush=True)
    df['text_fingerprint'] = df['Full Text'].apply(compute_fingerprint)
    print("✓")
    
    # Parse date (handle multiple formats)
    print(f"    Parsing dates...", end=" ", flush=True)
    df['parsed_date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['date_only'] = df['parsed_date'].dt.date
    
    # Drop rows with invalid dates (should be very few)
    invalid_dates = df['parsed_date'].isna().sum()
    if invalid_dates > 0:
        print(f"    ⚠️  Dropping {invalid_dates} rows with invalid dates")
        df = df[df['parsed_date'].notna()].copy()
    
    # Sort by date (keep earliest occurrence)
    print(f"    Sorting by date...", end=" ", flush=True)
    df = df.sort_values('parsed_date').reset_index(drop=True)
    print("✓")
    
    # Step 1: Remove exact URL duplicates
    print(f"    Removing URL duplicates...", end=" ", flush=True)
    before_url = len(df)
    df = df.drop_duplicates(subset=['Url'], keep='first')
    after_url = len(df)
    url_duplicates = before_url - after_url
    print(f"✓ ({url_duplicates:,} removed)")
    
    # Step 2: Count echoes and deduplicate by fingerprint within brand-day
    print(f"    Counting echoes and deduplicating text...", end=" ", flush=True)
    before_text = len(df)
    
    # Group by date and fingerprint, count occurrences
    echo_counts = df.groupby(['date_only', 'text_fingerprint']).size().reset_index(name='echo_count')
    
    # Keep first occurrence per date-fingerprint
    df = df.drop_duplicates(subset=['date_only', 'text_fingerprint'], keep='first')
    after_text = len(df)
    text_duplicates = before_text - after_text
    
    # Merge echo counts back
    df = df.merge(echo_counts, on=['date_only', 'text_fingerprint'], how='left')
    df['echo_count'] = df['echo_count'].fillna(1).astype(int)
    
    print(f"✓ ({text_duplicates:,} removed)")
    
    # Add metadata
    df['brand'] = brand.lower()
    df['year'] = year
    
    # Log deduplication stats
    stats = {
        'brand': brand.lower(),
        'year': year,
        'original_rows': original_count,
        'after_url_dedup': after_url,
        'after_text_dedup': after_text,
        'url_duplicates_removed': url_duplicates,
        'text_duplicates_removed': text_duplicates,
        'final_rows': len(df),
        'dedup_rate_pct': round(100 * (1 - len(df) / original_count), 1) if original_count > 0 else 0
    }
    
    return df, stats


def main():
    """Process all brand-year files."""
    print("=" * 70)
    print("PHASE 2.2: DEDUPLICATION")
    print("=" * 70)
    print()
    print("Processing canonical directories only:")
    for dir_name in CANONICAL_DIRS.keys():
        print(f"  - {dir_name}")
    print()
    
    all_stats = []
    all_dfs = []
    
    for dir_name, year in CANONICAL_DIRS.items():
        print(f"Processing {dir_name} ({year})...")
        
        for brand in BRANDS:
            csv_path = CSV_BASE / dir_name / f'{brand}.csv'
            if csv_path.exists():
                print(f"  {brand}...")
                try:
                    # Load in chunks to handle large files
                    chunks = []
                    print(f"    Loading CSV...", end=" ", flush=True)
                    for chunk in pd.read_csv(csv_path, chunksize=50000, low_memory=False):
                        chunks.append(chunk)
                    df = pd.concat(chunks, ignore_index=True)
                    print(f"✓ {len(df):,} rows loaded")
                    
                    # Deduplicate
                    df_clean, stats = deduplicate_brand_year(df, brand, year)
                    all_dfs.append(df_clean)
                    all_stats.append(stats)
                    
                    print(f"    ✓ Complete: {stats['final_rows']:,} unique posts ({stats['dedup_rate_pct']:.1f}% dedup)")
                    print()
                    
                except Exception as e:
                    print(f"    ✗ ERROR: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"  {brand}... NOT FOUND")
                print()
    
    # Combine all
    print("=" * 70)
    print("COMBINING ALL BRAND-YEARS")
    print("=" * 70)
    print()
    
    print("Concatenating dataframes...", end=" ", flush=True)
    combined = pd.concat(all_dfs, ignore_index=True)
    print(f"✓ {len(combined):,} total rows")
    print()
    
    # Save deduplication stats
    stats_df = pd.DataFrame(all_stats)
    stats_path = OUTPUT_DIR / 'deduplication_stats.csv'
    stats_df.to_csv(stats_path, index=False)
    print(f"✓ Saved deduplication stats to: {stats_path}")
    
    # Save combined clean posts (Layer 1)
    # Select and rename columns for clean output
    clean_columns = [
        'brand', 'year', 'parsed_date', 'date_only',
        'Full Text', 'text_fingerprint', 'echo_count',
        'Url', 'Page Type', 'Sentiment', 
        'Country Code', 'Language'
    ]
    # Only keep columns that exist
    clean_columns = [c for c in clean_columns if c in combined.columns]
    combined_clean = combined[clean_columns].copy()
    
    # Rename for consistency
    combined_clean = combined_clean.rename(columns={
        'Full Text': 'full_text',
        'Page Type': 'platform',
        'Sentiment': 'sentiment',
        'Country Code': 'country_code',
        'Language': 'language'
    })
    
    # Save as parquet (efficient) and CSV (readable)
    parquet_path = OUTPUT_DIR / 'layer1_clean_posts.parquet'
    csv_path = OUTPUT_DIR / 'layer1_clean_posts.csv'
    
    print(f"Saving Layer 1...", end=" ", flush=True)
    combined_clean.to_parquet(parquet_path, index=False)
    print("✓ Parquet", end=" ", flush=True)
    
    # Save CSV in chunks to avoid memory issues
    print("CSV...", end=" ", flush=True)
    combined_clean.to_csv(csv_path, index=False)
    print("✓")
    print()
    
    print(f"✓ Saved Layer 1: {len(combined_clean):,} clean posts")
    print(f"  - Parquet: {parquet_path}")
    print(f"  - CSV: {csv_path}")
    print()
    
    # Print summary
    print("=" * 70)
    print("DEDUPLICATION SUMMARY")
    print("=" * 70)
    print()
    print(f"Total original rows: {stats_df['original_rows'].sum():,}")
    print(f"Total after dedup: {stats_df['final_rows'].sum():,}")
    overall_dedup = 100 * (1 - stats_df['final_rows'].sum() / stats_df['original_rows'].sum())
    print(f"Overall dedup rate: {overall_dedup:.1f}%")
    print()
    print("By brand-year:")
    for _, row in stats_df.iterrows():
        print(f"  {row['brand']:15s} {row['year']:4.0f}: {row['original_rows']:>8,} → {row['final_rows']:>8,} ({row['dedup_rate_pct']:>5.1f}%)")
    print()
    print("=" * 70)
    
    return combined_clean, stats_df


if __name__ == '__main__':
    main()
