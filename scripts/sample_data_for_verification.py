#!/usr/bin/env python3
"""Sample raw data for verification before fixing calculations."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import duckdb
from datetime import datetime

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def sample_boycott_posts(con: duckdb.DuckDBConnection, n_per_brand: int = 5) -> pd.DataFrame:
    """Sample boycott-flagged posts from Brandwatch."""
    
    # Note: Full text is not in silver.brandwatch_mentions
    # We need to access raw CSVs or check if there's another table
    
    # First, check what tables/views are available
    tables = con.execute("SHOW TABLES").df()
    print("Available tables/views:")
    print(tables)
    print()
    
    # Try to get posts with boycott flag
    query = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        is_boycott,
        url,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE is_boycott = TRUE
    ORDER BY RANDOM()
    LIMIT 100
    """
    
    posts = con.execute(query).df()
    
    # Stratify by brand
    samples = []
    for brand in ['starbucks', 'chipotle', 'wendy', 'krispy kreme']:
        brand_posts = posts[posts['brand'] == brand]
        if len(brand_posts) > 0:
            # For Starbucks, try to get some from Gaza period
            if brand == 'starbucks':
                gaza_posts = brand_posts[
                    (pd.to_datetime(brand_posts['date']) >= '2023-10-15') &
                    (pd.to_datetime(brand_posts['date']) <= '2023-11-15')
                ]
                if len(gaza_posts) >= 3:
                    samples.append(gaza_posts.head(3))
                    remaining = brand_posts[~brand_posts.index.isin(gaza_posts.head(3).index)]
                    samples.append(remaining.head(n_per_brand - 3))
                else:
                    samples.append(brand_posts.head(n_per_brand))
            # For Wendy's, try to get some from June 2021
            elif brand == 'wendy':
                june_posts = brand_posts[
                    (pd.to_datetime(brand_posts['date']) >= '2021-06-01') &
                    (pd.to_datetime(brand_posts['date']) <= '2021-06-30')
                ]
                if len(june_posts) >= 3:
                    samples.append(june_posts.head(3))
                    remaining = brand_posts[~brand_posts.index.isin(june_posts.head(3).index)]
                    samples.append(remaining.head(n_per_brand - 3))
                else:
                    samples.append(brand_posts.head(n_per_brand))
            else:
                samples.append(brand_posts.head(n_per_brand))
    
    if samples:
        result = pd.concat(samples, ignore_index=True)
        result['date'] = pd.to_datetime(result['date'])
        return result
    else:
        return pd.DataFrame()


def sample_non_boycott_posts(con: duckdb.DuckDBConnection, n: int = 10) -> pd.DataFrame:
    """Sample posts NOT flagged as boycott from high-boycott weeks."""
    
    # Get high-boycott weeks
    query = """
    WITH boycott_weeks AS (
        SELECT 
            brand,
            week_start,
            boycott_mentions
        FROM gold.weekly_panel
        WHERE boycott_mentions >= 50
        ORDER BY boycott_mentions DESC
        LIMIT 20
    )
    SELECT DISTINCT brand, week_start
    FROM boycott_weeks
    """
    
    boycott_weeks = con.execute(query).df()
    
    # Sample non-boycott posts from these weeks
    samples = []
    for _, week in boycott_weeks.iterrows():
        brand = week['brand']
        week_start = pd.to_datetime(week['week_start'])
        week_end = week_start + pd.Timedelta(days=7)
        
        query = f"""
        SELECT 
            brand,
            ts as date,
            page_type as platform,
            is_boycott,
            url,
            sentiment
        FROM silver.brandwatch_mentions
        WHERE brand = '{brand}'
          AND is_boycott = FALSE
          AND ts >= '{week_start}'
          AND ts < '{week_end}'
        ORDER BY RANDOM()
        LIMIT 2
        """
        
        posts = con.execute(query).df()
        if len(posts) > 0:
            samples.append(posts)
        
        if len(samples) * 2 >= n:
            break
    
    if samples:
        result = pd.concat(samples, ignore_index=True).head(n)
        result['date'] = pd.to_datetime(result['date'])
        return result
    else:
        return pd.DataFrame()


def sample_ravenpack_events(n_per_brand: int = 5) -> pd.DataFrame:
    """Sample RavenPack events."""
    
    rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    if not rp_path.exists():
        print(f"⚠️  RavenPack file not found: {rp_path}")
        return pd.DataFrame()
    
    # Load in chunks to avoid memory issues
    print("Loading RavenPack data...")
    rp = pd.read_csv(rp_path, low_memory=False, nrows=50000)  # Sample first 50k rows
    
    # Map entity IDs to brands
    entity_map = {
        '3CBA2A': 'starbucks',
        'A63820': 'chipotle',
        '71E2EF': 'wendy',
        '88B4EB': 'krispy kreme',
    }
    
    rp['brand'] = rp['RP_ENTITY_ID'].map(entity_map)
    rp = rp[rp['brand'].notna()]
    
    # Sample by brand
    samples = []
    for brand in ['starbucks', 'chipotle', 'wendy']:
        brand_events = rp[rp['brand'] == brand]
        if len(brand_events) > 0:
            samples.append(brand_events.sample(min(n_per_brand, len(brand_events))))
    
    if samples:
        result = pd.concat(samples, ignore_index=True)
        result['TIMESTAMP_UTC'] = pd.to_datetime(result['TIMESTAMP_UTC'], errors='coerce')
        return result
    else:
        return pd.DataFrame()


def sample_returns(n: int = 10) -> pd.DataFrame:
    """Sample stock returns."""
    
    returns_path = PROJECT_ROOT / "data" / "processed" / "returns_brand_day.parquet"
    
    if not returns_path.exists():
        print(f"⚠️  Returns file not found: {returns_path}")
        return pd.DataFrame()
    
    returns = pd.read_parquet(returns_path)
    
    # Exclude Deliveroo and Tesla
    returns = returns[~returns['brand'].isin(['deliveroo', 'tesla'])]
    
    # Sample random days
    sample = returns.sample(min(n, len(returns)))
    
    return sample


def starbucks_gaza_week() -> dict:
    """Deep dive into Starbucks Gaza week (Oct 29 - Nov 5, 2023)."""
    
    result = {}
    
    # Brandwatch posts
    con = connect_brandwatch(read_only=True)
    
    query = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        is_boycott,
        url,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND ts >= '2023-10-29'
      AND ts < '2023-11-06'
      AND is_boycott = TRUE
    ORDER BY ts
    LIMIT 20
    """
    
    posts = con.execute(query).df()
    posts['date'] = pd.to_datetime(posts['date'])
    result['boycott_posts'] = posts
    
    # Non-boycott posts from same week
    query = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        is_boycott,
        url,
        sentiment
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND ts >= '2023-10-29'
      AND ts < '2023-11-06'
      AND is_boycott = FALSE
    ORDER BY RANDOM()
    LIMIT 10
    """
    
    non_boycott = con.execute(query).df()
    non_boycott['date'] = pd.to_datetime(non_boycott['date'])
    result['non_boycott_posts'] = non_boycott
    
    con.close()
    
    # RavenPack events
    rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    if rp_path.exists():
        rp = pd.read_csv(rp_path, low_memory=False)
        rp['TIMESTAMP_UTC'] = pd.to_datetime(rp['TIMESTAMP_UTC'], errors='coerce')
        
        starbucks_rp = rp[
            (rp['RP_ENTITY_ID'] == '3CBA2A') &
            (rp['TIMESTAMP_UTC'] >= '2023-10-25') &
            (rp['TIMESTAMP_UTC'] <= '2023-11-05')
        ].copy()
        
        result['ravenpack_events'] = starbucks_rp
    else:
        result['ravenpack_events'] = pd.DataFrame()
    
    # Stock returns
    returns_path = PROJECT_ROOT / "data" / "processed" / "returns_brand_day.parquet"
    
    if returns_path.exists():
        returns = pd.read_parquet(returns_path)
        starbucks_returns = returns[
            (returns['brand'] == 'starbucks') &
            (returns['date'] >= '2023-10-25') &
            (returns['date'] <= '2023-11-10')
        ].copy()
        
        result['returns'] = starbucks_returns
    else:
        result['returns'] = pd.DataFrame()
    
    return result


def main():
    """Run all sampling tasks."""
    
    print("=" * 70)
    print("DATA SAMPLING FOR VERIFICATION")
    print("=" * 70)
    print()
    
    # 1. Brandwatch boycott posts
    print("1. Sampling Brandwatch boycott-flagged posts...")
    print("-" * 70)
    con = connect_brandwatch(read_only=True)
    boycott_posts = sample_boycott_posts(con, n_per_brand=5)
    con.close()
    
    if len(boycott_posts) > 0:
        print(f"Found {len(boycott_posts)} boycott-flagged posts")
        print()
        print("Sample boycott posts:")
        for idx, row in boycott_posts.iterrows():
            print(f"\n  Post {idx+1}:")
            print(f"    Brand: {row['brand']}")
            print(f"    Date: {row['date']}")
            print(f"    Platform: {row['platform']}")
            print(f"    URL: {row['url']}")
            print(f"    Sentiment: {row['sentiment']}")
            print(f"    Language: {row.get('language', 'N/A')}")
            print(f"    Country: {row.get('country_code', 'N/A')}")
            print(f"    ⚠️  Note: Full text not in database - need to check raw CSVs")
    else:
        print("  ⚠️  No boycott posts found")
    print()
    
    # 2. Non-boycott posts from boycott weeks
    print("2. Sampling non-boycott posts from high-boycott weeks...")
    print("-" * 70)
    con = connect_brandwatch(read_only=True)
    non_boycott_posts = sample_non_boycott_posts(con, n=10)
    con.close()
    
    if len(non_boycott_posts) > 0:
        print(f"Found {len(non_boycott_posts)} non-boycott posts from boycott weeks")
        print()
        print("Sample non-boycott posts:")
        for idx, row in non_boycott_posts.head(5).iterrows():
            print(f"\n  Post {idx+1}:")
            print(f"    Brand: {row['brand']}")
            print(f"    Date: {row['date']}")
            print(f"    Platform: {row['platform']}")
            print(f"    URL: {row['url']}")
            print(f"    ⚠️  Note: Full text not in database - need to check raw CSVs")
    else:
        print("  ⚠️  No non-boycott posts found")
    print()
    
    # 3. RavenPack events
    print("3. Sampling RavenPack events...")
    print("-" * 70)
    rp_events = sample_ravenpack_events(n_per_brand=5)
    
    if len(rp_events) > 0:
        print(f"Found {len(rp_events)} RavenPack events")
        print()
        print("Sample RavenPack events:")
        for idx, row in rp_events.iterrows():
            print(f"\n  Event {idx+1}:")
            print(f"    Brand: {row['brand']}")
            print(f"    Date: {row['TIMESTAMP_UTC']}")
            print(f"    Title: {str(row.get('TITLE', 'N/A'))[:100]}")
            print(f"    Event Text: {str(row.get('EVENT_TEXT', 'N/A'))[:200]}")
            print(f"    Type: {row.get('TYPE', 'N/A')}")
            print(f"    Topic: {row.get('TOPIC', 'N/A')}")
            print(f"    Relevance: {row.get('RELEVANCE_SCORE', 'N/A')}")
    else:
        print("  ⚠️  No RavenPack events found")
    print()
    
    # 4. Stock returns
    print("4. Sampling stock returns...")
    print("-" * 70)
    returns = sample_returns(n=10)
    
    if len(returns) > 0:
        print(f"Found {len(returns)} return samples")
        print()
        print("Sample returns:")
        print(returns[['brand', 'date', 'ric', 'close', 'ret', 'ret_simple']].to_string(index=False))
        print()
        print("⚠️  Note: Cross-check 2-3 of these against Yahoo Finance")
    else:
        print("  ⚠️  No returns found")
    print()
    
    # 5. Starbucks Gaza week
    print("5. Starbucks Gaza week deep dive (Oct 29 - Nov 5, 2023)...")
    print("-" * 70)
    gaza_data = starbucks_gaza_week()
    
    print(f"Boycott-flagged posts: {len(gaza_data['boycott_posts'])}")
    if len(gaza_data['boycott_posts']) > 0:
        print("\n  Sample boycott posts:")
        for idx, row in gaza_data['boycott_posts'].head(5).iterrows():
            print(f"    {row['date'].date()} | {row['platform']} | {row['url']}")
    
    print(f"\nNon-boycott posts: {len(gaza_data['non_boycott_posts'])}")
    
    print(f"\nRavenPack events: {len(gaza_data['ravenpack_events'])}")
    if len(gaza_data['ravenpack_events']) > 0:
        print("\n  Sample RavenPack events:")
        for idx, row in gaza_data['ravenpack_events'].head(5).iterrows():
            title = str(row.get('TITLE', 'N/A'))[:80]
            print(f"    {row['TIMESTAMP_UTC']} | {title}...")
    
    print(f"\nStock returns (Oct 25 - Nov 10): {len(gaza_data['returns'])}")
    if len(gaza_data['returns']) > 0:
        print("\n  Daily prices and returns:")
        print(gaza_data['returns'][['date', 'close', 'ret', 'ret_simple']].to_string(index=False))
    
    print()
    print("=" * 70)
    print("SAMPLING COMPLETE")
    print("=" * 70)
    print()
    print("⚠️  IMPORTANT NOTES:")
    print()
    print("1. Brandwatch full text is NOT in the database (silver.brandwatch_mentions)")
    print("   - Need to access raw CSV files to see actual post content")
    print("   - URLs are provided for manual verification")
    print()
    print("2. For full text verification, check:")
    print("   - Raw Brandwatch CSV files in data/raw/brandwatch/")
    print("   - Or use Brandwatch API/interface with mention IDs")
    print()
    print("3. Cross-check returns against Yahoo Finance:")
    print("   - Example: SBUX on 2023-11-02")
    print("   - Verify closing prices match")
    print()


if __name__ == "__main__":
    main()

