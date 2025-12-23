#!/usr/bin/env python3
"""Step 1.1: Count raw posts per brand-year - basic inventory."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
from datetime import datetime

CSV_BASE = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")


def analyze_csv_file(csv_file: Path) -> dict:
    """Analyze a single CSV file without loading full file."""
    result = {
        'file_path': str(csv_file),
        'file_name': csv_file.name,
        'file_size_mb': round(csv_file.stat().st_size / (1024**2), 2),
        'total_rows': 0,
        'min_date': None,
        'max_date': None,
        'date_column': None,
        'has_full_text': False,
        'error': None,
    }
    
    try:
        # Read just first row to get columns
        first_row = pd.read_csv(csv_file, nrows=1, low_memory=False)
        
        # Check for date column
        date_cols = [col for col in first_row.columns if 'date' in col.lower() or 'time' in col.lower()]
        if date_cols:
            result['date_column'] = date_cols[0]
        
        # Check for full text
        text_cols = [col for col in first_row.columns if 'text' in col.lower() or 'full' in col.lower()]
        if text_cols:
            result['has_full_text'] = True
        
        # Count rows efficiently (read in chunks)
        row_count = 0
        min_date = None
        max_date = None
        
        date_col = result['date_column']
        
        for chunk in pd.read_csv(csv_file, chunksize=10000, low_memory=False):
            row_count += len(chunk)
            
            # Get date range if date column exists
            if date_col and date_col in chunk.columns:
                chunk[date_col] = pd.to_datetime(chunk[date_col], errors='coerce')
                chunk_dates = chunk[date_col].dropna()
                if len(chunk_dates) > 0:
                    chunk_min = chunk_dates.min()
                    chunk_max = chunk_dates.max()
                    
                    if min_date is None or chunk_min < min_date:
                        min_date = chunk_min
                    if max_date is None or chunk_max > max_date:
                        max_date = chunk_max
        
        result['total_rows'] = row_count
        result['min_date'] = min_date
        result['max_date'] = max_date
        
    except Exception as e:
        result['error'] = str(e)
    
    return result


def main():
    """Analyze all brand-year CSV files."""
    print("=" * 70)
    print("STEP 1.1: RAW DATA INVENTORY")
    print("=" * 70)
    print()
    print("Analyzing all brand-year CSV files...")
    print()
    
    results = []
    brands = ['Starbucks', 'Chipotle', 'Wendy', 'Krispy Kreme', 'Deliveroo']
    year_dirs = []
    
    # Find all year directories
    if CSV_BASE.exists():
        year_dirs = [d for d in CSV_BASE.iterdir() if d.is_dir() and not d.name.startswith('.')]
    
    print(f"Found {len(year_dirs)} year directories")
    print()
    
    # Analyze each brand-year combination
    for year_dir in sorted(year_dirs):
        year_name = year_dir.name
        print(f"Processing {year_name}...")
        
        for brand in brands:
            csv_file = year_dir / f"{brand}.csv"
            
            if csv_file.exists():
                print(f"  {brand}...", end=" ", flush=True)
                result = analyze_csv_file(csv_file)
                result['year_dir'] = year_name
                result['brand'] = brand
                results.append(result)
                
                if result['error']:
                    print(f"ERROR: {result['error']}")
                else:
                    print(f"✓ {result['total_rows']:,} rows")
            else:
                # File doesn't exist for this brand-year
                results.append({
                    'file_path': 'NOT FOUND',
                    'file_name': f"{brand}.csv",
                    'year_dir': year_name,
                    'brand': brand,
                    'file_size_mb': 0,
                    'total_rows': 0,
                    'min_date': None,
                    'max_date': None,
                    'date_column': None,
                    'has_full_text': False,
                    'error': 'File not found',
                })
    
    # Create summary table
    df = pd.DataFrame(results)
    
    # Reorder columns for display
    display_cols = [
        'brand', 'year_dir', 'file_name', 'file_size_mb', 
        'total_rows', 'min_date', 'max_date', 'date_column', 
        'has_full_text', 'error'
    ]
    
    # Filter to columns that exist
    display_cols = [col for col in display_cols if col in df.columns]
    
    print()
    print("=" * 70)
    print("SUMMARY TABLE")
    print("=" * 70)
    print()
    
    # Show table
    summary = df[display_cols].copy()
    
    # Format dates
    if 'min_date' in summary.columns:
        summary['min_date'] = summary['min_date'].apply(
            lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else 'N/A'
        )
    if 'max_date' in summary.columns:
        summary['max_date'] = summary['max_date'].apply(
            lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else 'N/A'
        )
    
    # Sort by brand, then year
    summary = summary.sort_values(['brand', 'year_dir'])
    
    print(summary.to_string(index=False))
    print()
    
    # Summary statistics
    print("=" * 70)
    print("SUMMARY STATISTICS")
    print("=" * 70)
    print()
    
    valid_files = df[df['error'].isna() | (df['error'] == 'File not found')]
    found_files = df[df['error'] != 'File not found']
    
    print(f"Total brand-year combinations checked: {len(df)}")
    print(f"Files found: {len(found_files)}")
    print(f"Files not found: {len(df) - len(found_files)}")
    print()
    
    if len(found_files) > 0:
        print(f"Total rows across all files: {found_files['total_rows'].sum():,}")
        print(f"Total file size: {found_files['file_size_mb'].sum():.2f} MB")
        print()
        
        print("By brand:")
        brand_summary = found_files.groupby('brand').agg({
            'total_rows': 'sum',
            'file_size_mb': 'sum',
        }).sort_values('total_rows', ascending=False)
        print(brand_summary.to_string())
        print()
        
        print("By year directory:")
        year_summary = found_files.groupby('year_dir').agg({
            'total_rows': 'sum',
            'file_size_mb': 'sum',
        }).sort_values('total_rows', ascending=False)
        print(year_summary.to_string())
        print()
        
        # Date ranges
        date_files = found_files[found_files['min_date'].notna()]
        if len(date_files) > 0:
            overall_min = date_files['min_date'].min()
            overall_max = date_files['max_date'].max()
            print(f"Overall date range: {overall_min} to {overall_max}")
            print()
        
        # Full text availability
        has_text = found_files[found_files['has_full_text'] == True]
        print(f"Files with full text column: {len(has_text)} / {len(found_files)}")
        print()
    
    # Save to CSV
    output_path = PROJECT_ROOT / "data" / "processed" / "raw_data_inventory.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"✓ Saved detailed inventory to: {output_path}")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()

