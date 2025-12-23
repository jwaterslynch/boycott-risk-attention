#!/usr/bin/env python3
"""Step 1.2a: Resolve 2021 directory duplicates."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import os
from datetime import datetime

CSV_BASE = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")


def compare_file_sizes():
    """Compare file sizes for same brand across 2021 directories."""
    print("=" * 70)
    print("STEP 1.2a: RESOLVING 2021 DIRECTORY DUPLICATES")
    print("=" * 70)
    print()
    print("1. Comparing File Sizes")
    print("-" * 70)
    
    year_dirs = ['2021', '2021_py', '2021_ss']
    brands = ['Starbucks', 'Chipotle', 'Wendy', 'Krispy Kreme', 'Deliveroo']
    
    comparison = []
    
    for brand in brands:
        print(f"\n{brand}:")
        brand_data = {'brand': brand}
        
        for year_dir in year_dirs:
            csv_file = CSV_BASE / year_dir / f"{brand}.csv"
            if csv_file.exists():
                size_mb = csv_file.stat().st_size / (1024**2)
                size_bytes = csv_file.stat().st_size
                mtime = datetime.fromtimestamp(csv_file.stat().st_mtime)
                
                brand_data[f'{year_dir}_size_mb'] = round(size_mb, 2)
                brand_data[f'{year_dir}_size_bytes'] = size_bytes
                brand_data[f'{year_dir}_modified'] = mtime
                brand_data[f'{year_dir}_exists'] = True
                
                print(f"  {year_dir:10s}: {size_mb:8.2f} MB  ({mtime.strftime('%Y-%m-%d %H:%M')})")
            else:
                brand_data[f'{year_dir}_exists'] = False
                print(f"  {year_dir:10s}: NOT FOUND")
        
        # Check if sizes are identical
        if all(brand_data.get(f'{yd}_exists', False) for yd in year_dirs):
            sizes = [brand_data.get(f'{yd}_size_bytes', 0) for yd in year_dirs]
            if len(set(sizes)) == 1:
                print(f"    → All three files are IDENTICAL in size")
            elif sizes[0] == sizes[2]:
                print(f"    → 2021 and 2021_ss are IDENTICAL")
            elif sizes[1] != sizes[0] and sizes[1] != sizes[2]:
                print(f"    → 2021_py is DIFFERENT from others")
        
        comparison.append(brand_data)
    
    return pd.DataFrame(comparison)


def sample_starbucks_rows():
    """Sample 5 random rows from Starbucks 2021 in each directory."""
    print("\n" + "=" * 70)
    print("2. Sampling Starbucks 2021 Rows (5 random from each directory)")
    print("-" * 70)
    
    year_dirs = ['2021', '2021_py', '2021_ss']
    samples = {}
    
    for year_dir in year_dirs:
        csv_file = CSV_BASE / year_dir / "Starbucks.csv"
        if csv_file.exists():
            print(f"\n{year_dir}:")
            try:
                # Read full file and sample
                df = pd.read_csv(csv_file, low_memory=False)
                print(f"  Total rows: {len(df):,}")
                
                # Sample 5 random rows
                sample = df.sample(n=min(5, len(df)), random_state=42)
                samples[year_dir] = sample
                
                # Show key columns
                key_cols = ['Date', 'Full Text', 'Url', 'Page Type']
                available_cols = [col for col in key_cols if col in sample.columns]
                
                print(f"  Sample rows:")
                for idx, row in sample.iterrows():
                    print(f"\n    Row {idx}:")
                    if 'Date' in available_cols:
                        print(f"      Date: {row['Date']}")
                    if 'Url' in available_cols:
                        url = str(row['Url'])[:80] if pd.notna(row['Url']) else 'N/A'
                        print(f"      URL: {url}...")
                    if 'Full Text' in available_cols:
                        text = str(row['Full Text'])[:100] if pd.notna(row['Full Text']) else 'N/A'
                        print(f"      Text: {text}...")
                    if 'Page Type' in available_cols:
                        print(f"      Platform: {row['Page Type']}")
                
            except Exception as e:
                print(f"  Error: {e}")
        else:
            print(f"\n{year_dir}: File not found")
    
    # Compare samples
    print("\n" + "=" * 70)
    print("3. Comparing Samples")
    print("-" * 70)
    
    if '2021' in samples and '2021_ss' in samples:
        print("\nComparing 2021 vs 2021_ss:")
        df1 = samples['2021']
        df1_ss = samples['2021_ss']
        
        # Check if URLs match (assuming URLs are unique identifiers)
        if 'Url' in df1.columns and 'Url' in df1_ss.columns:
            urls1 = set(df1['Url'].dropna().astype(str))
            urls1_ss = set(df1_ss['Url'].dropna().astype(str))
            
            if urls1 == urls1_ss:
                print("  ✓ URLs match - likely SAME data")
            else:
                overlap = len(urls1 & urls1_ss)
                print(f"  URLs: {overlap}/{len(urls1)} match")
    
    if '2021' in samples and '2021_py' in samples:
        print("\nComparing 2021 vs 2021_py:")
        df1 = samples['2021']
        df1_py = samples['2021_py']
        
        if 'Url' in df1.columns and 'Url' in df1_py.columns:
            urls1 = set(df1['Url'].dropna().astype(str))
            urls1_py = set(df1_py['Url'].dropna().astype(str))
            
            overlap = len(urls1 & urls1_py)
            total_unique = len(urls1 | urls1_py)
            print(f"  URLs: {overlap}/{total_unique} overlap")
            
            if overlap == len(urls1) and len(urls1_py) > len(urls1):
                print(f"  → 2021_py contains all of 2021 PLUS {len(urls1_py) - len(urls1)} more rows")
            elif overlap == len(urls1_py) and len(urls1) > len(urls1_py):
                print(f"  → 2021 contains all of 2021_py PLUS {len(urls1) - len(urls1_py)} more rows")
            elif overlap == len(urls1) == len(urls1_py):
                print("  ✓ URLs match - likely SAME data")
    
    return samples


def check_directory_dates():
    """Check creation/modification dates of directories."""
    print("\n" + "=" * 70)
    print("4. Directory Metadata")
    print("-" * 70)
    
    year_dirs = ['2021', '2021_py', '2021_ss']
    
    for year_dir in year_dirs:
        dir_path = CSV_BASE / year_dir
        if dir_path.exists():
            mtime = datetime.fromtimestamp(dir_path.stat().st_mtime)
            ctime = datetime.fromtimestamp(dir_path.stat().st_ctime)
            
            print(f"\n{year_dir}:")
            print(f"  Created:  {ctime.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Count files
            csv_files = list(dir_path.glob("*.csv"))
            print(f"  CSV files: {len(csv_files)}")
        else:
            print(f"\n{year_dir}: Directory not found")


def main():
    """Run all duplicate checks."""
    # 1. Compare file sizes
    df_sizes = compare_file_sizes()
    
    # 2. Sample Starbucks rows
    samples = sample_starbucks_rows()
    
    # 3. Check directory dates
    check_directory_dates()
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY & RECOMMENDATION")
    print("=" * 70)
    print()
    print("Based on the analysis above:")
    print()
    print("If 2021 and 2021_ss are identical:")
    print("  → Use 2021 (original), ignore 2021_ss (duplicate)")
    print()
    print("If 2021_py is different:")
    print("  → Need to investigate: is it consolidated? different data?")
    print("  → Check row counts: 2021_py has 141,582 for ALL brands (suspicious)")
    print()
    print("Recommendation will be provided after analysis completes.")
    print()
    print("=" * 70)
    
    # Save comparison
    output_path = PROJECT_ROOT / "data" / "processed" / "2021_duplicate_analysis.csv"
    df_sizes.to_csv(output_path, index=False)
    print(f"\n✓ Saved file size comparison to: {output_path}")


if __name__ == "__main__":
    main()

