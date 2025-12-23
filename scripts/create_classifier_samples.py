#!/usr/bin/env python3
"""Create sample datasets for classifier development."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

# Brandwatch CSV base directory
CSV_BASE = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def find_csv_for_brand_year(brand: str, year: int) -> Path | None:
    """Find CSV file for a brand and year."""
    brand_name = brand.title()  # Starbucks, Chipotle, etc.
    
    # Try different year directory formats
    year_dirs = [str(year), f"{year}_py", f"{year}_ss", f"{year} (1)"]
    
    for year_dir in year_dirs:
        csv_file = CSV_BASE / year_dir / f"{brand_name}.csv"
        if csv_file.exists():
            return csv_file
    
    # Try 2023 directory (might be named differently)
    if year == 2023:
        csv_file = CSV_BASE / "Brandwatch 2023" / f"{brand_name}.csv"
        if csv_file.exists():
            return csv_file
    
    return None


def load_posts_from_csv(csv_file: Path, date_filter=None, text_filter=None, limit=None) -> pd.DataFrame:
    """Load posts from CSV with optional filters."""
    try:
        # Read in chunks to handle large files
        chunks = []
        chunk_size = 10000
        
        for chunk in pd.read_csv(csv_file, chunksize=chunk_size, low_memory=False):
            # Apply date filter if provided
            if date_filter:
                if 'Date' in chunk.columns:
                    chunk['Date'] = pd.to_datetime(chunk['Date'], errors='coerce')
                    chunk = chunk[
                        (chunk['Date'] >= date_filter['start']) &
                        (chunk['Date'] <= date_filter['end'])
                    ]
            
            # Apply text filter if provided
            if text_filter and 'Full Text' in chunk.columns:
                text_col = chunk['Full Text'].fillna('').astype(str).str.lower()
                mask = pd.Series([False] * len(chunk), index=chunk.index)
                for term in text_filter:
                    mask = mask | text_col.str.contains(term.lower(), na=False)
                chunk = chunk[mask]
            
            chunks.append(chunk)
            
            # Check if we have enough
            if limit and len(pd.concat(chunks, ignore_index=True)) >= limit:
                break
        
        if chunks:
            df = pd.concat(chunks, ignore_index=True)
            if limit:
                df = df.head(limit)
            return df
        else:
            return pd.DataFrame()
            
    except Exception as e:
        print(f"  Error loading {csv_file.name}: {e}")
        return pd.DataFrame()


def get_schema_and_stats():
    """Create schema and stats file."""
    print("\n" + "=" * 70)
    print("File 4: Schema and Stats")
    print("=" * 70)
    
    stats = []
    brands = ['starbucks', 'chipotle', 'wendy', 'krispy kreme', 'deliveroo']
    years = [2019, 2020, 2021, 2022, 2023]
    
    for brand in brands:
        for year in years:
            csv_file = find_csv_for_brand_year(brand, year)
            if csv_file and csv_file.exists():
                try:
                    # Get basic stats without loading full file
                    df_sample = pd.read_csv(csv_file, nrows=1000, low_memory=False)
                    
                    # Count total rows (approximate from file size or sample)
                    # For exact count, would need to read full file, but that's slow
                    file_size_mb = csv_file.stat().st_size / (1024**2)
                    
                    stats.append({
                        'brand': brand,
                        'year': year,
                        'csv_file': csv_file.name,
                        'csv_path': str(csv_file),
                        'file_size_mb': round(file_size_mb, 2),
                        'columns': len(df_sample.columns),
                        'sample_rows': len(df_sample),
                        'date_column': 'Date' if 'Date' in df_sample.columns else 'N/A',
                        'full_text_column': 'Full Text' if 'Full Text' in df_sample.columns else 'N/A',
                        'has_url': 'Url' in df_sample.columns or 'url' in df_sample.columns,
                        'has_sentiment': 'Sentiment' in df_sample.columns,
                        'has_platform': 'Page Type' in df_sample.columns,
                    })
                except Exception as e:
                    stats.append({
                        'brand': brand,
                        'year': year,
                        'csv_file': csv_file.name,
                        'error': str(e)
                    })
    
    df_stats = pd.DataFrame(stats)
    output_path = OUTPUT_DIR / "schema_and_stats.csv"
    df_stats.to_csv(output_path, index=False)
    print(f"  ✓ Saved to {output_path}")
    print(f"  Total brand-year combinations: {len(df_stats)}")
    
    return df_stats


def create_known_boycott_periods():
    """File 1: Known boycott periods (~500 posts)."""
    print("\n" + "=" * 70)
    print("File 1: Known Boycott Periods")
    print("=" * 70)
    
    all_posts = []
    
    # Starbucks: Oct 15 - Nov 15, 2023 (Gaza)
    print("  Starbucks Gaza period (Oct 15 - Nov 15, 2023)...")
    csv_file = find_csv_for_brand_year('starbucks', 2023)
    if csv_file:
        posts = load_posts_from_csv(
            csv_file,
            date_filter={'start': '2023-10-15', 'end': '2023-11-15'},
            limit=200
        )
        if len(posts) > 0:
            posts['sample_source'] = 'starbucks_gaza_2023'
            all_posts.append(posts)
            print(f"    Found {len(posts)} posts")
    
    # Starbucks: Dec 2021 (union drive)
    print("  Starbucks union drive (Dec 2021)...")
    csv_file = find_csv_for_brand_year('starbucks', 2021)
    if csv_file:
        posts = load_posts_from_csv(
            csv_file,
            date_filter={'start': '2021-12-01', 'end': '2021-12-31'},
            limit=100
        )
        if len(posts) > 0:
            posts['sample_source'] = 'starbucks_union_dec2021'
            all_posts.append(posts)
            print(f"    Found {len(posts)} posts")
    
    # Wendy's: 2020-2021 with "fair food" or "#boycottwendys"
    print("  Wendy's Fair Food / #boycottwendys (2020-2021)...")
    for year in [2020, 2021]:
        csv_file = find_csv_for_brand_year('wendy', year)
        if csv_file:
            posts = load_posts_from_csv(
                csv_file,
                text_filter=['fair food', '#boycottwendys', 'boycottwendys'],
                limit=100
            )
            if len(posts) > 0:
                posts['sample_source'] = f'wendy_fairfood_{year}'
                all_posts.append(posts)
                print(f"    Found {len(posts)} posts from {year}")
    
    # Chipotle: High boycott activity weeks (use current classifier to find)
    print("  Chipotle high boycott weeks...")
    # We'll use a date range where we know there was activity
    # Based on audit, Chipotle had events in 2021-2022
    for year in [2021, 2022]:
        csv_file = find_csv_for_brand_year('chipotle', year)
        if csv_file:
            # Sample from May-June (known active period)
            posts = load_posts_from_csv(
                csv_file,
                date_filter={'start': f'{year}-05-01', 'end': f'{year}-06-30'},
                limit=50
            )
            if len(posts) > 0:
                posts['sample_source'] = f'chipotle_high_activity_{year}'
                all_posts.append(posts)
                print(f"    Found {len(posts)} posts from {year}")
    
    if all_posts:
        df = pd.concat(all_posts, ignore_index=True)
        # Limit to ~500 total
        if len(df) > 500:
            df = df.sample(n=500, random_state=42).reset_index(drop=True)
        
        output_path = OUTPUT_DIR / "known_boycott_periods.csv"
        df.to_csv(output_path, index=False)
        print(f"\n  ✓ Saved {len(df)} posts to {output_path}")
        return df
    else:
        print("  ⚠️  No posts found")
        return pd.DataFrame()


def create_baseline_periods():
    """File 2: Baseline/quiet periods (~500 posts)."""
    print("\n" + "=" * 70)
    print("File 2: Baseline Periods (Quiet Times)")
    print("=" * 70)
    
    all_posts = []
    brands = ['starbucks', 'wendy', 'chipotle', 'krispy kreme', 'deliveroo']
    
    # March 2022 for Starbucks, Wendy's, Chipotle
    print("  March 2022 (Starbucks, Wendy's, Chipotle)...")
    for brand in ['starbucks', 'wendy', 'chipotle']:
        csv_file = find_csv_for_brand_year(brand, 2022)
        if csv_file:
            posts = load_posts_from_csv(
                csv_file,
                date_filter={'start': '2022-03-01', 'end': '2022-03-31'},
                limit=100
            )
            if len(posts) > 0:
                posts['sample_source'] = f'{brand}_march2022'
                all_posts.append(posts)
                print(f"    {brand}: {len(posts)} posts")
    
    # 2021 for Krispy Kreme and Deliveroo
    print("  2021 (Krispy Kreme, Deliveroo)...")
    for brand in ['krispy kreme', 'deliveroo']:
        csv_file = find_csv_for_brand_year(brand, 2021)
        if csv_file:
            # Sample from a quiet month (e.g., March)
            posts = load_posts_from_csv(
                csv_file,
                date_filter={'start': '2021-03-01', 'end': '2021-03-31'},
                limit=100
            )
            if len(posts) > 0:
                posts['sample_source'] = f'{brand}_march2021'
                all_posts.append(posts)
                print(f"    {brand}: {len(posts)} posts")
    
    if all_posts:
        df = pd.concat(all_posts, ignore_index=True)
        # Limit to ~500 total
        if len(df) > 500:
            df = df.sample(n=500, random_state=42).reset_index(drop=True)
        
        output_path = OUTPUT_DIR / "baseline_periods.csv"
        df.to_csv(output_path, index=False)
        print(f"\n  ✓ Saved {len(df)} posts to {output_path}")
        return df
    else:
        print("  ⚠️  No posts found")
        return pd.DataFrame()


def create_random_stratified():
    """File 3: Random stratified sample (~500 posts)."""
    print("\n" + "=" * 70)
    print("File 3: Random Stratified Sample")
    print("=" * 70)
    
    all_posts = []
    brands = ['starbucks', 'wendy', 'chipotle', 'krispy kreme', 'deliveroo']
    years = [2020, 2021, 2022, 2023]
    
    # 100 posts per brand, roughly equal across years
    posts_per_brand = 100
    posts_per_year = posts_per_brand // len(years)  # ~25 per year per brand
    
    for brand in brands:
        print(f"  {brand.title()}...")
        brand_posts = []
        
        for year in years:
            csv_file = find_csv_for_brand_year(brand, year)
            if csv_file:
                # Random sample from entire year
                posts = load_posts_from_csv(csv_file, limit=posts_per_year * 2)  # Get more, then sample
                if len(posts) > 0:
                    # Random sample
                    if len(posts) > posts_per_year:
                        posts = posts.sample(n=posts_per_year, random_state=42)
                    posts['sample_source'] = f'{brand}_{year}_random'
                    brand_posts.append(posts)
        
        if brand_posts:
            brand_df = pd.concat(brand_posts, ignore_index=True)
            # Ensure exactly 100 per brand
            if len(brand_df) > posts_per_brand:
                brand_df = brand_df.sample(n=posts_per_brand, random_state=42)
            all_posts.append(brand_df)
            print(f"    {len(brand_df)} posts")
    
    if all_posts:
        df = pd.concat(all_posts, ignore_index=True)
        output_path = OUTPUT_DIR / "random_stratified.csv"
        df.to_csv(output_path, index=False)
        print(f"\n  ✓ Saved {len(df)} posts to {output_path}")
        return df
    else:
        print("  ⚠️  No posts found")
        return pd.DataFrame()


def main():
    """Create all sample files."""
    print("=" * 70)
    print("CREATING CLASSIFIER DEVELOPMENT SAMPLES")
    print("=" * 70)
    print(f"\nOutput directory: {OUTPUT_DIR}")
    print()
    
    # File 1: Known boycott periods
    df1 = create_known_boycott_periods()
    
    # File 2: Baseline periods
    df2 = create_baseline_periods()
    
    # File 3: Random stratified
    df3 = create_random_stratified()
    
    # File 4: Schema and stats
    df4 = get_schema_and_stats()
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"File 1 (Known boycott periods): {len(df1)} posts")
    print(f"File 2 (Baseline periods): {len(df2)} posts")
    print(f"File 3 (Random stratified): {len(df3)} posts")
    print(f"File 4 (Schema and stats): {len(df4)} brand-year combinations")
    print(f"\nTotal posts sampled: {len(df1) + len(df2) + len(df3)}")
    print(f"\nAll files saved to: {OUTPUT_DIR}")
    print("=" * 70)


if __name__ == "__main__":
    main()

