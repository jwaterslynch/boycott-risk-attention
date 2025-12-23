#!/usr/bin/env python3
"""Quick verification script for Tesla integration setup."""

import pandas as pd
from pathlib import Path

root = Path("/Volumes/Jules Hardrive/active_projects/boycott-risk-attention")
processed = root / "data" / "processed"

print("=" * 60)
print("TESLA SETUP CHECK")
print("=" * 60)

# Check 1: Returns file
print("\n[1] Checking returns_brand_day...")
ret_files = list(processed.glob("returns_brand_day.*")) if processed.exists() else []
if ret_files:
    print(f"  ✓ Found: {ret_files[0].name}")
    try:
        df_ret = pd.read_parquet(ret_files[0]) if ret_files[0].suffix == ".parquet" else pd.read_csv(ret_files[0])
        brands = sorted(df_ret["brand"].str.lower().unique())
        print(f"  Brands: {brands}")
        has_tesla = "tesla" in brands
        print(f"  Has Tesla: {'✓ YES' if has_tesla else '✗ NO'}")
        if has_tesla:
            tesla_rows = df_ret[df_ret["brand"].str.lower() == "tesla"]
            print(f"  Tesla observations: {len(tesla_rows)}")
            if "date" in tesla_rows.columns:
                print(f"  Date range: {tesla_rows['date'].min()} to {tesla_rows['date'].max()}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    if processed.exists():
        available = [f.name for f in processed.iterdir() if f.is_file()][:10]
        print(f"  ✗ File not found. Available files: {available}")
    else:
        print(f"  ✗ Processed directory does not exist: {processed}")

# Check 2: Event list
print("\n[2] Checking event_list...")
evt_files = list(processed.glob("event_list.*")) if processed.exists() else []
if evt_files:
    print(f"  ✓ Found: {evt_files[0].name}")
    try:
        df_evt = pd.read_parquet(evt_files[0]) if evt_files[0].suffix == ".parquet" else pd.read_csv(evt_files[0])
        brands = sorted(df_evt["brand"].str.lower().unique())
        print(f"  Brands: {brands}")
        tesla_events = df_evt[df_evt["brand"].str.lower() == "tesla"]
        print(f"  Tesla events: {len(tesla_events)}")
        if len(tesla_events) > 0:
            print(f"  ✓ Tesla events found!")
            sample_cols = [c for c in ["brand", "event_id", "event_date"] if c in tesla_events.columns]
            if sample_cols:
                print(tesla_events[sample_cols].head())
        else:
            print("  ⚠️  No Tesla events yet - need to rebuild event list with Tesla")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    if processed.exists():
        available = [f.name for f in processed.iterdir() if f.is_file()][:10]
        print(f"  ✗ File not found. Available files: {available}")
    else:
        print(f"  ✗ Processed directory does not exist: {processed}")

# Check 3: Script file
print("\n[3] Checking tesla_event_study.py...")
script_path = root / "scripts" / "tesla_event_study.py"
if script_path.exists():
    print(f"  ✓ Script exists at {script_path}")
    print(f"  File size: {script_path.stat().st_size} bytes")
else:
    print(f"  ✗ Script not found at {script_path}")

# Check 4: Brand mapping
print("\n[4] Checking dim_brand_company.csv...")
brand_map = root / "config" / "dim_brand_company.csv"
if brand_map.exists():
    try:
        df_map = pd.read_csv(brand_map)
        has_tesla = "tesla" in df_map["brand"].str.lower().values
        print(f"  Has Tesla: {'✓ YES' if has_tesla else '✗ NO'}")
        if has_tesla:
            tesla_row = df_map[df_map["brand"].str.lower() == "tesla"]
            print(f"  Tesla mapping:")
            for col in df_map.columns:
                val = tesla_row[col].iloc[0] if len(tesla_row) > 0 else "N/A"
                print(f"    {col}: {val}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"  ✗ File not found at {brand_map}")

print("\n" + "=" * 60)
print("CHECK COMPLETE")
print("=" * 60)

