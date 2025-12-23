#!/usr/bin/env python3
"""RavenPack Data Quality Audit - Before trusting linkage results."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

RAVENPACK_DIR = PROJECT_ROOT / "data" / "raw" / "ravenpack"

# Brand name mapping
BRAND_MAPPING = {
    'Starbucks Corp.': 'starbucks',
    'Chipotle Mexican Grill Inc.': 'chipotle',
    "The Wendy's Co.": 'wendy',
    'Krispy Kreme Inc.': 'krispykreme',
    'Tesla Inc.': 'tesla',
}


def audit_file(filepath):
    """Audit a single RavenPack file."""
    print(f"\n{'='*70}")
    print(f"FILE: {filepath.name}")
    print(f"{'='*70}")
    
    # File size
    size_mb = filepath.stat().st_size / (1024 * 1024)
    print(f"Size: {size_mb:.2f} MB")
    
    # Load file
    print("Loading...", end=" ", flush=True)
    try:
        df = pd.read_csv(filepath, low_memory=False)
        print(f"✓ {len(df):,} rows")
    except Exception as e:
        print(f"✗ Error: {e}")
        return None
    
    # Basic info
    print(f"\nColumns ({len(df.columns)}):")
    for i, col in enumerate(df.columns, 1):
        null_pct = 100 * df[col].isna().sum() / len(df)
        print(f"  {i:2d}. {col:40s} - {null_pct:>6.2f}% null")
    
    # Date range
    if 'TIMESTAMP_UTC' in df.columns:
        df['timestamp'] = pd.to_datetime(df['TIMESTAMP_UTC'], errors='coerce')
        date_range = df['timestamp'].dropna()
        if len(date_range) > 0:
            print(f"\nDate range: {date_range.min()} to {date_range.max()}")
            print(f"  Total days: {(date_range.max() - date_range.min()).days}")
    
    # Entity names
    if 'ENTITY_NAME' in df.columns:
        print(f"\nEntity names ({df['ENTITY_NAME'].nunique()} unique):")
        entity_counts = df['ENTITY_NAME'].value_counts()
        for entity, count in entity_counts.head(10).items():
            print(f"  {entity:40s}: {count:>8,} events")
        if len(entity_counts) > 10:
            print(f"  ... and {len(entity_counts) - 10} more")
    
    # Event types
    if 'TYPE' in df.columns:
        print(f"\nEvent types ({df['TYPE'].nunique()} unique):")
        type_counts = df['TYPE'].value_counts()
        for event_type, count in type_counts.head(10).items():
            print(f"  {event_type:40s}: {count:>8,} events")
        if len(type_counts) > 10:
            print(f"  ... and {len(type_counts) - 10} more")
    
    # Check for our brands
    if 'ENTITY_NAME' in df.columns:
        our_brands = [k for k in BRAND_MAPPING.keys()]
        brand_events = df[df['ENTITY_NAME'].isin(our_brands)].copy()
        
        if len(brand_events) > 0:
            print(f"\nOur brands found: {len(brand_events):,} events")
            print("\nEvents by brand:")
            for entity in our_brands:
                count = len(brand_events[brand_events['ENTITY_NAME'] == entity])
                if count > 0:
                    print(f"  {entity:40s}: {count:>8,} events")
        else:
            print("\n⚠️  No events found for our brands!")
    
    return df


def sample_events(df, brand_entity_name, n=10):
    """Sample events for a specific brand."""
    if df is None or 'ENTITY_NAME' not in df.columns:
        return None
    
    brand_events = df[df['ENTITY_NAME'] == brand_entity_name].copy()
    
    if len(brand_events) == 0:
        return None
    
    # Sample
    sample = brand_events.sample(n=min(n, len(brand_events)), random_state=42)
    
    return sample


def check_data_quality(df):
    """Check data quality metrics."""
    if df is None:
        return
    
    print(f"\n{'='*70}")
    print("DATA QUALITY CHECKS")
    print(f"{'='*70}")
    
    # Key fields
    key_fields = ['TIMESTAMP_UTC', 'ENTITY_NAME', 'TITLE', 'EVENT_TEXT', 'TYPE']
    
    print("\nMissing data in key fields:")
    for field in key_fields:
        if field in df.columns:
            null_count = df[field].isna().sum()
            null_pct = 100 * null_count / len(df)
            print(f"  {field:20s}: {null_count:>8,} ({null_pct:>6.2f}%)")
    
    # Duplicates
    if 'RP_DOCUMENT_ID' in df.columns:
        duplicates = df['RP_DOCUMENT_ID'].duplicated().sum()
        print(f"\nDuplicate document IDs: {duplicates:,}")
    
    # Relevance
    if 'ENTITY_RELEVANCE' in df.columns:
        print(f"\nEntity relevance distribution:")
        relevance = df['ENTITY_RELEVANCE'].dropna()
        if len(relevance) > 0:
            print(f"  Mean: {relevance.mean():.2f}")
            print(f"  Min:  {relevance.min():.2f}")
            print(f"  Max:  {relevance.max():.2f}")
            print(f"  <50:  {(relevance < 50).sum():,} events")
            print(f"  ≥50:  {(relevance >= 50).sum():,} events")
            print(f"  ≥90:  {(relevance >= 90).sum():,} events")


def main():
    """Run comprehensive RavenPack audit."""
    print("=" * 70)
    print("RAVENPACK DATA QUALITY AUDIT")
    print("=" * 70)
    print()
    
    # 1. List files
    print("1. FILE INVENTORY")
    print("-" * 70)
    
    if not RAVENPACK_DIR.exists():
        print(f"✗ Directory not found: {RAVENPACK_DIR}")
        return
    
    files = list(RAVENPACK_DIR.glob("*.csv")) + list(RAVENPACK_DIR.glob("*.parquet"))
    
    if len(files) == 0:
        print(f"✗ No CSV or Parquet files found in {RAVENPACK_DIR}")
        return
    
    print(f"Found {len(files)} file(s):")
    for filepath in sorted(files):
        size_mb = filepath.stat().st_size / (1024 * 1024)
        mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
        print(f"  {filepath.name:50s} - {size_mb:>8.2f} MB - {mtime.strftime('%Y-%m-%d %H:%M')}")
    
    # 2. Audit each file
    print("\n\n2. FILE DETAILS")
    print("-" * 70)
    
    all_dfs = {}
    for filepath in sorted(files):
        df = audit_file(filepath)
        if df is not None:
            all_dfs[filepath.name] = df
    
    # 3. Combined analysis (if multiple files)
    if len(all_dfs) > 1:
        print(f"\n\n3. COMBINED ANALYSIS")
        print("-" * 70)
        
        # Combine all dataframes
        combined = pd.concat(all_dfs.values(), ignore_index=True)
        print(f"Total events across all files: {len(combined):,}")
        
        # Check for our brands
        our_brands = [k for k in BRAND_MAPPING.keys()]
        brand_events = combined[combined['ENTITY_NAME'].isin(our_brands)].copy()
        
        print(f"\nOur brands: {len(brand_events):,} events")
        for entity in our_brands:
            count = len(brand_events[brand_events['ENTITY_NAME'] == entity])
            if count > 0:
                print(f"  {entity:40s}: {count:>8,} events")
        
        check_data_quality(combined)
        
        # 4. Sample events for each brand
        print(f"\n\n4. SAMPLE EVENTS (10 per brand)")
        print("-" * 70)
        
        for entity in our_brands:
            sample = sample_events(combined, entity, n=10)
            if sample is not None and len(sample) > 0:
                print(f"\n{entity} ({len(sample)} samples):")
                for idx, row in sample.iterrows():
                    timestamp = row.get('TIMESTAMP_UTC', 'N/A')
                    title = str(row.get('TITLE', 'N/A'))[:80] if pd.notna(row.get('TITLE')) else 'N/A'
                    event_type = row.get('TYPE', 'N/A')
                    relevance = row.get('ENTITY_RELEVANCE', 'N/A')
                    print(f"  [{timestamp}] [{event_type}] [{relevance}] {title}...")
    
    # If single file, use it
    elif len(all_dfs) == 1:
        df = list(all_dfs.values())[0]
        check_data_quality(df)
        
        # Sample events
        print(f"\n\n4. SAMPLE EVENTS (10 per brand)")
        print("-" * 70)
        
        our_brands = [k for k in BRAND_MAPPING.keys()]
        for entity in our_brands:
            sample = sample_events(df, entity, n=10)
            if sample is not None and len(sample) > 0:
                print(f"\n{entity} ({len(sample)} samples):")
                for idx, row in sample.iterrows():
                    timestamp = row.get('TIMESTAMP_UTC', 'N/A')
                    title = str(row.get('TITLE', 'N/A'))[:80] if pd.notna(row.get('TITLE')) else 'N/A'
                    event_type = row.get('TYPE', 'N/A')
                    relevance = row.get('ENTITY_RELEVANCE', 'N/A')
                    print(f"  [{timestamp}] [{event_type}] [{relevance}] {title}...")
    
    print("\n" + "=" * 70)
    print("AUDIT COMPLETE")
    print("=" * 70)


if __name__ == '__main__':
    main()

