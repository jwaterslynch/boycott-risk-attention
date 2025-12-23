#!/usr/bin/env python3
"""Step 1.3: Check nulls and missing data in raw Brandwatch CSVs."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

CSV_BASE = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Canonical directories only (exclude 2021_py and 2021_ss)
CANONICAL_DIRS = {
    '2020 (1)': 2020,
    '2021': 2021,
    '2022': 2022,
    'Brandwatch 2023': 2023
}

BRANDS = ['Starbucks', 'Chipotle', 'Wendy', 'Krispy Kreme', 'Deliveroo']


def check_key_columns(df, brand, year_dir):
    """Check data quality for key columns."""
    stats = {
        'brand': brand.lower(),
        'year_dir': year_dir,
        'year': CANONICAL_DIRS.get(year_dir, None),
        'total_rows': len(df),
    }
    
    # Full Text
    if 'Full Text' in df.columns:
        full_text = df['Full Text']
        stats['full_text_null'] = full_text.isna().sum()
        stats['full_text_empty'] = (full_text.fillna('').astype(str).str.strip() == '').sum()
        stats['full_text_missing_pct'] = round(100 * (stats['full_text_null'] + stats['full_text_empty']) / len(df), 2)
    else:
        stats['full_text_null'] = None
        stats['full_text_empty'] = None
        stats['full_text_missing_pct'] = None
    
    # Date
    if 'Date' in df.columns:
        date_col = df['Date']
        stats['date_null'] = date_col.isna().sum()
        
        # Try to parse dates
        parsed = pd.to_datetime(date_col, errors='coerce')
        stats['date_unparseable'] = parsed.isna().sum() - stats['date_null']
        stats['date_missing_pct'] = round(100 * (stats['date_null'] + stats['date_unparseable']) / len(df), 2)
        
        # Date range
        valid_dates = parsed.dropna()
        if len(valid_dates) > 0:
            stats['date_min'] = valid_dates.min()
            stats['date_max'] = valid_dates.max()
        else:
            stats['date_min'] = None
            stats['date_max'] = None
    else:
        stats['date_null'] = None
        stats['date_unparseable'] = None
        stats['date_missing_pct'] = None
        stats['date_min'] = None
        stats['date_max'] = None
    
    # Url
    if 'Url' in df.columns:
        url_col = df['Url']
        stats['url_null'] = url_col.isna().sum()
        stats['url_empty'] = (url_col.fillna('').astype(str).str.strip() == '').sum()
        stats['url_missing_pct'] = round(100 * (stats['url_null'] + stats['url_empty']) / len(df), 2)
    else:
        stats['url_null'] = None
        stats['url_empty'] = None
        stats['url_missing_pct'] = None
    
    # Page Type
    if 'Page Type' in df.columns:
        page_type = df['Page Type']
        stats['page_type_null'] = page_type.isna().sum()
        stats['page_type_missing_pct'] = round(100 * stats['page_type_null'] / len(df), 2)
    else:
        stats['page_type_null'] = None
        stats['page_type_missing_pct'] = None
    
    # Country Code
    if 'Country Code' in df.columns:
        country = df['Country Code']
        stats['country_code_null'] = country.isna().sum()
        stats['country_code_missing_pct'] = round(100 * stats['country_code_null'] / len(df), 2)
    else:
        stats['country_code_null'] = None
        stats['country_code_missing_pct'] = None
    
    # Sentiment
    if 'Sentiment' in df.columns:
        sentiment = df['Sentiment']
        stats['sentiment_null'] = sentiment.isna().sum()
        stats['sentiment_missing_pct'] = round(100 * stats['sentiment_null'] / len(df), 2)
        
        # Sentiment distribution
        sentiment_counts = sentiment.value_counts()
        stats['sentiment_positive'] = sentiment_counts.get('positive', 0)
        stats['sentiment_negative'] = sentiment_counts.get('negative', 0)
        stats['sentiment_neutral'] = sentiment_counts.get('neutral', 0)
    else:
        stats['sentiment_null'] = None
        stats['sentiment_missing_pct'] = None
        stats['sentiment_positive'] = None
        stats['sentiment_negative'] = None
        stats['sentiment_neutral'] = None
    
    return stats


def main():
    """Check data quality for all brand-year files."""
    print("=" * 70)
    print("STEP 1.3: DATA QUALITY CHECK")
    print("=" * 70)
    print()
    print("Checking canonical directories only:")
    for dir_name in CANONICAL_DIRS.keys():
        print(f"  - {dir_name}")
    print()
    
    all_stats = []
    
    for year_dir, year in CANONICAL_DIRS.items():
        print(f"Processing {year_dir} ({year})...")
        
        for brand in BRANDS:
            csv_file = CSV_BASE / year_dir / f"{brand}.csv"
            
            if csv_file.exists():
                print(f"  {brand}...", end=" ", flush=True)
                try:
                    # Load in chunks to handle large files
                    chunks = []
                    for chunk in pd.read_csv(csv_file, chunksize=50000, low_memory=False):
                        chunks.append(chunk)
                    
                    df = pd.concat(chunks, ignore_index=True)
                    
                    # Check quality
                    stats = check_key_columns(df, brand, year_dir)
                    all_stats.append(stats)
                    
                    print(f"✓ {len(df):,} rows")
                    
                except Exception as e:
                    print(f"✗ ERROR: {e}")
                    all_stats.append({
                        'brand': brand.lower(),
                        'year_dir': year_dir,
                        'year': year,
                        'total_rows': 0,
                        'error': str(e)
                    })
            else:
                print(f"  {brand}... NOT FOUND")
    
    # Create summary DataFrame
    df_stats = pd.DataFrame(all_stats)
    
    # Save detailed report
    output_csv = OUTPUT_DIR / "data_quality_report.csv"
    df_stats.to_csv(output_csv, index=False)
    print()
    print(f"✓ Saved detailed report to: {output_csv}")
    print()
    
    # Create human-readable summary
    create_summary_report(df_stats)
    
    # Print summary table
    print("=" * 70)
    print("DATA QUALITY SUMMARY TABLE")
    print("=" * 70)
    print()
    
    display_cols = [
        'brand', 'year', 'total_rows', 
        'full_text_missing_pct', 'date_missing_pct', 
        'url_missing_pct', 'page_type_missing_pct',
        'country_code_missing_pct', 'sentiment_missing_pct'
    ]
    
    display_cols = [c for c in display_cols if c in df_stats.columns]
    summary = df_stats[display_cols].copy()
    
    # Format percentages
    for col in summary.columns:
        if 'pct' in col:
            summary[col] = summary[col].apply(lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A")
    
    print(summary.to_string(index=False))
    print()
    
    # Overall statistics
    print("=" * 70)
    print("OVERALL STATISTICS")
    print("=" * 70)
    print()
    
    total_rows = df_stats['total_rows'].sum()
    print(f"Total rows across all files: {total_rows:,}")
    print()
    
    # Overall missing rates
    if 'full_text_missing_pct' in df_stats.columns:
        avg_full_text = df_stats['full_text_missing_pct'].mean()
        print(f"Average Full Text missing: {avg_full_text:.2f}%")
    
    if 'date_missing_pct' in df_stats.columns:
        avg_date = df_stats['date_missing_pct'].mean()
        print(f"Average Date missing: {avg_date:.2f}%")
    
    if 'url_missing_pct' in df_stats.columns:
        avg_url = df_stats['url_missing_pct'].mean()
        print(f"Average URL missing: {avg_url:.2f}%")
    
    print()
    print("=" * 70)


def create_summary_report(df_stats):
    """Create human-readable summary report."""
    report_path = OUTPUT_DIR / "DATA_QUALITY_REPORT.md"
    
    total_rows = df_stats['total_rows'].sum()
    
    # Calculate overall missing rates
    overall_stats = {}
    for col in ['full_text_missing_pct', 'date_missing_pct', 'url_missing_pct', 
                'page_type_missing_pct', 'country_code_missing_pct', 'sentiment_missing_pct']:
        if col in df_stats.columns:
            overall_stats[col] = df_stats[col].mean()
    
    # Find anomalous brand-years (>10% missing)
    anomalies = []
    if 'full_text_missing_pct' in df_stats.columns:
        high_missing = df_stats[df_stats['full_text_missing_pct'] > 10]
        if len(high_missing) > 0:
            anomalies.append("Full Text missing >10%")
    
    if 'date_missing_pct' in df_stats.columns:
        high_missing = df_stats[df_stats['date_missing_pct'] > 10]
        if len(high_missing) > 0:
            anomalies.append("Date missing >10%")
    
    report = f"""# Data Quality Report

**Date:** {datetime.now().strftime('%Y-%m-%d')}  
**Step:** 1.3 - Check nulls and missing data

---

## OVERVIEW

**Total Posts:** {total_rows:,}  
**Brands:** {df_stats['brand'].nunique()}  
**Years:** {df_stats['year'].min():.0f} - {df_stats['year'].max():.0f}

---

## OVERALL MISSING RATES

"""
    
    for col, avg in overall_stats.items():
        field_name = col.replace('_missing_pct', '').replace('_', ' ').title()
        report += f"- **{field_name}:** {avg:.2f}% missing\n"
    
    report += f"""
---

## ANOMALIES

"""
    
    if anomalies:
        for anomaly in anomalies:
            report += f"- ⚠️  {anomaly}\n"
    else:
        report += "- ✅ No major anomalies detected (all missing rates < 10%)\n"
    
    report += f"""
---

## DATA USABILITY ASSESSMENT

"""
    
    # Assess usability
    critical_fields_ok = True
    if overall_stats.get('full_text_missing_pct', 100) > 5:
        critical_fields_ok = False
        report += "- ⚠️  **Full Text missing rate > 5%** - May impact classifier\n"
    
    if overall_stats.get('date_missing_pct', 100) > 5:
        critical_fields_ok = False
        report += "- ⚠️  **Date missing rate > 5%** - May impact time series\n"
    
    if critical_fields_ok:
        report += "- ✅ **Critical fields (Full Text, Date) have low missing rates**\n"
        report += "- ✅ **Data is usable for analysis**\n"
    else:
        report += "- ⚠️  **Review anomalies before proceeding**\n"
    
    report += f"""
---

## DETAILED BREAKDOWN

See `data_quality_report.csv` for brand-year level details.

---

## NEXT STEPS

1. ✅ Review this report
2. ⏳ If data quality is acceptable, proceed to Phase 2 (Deduplication)
3. ⏳ If anomalies found, investigate specific brand-years

---

**END OF DATA QUALITY REPORT**
"""
    
    report_path.write_text(report)
    print(f"✓ Saved summary report to: {report_path}")


if __name__ == "__main__":
    main()

