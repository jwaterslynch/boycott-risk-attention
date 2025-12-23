#!/usr/bin/env python3
"""Quick sanity check for RavenPack events CSV before loading."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"

try:
    import pandas as pd
    
    if not CSV_PATH.exists():
        print(f"❌ CSV not found at: {CSV_PATH}")
        sys.exit(1)
    
    print(f"Reading {CSV_PATH.name}...")
    df = pd.read_csv(CSV_PATH, nrows=10000)  # Sample first 10k rows
    
    print(f"\n✅ CSV loaded: {len(df):,} rows (sample)")
    print(f"   Columns: {len(df.columns)}")
    
    # Check required columns
    required = ['TIMESTAMP_UTC', 'RP_ENTITY_ID', 'ENTITY_RELEVANCE', 
               'EVENT_SIMILARITY_DAYS', 'EVENT_SENTIMENT']
    missing = [col for col in required if col not in df.columns]
    
    if missing:
        print(f"\n⚠️  Missing required columns: {missing}")
        print(f"   Available columns: {list(df.columns)[:15]}")
    else:
        print(f"\n✅ All required columns present")
    
    # Check date range
    if 'TIMESTAMP_UTC' in df.columns:
        df['TIMESTAMP_UTC'] = pd.to_datetime(df['TIMESTAMP_UTC'], errors='coerce')
        valid_dates = df['TIMESTAMP_UTC'].notna()
        if valid_dates.sum() > 0:
            print(f"\n📅 Date range: {df.loc[valid_dates, 'TIMESTAMP_UTC'].min()} to {df.loc[valid_dates, 'TIMESTAMP_UTC'].max()}")
        else:
            print(f"\n⚠️  No valid timestamps found")
    
    # Check entity IDs
    if 'RP_ENTITY_ID' in df.columns:
        unique_entities = df['RP_ENTITY_ID'].nunique()
        print(f"\n🏢 Unique entities: {unique_entities}")
        if unique_entities <= 10:
            print(f"   Entity IDs: {df['RP_ENTITY_ID'].unique().tolist()}")
        else:
            print(f"   First 10: {df['RP_ENTITY_ID'].unique()[:10].tolist()}")
    
    # Check relevance range
    if 'ENTITY_RELEVANCE' in df.columns:
        rel = df['ENTITY_RELEVANCE'].dropna()
        if len(rel) > 0:
            print(f"\n📊 ENTITY_RELEVANCE range: {rel.min():.0f} to {rel.max():.0f} (mean: {rel.mean():.1f})")
    
    print(f"\n✅ CSV looks good! Ready to load with:")
    print(f"   python scripts/load_ravenpack_events_from_csv.py")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
