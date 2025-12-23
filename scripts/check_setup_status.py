#!/usr/bin/env python3
"""Check setup status for RavenPack integration."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

def check_status() -> None:
    """Check what's ready and what's missing."""
    print("=" * 70)
    print("BOYCOTT-RISK-ATTENTION SETUP STATUS")
    print("=" * 70)
    print()

    # Check 1: dim_brand_company.csv with rp_entity_id
    print("1. Dimension Mapping (config/dim_brand_company.csv)")
    dim_path = PROJECT_ROOT / "config" / "dim_brand_company.csv"
    if dim_path.exists():
        dim = pd.read_csv(dim_path)
        brands_with_rp_id = dim[dim['rp_entity_id'].notna() & (dim['rp_entity_id'].str.strip() != '')]
        total_brands = len(dim)
        filled = len(brands_with_rp_id)
        
        if filled == total_brands:
            print(f"   ✅ All {total_brands} brands have rp_entity_id")
            print(f"   Brands: {', '.join(brands_with_rp_id['brand'].tolist())}")
        else:
            print(f"   ⚠️  Only {filled}/{total_brands} brands have rp_entity_id")
            missing = dim[dim['rp_entity_id'].isna() | (dim['rp_entity_id'].str.strip() == '')]
            print(f"   Missing: {', '.join(missing['brand'].tolist())}")
    else:
        print("   ❌ dim_brand_company.csv not found")
    print()

    # Check 2: RavenPack CSV export
    print("2. RavenPack Events CSV")
    rp_csv = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_5brands_2019_2024.csv"
    if rp_csv.exists():
        size_mb = rp_csv.stat().st_size / (1024 * 1024)
        print(f"   ✅ CSV found: {rp_csv.name} ({size_mb:.1f} MB)")
        
        # Try to peek at columns
        try:
            sample = pd.read_csv(rp_csv, nrows=5)
            required_cols = ['TIMESTAMP_UTC', 'RP_ENTITY_ID', 'ENTITY_RELEVANCE', 
                           'EVENT_SIMILARITY_DAYS', 'EVENT_SENTIMENT']
            found_cols = [col for col in required_cols if col in sample.columns]
            if len(found_cols) == len(required_cols):
                print(f"   ✅ All required columns present")
            else:
                missing = set(required_cols) - set(found_cols)
                print(f"   ⚠️  Missing columns: {', '.join(missing)}")
                print(f"   Found columns: {', '.join(sample.columns[:10].tolist())}...")
        except Exception as e:
            print(f"   ⚠️  Could not read CSV: {e}")
    else:
        print(f"   ❌ CSV not found at: {rp_csv}")
        print(f"   Expected location: data/raw/ravenpack/events_5brands_2019_2024.csv")
    print()

    # Check 3: Database tables
    print("3. Database Tables")
    try:
        from boycott_risk.brandwatch.connect import connect_brandwatch
        con = connect_brandwatch()
        
        # Check silver.rp_events
        try:
            result = con.execute("SELECT COUNT(*) as n FROM silver.rp_events").df()
            n_rows = result['n'].iloc[0]
            if n_rows > 0:
                print(f"   ✅ silver.rp_events: {n_rows:,} rows")
            else:
                print(f"   ⚠️  silver.rp_events: exists but empty")
        except Exception:
            print(f"   ❌ silver.rp_events: table does not exist")
            print(f"      Run: python scripts/load_ravenpack_events_from_csv.py")
        
        # Check gold.weekly_panel
        try:
            result = con.execute("SELECT COUNT(*) as n FROM gold.weekly_panel").df()
            n_rows = result['n'].iloc[0]
            print(f"   ✅ gold.weekly_panel: {n_rows:,} rows")
        except Exception:
            print(f"   ⚠️  gold.weekly_panel: table does not exist")
        
        con.close()
    except Exception as e:
        print(f"   ❌ Could not connect to database: {e}")
    print()

    # Check 4: Processed outputs
    print("4. Processed Outputs")
    processed_dir = PROJECT_ROOT / "data" / "processed"
    outputs = {
        "boycott_events_all_brands.parquet": "Boycott events panel",
        "ravenpack_weekly_events.parquet": "RavenPack weekly events",
        "combined_boycott_news_panel.parquet": "Combined panel",
    }
    
    for filename, description in outputs.items():
        path = processed_dir / filename
        if path.exists():
            size_kb = path.stat().st_size / 1024
            print(f"   ✅ {description}: {filename} ({size_kb:.1f} KB)")
        else:
            print(f"   ❌ {description}: {filename} not found")
    print()

    # Summary
    print("=" * 70)
    print("NEXT ACTIONS:")
    print("=" * 70)
    
    if filled < total_brands:
        print("1. Fill in rp_entity_id in config/dim_brand_company.csv")
    
    if not rp_csv.exists():
        print("2. Export RavenPack events CSV to data/raw/ravenpack/events_5brands_2019_2024.csv")
    
    try:
        con = connect_brandwatch()
        con.execute("SELECT 1 FROM silver.rp_events LIMIT 1")
        con.close()
        rp_loaded = True
    except:
        rp_loaded = False
    
    if not rp_loaded:
        print("3. Run: python scripts/load_ravenpack_events_from_csv.py")
        print("4. Run: python scripts/build_ravenpack_weekly_events.py")
        print("5. Run: python scripts/build_combined_boycott_news_panel.py")
    elif not (processed_dir / "combined_boycott_news_panel.parquet").exists():
        print("3. Run: python scripts/build_ravenpack_weekly_events.py")
        print("4. Run: python scripts/build_combined_boycott_news_panel.py")
    else:
        print("✅ All set! You can start analyzing the combined panel.")
    print()

if __name__ == "__main__":
    check_status()

