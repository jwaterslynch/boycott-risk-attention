#!/usr/bin/env python3
"""Comprehensive stress-test of key findings before paper submission."""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import duckdb

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def check_1_classifier_validation_outliers():
    """Check 1: Sample raw posts from outlier events."""
    print("=" * 70)
    print("CHECK 1: CLASSIFIER VALIDATION ON OUTLIER EVENTS")
    print("=" * 70)
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # 1. Wendy's 2021-06-14 (CAR = -22.3%)
    print("1. Wendy's 2021-06-14 (CAR = -22.3%):")
    print("-" * 70)
    
    wendys_query = """
    SELECT 
        ts,
        language,
        country_code,
        page_type,
        sentiment,
        url,
        "Full Text" AS full_text,
        Title AS title,
        Snippet AS snippet,
        is_boycott
    FROM silver.brandwatch_mentions
    WHERE brand = 'wendy'
      AND DATE_TRUNC('week', ts) = '2021-06-14'
      AND is_boycott = TRUE
    ORDER BY ts
    LIMIT 20;
    """
    
    try:
        wendys_posts = con.execute(wendys_query).df()
        print(f"  Found {len(wendys_posts)} boycott-flagged posts")
        
        if len(wendys_posts) > 0:
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "wendys_2021_06_14_posts.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            wendys_posts.to_csv(output_path, index=False)
            print(f"  ✓ Saved to {output_path}")
            
            # Show sample
            print("\n  Sample posts (first 5):")
            for idx, row in wendys_posts.head(5).iterrows():
                text = str(row.get('full_text', row.get('title', row.get('snippet', ''))))
                print(f"    [{row.get('ts', 'N/A')}] {text[:100]}...")
        else:
            print("  ⚠️  No posts found - check query")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print()
    
    # 2. Starbucks Gaza (2023-10-30, CAR = +8.1%)
    print("2. Starbucks Gaza 2023-10-30 (CAR = +8.1%, 5,787 mentions):")
    print("-" * 70)
    
    starbucks_query = """
    SELECT 
        ts,
        language,
        country_code,
        page_type,
        sentiment,
        url,
        "Full Text" AS full_text,
        Title AS title,
        Snippet AS snippet,
        is_boycott
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND DATE_TRUNC('week', ts) = '2023-10-30'
      AND is_boycott = TRUE
    ORDER BY ts
    LIMIT 20;
    """
    
    try:
        starbucks_posts = con.execute(starbucks_query).df()
        print(f"  Found {len(starbucks_posts)} boycott-flagged posts")
        
        if len(starbucks_posts) > 0:
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "starbucks_gaza_2023_10_30_posts.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            starbucks_posts.to_csv(output_path, index=False)
            print(f"  ✓ Saved to {output_path}")
            
            # Show sample
            print("\n  Sample posts (first 5):")
            for idx, row in starbucks_posts.head(5).iterrows():
                text = str(row.get('full_text', row.get('title', row.get('snippet', ''))))
                print(f"    [{row.get('ts', 'N/A')}] {text[:100]}...")
        else:
            print("  ⚠️  No posts found - check query")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print()
    
    # 3. Social-only event with zero CAR (baseline)
    print("3. Social-only event with zero CAR (baseline comparison):")
    print("-" * 70)
    
    # Find a social-only event with CAR near zero
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    social_only = car[
        (car["news_backed"] == False) & 
        (abs(car["car"]) < 0.01)  # Near zero
    ]
    
    if len(social_only) > 0:
        baseline_event = social_only.iloc[0]
        print(f"  Selected: {baseline_event['brand']} on {baseline_event['event_date']}")
        print(f"  CAR: {baseline_event['car']:.4f}, Mentions: {baseline_event['boycott_mentions']}")
        
        baseline_query = f"""
        SELECT 
            ts,
            language,
            country_code,
            page_type,
            sentiment,
            url,
            "Full Text" AS full_text,
            Title AS title,
            Snippet AS snippet,
            is_boycott
        FROM silver.brandwatch_mentions
        WHERE brand = '{baseline_event['brand']}'
          AND DATE_TRUNC('week', ts) = '{baseline_event['week_start']}'
          AND is_boycott = TRUE
        ORDER BY ts
        LIMIT 20;
        """
        
        try:
            baseline_posts = con.execute(baseline_query).df()
            print(f"  Found {len(baseline_posts)} boycott-flagged posts")
            
            if len(baseline_posts) > 0:
                output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / f"{baseline_event['brand']}_baseline_posts.csv"
                output_path.parent.mkdir(parents=True, exist_ok=True)
                baseline_posts.to_csv(output_path, index=False)
                print(f"  ✓ Saved to {output_path}")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    else:
        print("  ⚠️  No suitable baseline event found")
    
    con.close()
    print()


def check_2_wendys_confound():
    """Check 2: RavenPack events for Wendy's June 2021."""
    print("=" * 70)
    print("CHECK 2: WENDY'S CONFOUND CHECK (June 2021)")
    print("=" * 70)
    print()
    
    # Load RavenPack events
    rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    if not rp_path.exists():
        print(f"  ⚠️  RavenPack file not found: {rp_path}")
        print("  Need to check if file exists or has different name")
        return
    
    print(f"  Loading RavenPack events from {rp_path}...")
    
    # Load Wendy's events in June 2021
    # Wendy's entity ID from config: 71E2EF
    try:
        rp_events = pd.read_csv(rp_path, low_memory=False)
        
        # Filter for Wendy's in June 2021
        rp_events['timestamp_utc'] = pd.to_datetime(rp_events['timestamp_utc'], errors='coerce')
        wendys_rp = rp_events[
            (rp_events['rp_entity_id'] == '71E2EF') &
            (rp_events['timestamp_utc'] >= '2021-06-07') &
            (rp_events['timestamp_utc'] <= '2021-06-21')
        ].copy()
        
        print(f"  Found {len(wendys_rp)} RavenPack events for Wendy's (June 7-21, 2021)")
        
        if len(wendys_rp) > 0:
            # Extract key fields
            output_cols = ['timestamp_utc', 'title', 'topic', 'type', 'sub_type', 
                          'entity_sentiment', 'event_sentiment', 'event_text']
            available_cols = [col for col in output_cols if col in wendys_rp.columns]
            
            wendys_rp_output = wendys_rp[available_cols].copy()
            
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "wendys_june_2021_rp_events.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            wendys_rp_output.to_csv(output_path, index=False)
            print(f"  ✓ Saved to {output_path}")
            
            # Show headlines
            if 'title' in wendys_rp.columns:
                print("\n  Event Headlines:")
                for idx, row in wendys_rp.head(10).iterrows():
                    title = str(row.get('title', 'N/A'))[:100]
                    date = str(row.get('timestamp_utc', 'N/A'))[:19]
                    print(f"    [{date}] {title}")
            
            # Check for earnings/guidance keywords
            if 'title' in wendys_rp.columns:
                earnings_keywords = ['earnings', 'guidance', 'quarter', 'q1', 'q2', 'q3', 'q4', 
                                    'ceo', 'executive', 'management', 'acquisition', 'merger']
                earnings_events = wendys_rp[
                    wendys_rp['title'].str.contains('|'.join(earnings_keywords), case=False, na=False)
                ]
                print(f"\n  Events with earnings/guidance keywords: {len(earnings_events)}")
                if len(earnings_events) > 0:
                    print("  ⚠️  POTENTIAL CONFOUND: Found earnings/guidance-related news")
                    for idx, row in earnings_events.head(5).iterrows():
                        print(f"    - {row.get('title', 'N/A')[:80]}")
        else:
            print("  ⚠️  No RavenPack events found - check entity ID or date range")
            
    except Exception as e:
        print(f"  ✗ Error loading RavenPack data: {e}")
    
    print()


def check_3_false_negatives():
    """Check 3: False negative sampling - posts that should be boycott but weren't flagged."""
    print("=" * 70)
    print("CHECK 3: FALSE NEGATIVE SAMPLING (Recall Test)")
    print("=" * 70)
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # Sample from Starbucks Gaza week
    print("Sampling from Starbucks Gaza week (2023-10-30):")
    print("-" * 70)
    
    # Get posts that mention Starbucks but were NOT flagged as boycott
    # Look for posts that might contain boycott language but weren't caught
    false_neg_query = """
    SELECT 
        ts,
        language,
        country_code,
        page_type,
        sentiment,
        url,
        "Full Text" AS full_text,
        Title AS title,
        Snippet AS snippet,
        is_boycott
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND DATE_TRUNC('week', ts) = '2023-10-30'
      AND is_boycott = FALSE
      AND (
        LOWER(COALESCE("Full Text", '') || ' ' || COALESCE(Title, '') || ' ' || COALESCE(Snippet, '')) 
        LIKE '%starbucks%'
      )
    ORDER BY RANDOM()
    LIMIT 20;
    """
    
    try:
        false_neg_posts = con.execute(false_neg_query).df()
        print(f"  Found {len(false_neg_posts)} non-boycott posts from that week")
        
        if len(false_neg_posts) > 0:
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "starbucks_gaza_false_negatives.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            false_neg_posts.to_csv(output_path, index=False)
            print(f"  ✓ Saved to {output_path}")
            print("\n  ⚠️  MANUAL REVIEW NEEDED:")
            print("     Check if any of these should have been flagged as boycott")
        else:
            print("  ⚠️  No posts found")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    con.close()
    print()


def check_4_temporal_sequence():
    """Check 4: News-social temporal sequence."""
    print("=" * 70)
    print("CHECK 4: NEWS-SOCIAL TEMPORAL SEQUENCE")
    print("=" * 70)
    print()
    
    # Load CAR data to find news-backed events
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    news_backed = car[car["news_backed"]].copy()
    
    # Select 5-10 events for analysis
    sample_events = news_backed.nlargest(10, "rp_events")  # Most news-covered
    
    print(f"Analyzing temporal sequence for {len(sample_events)} most news-covered events:")
    print()
    
    con = connect_brandwatch(read_only=True)
    
    results = []
    
    for idx, event in sample_events.iterrows():
        brand = event['brand']
        week_start = pd.to_datetime(event['week_start'])
        week_end = week_start + timedelta(days=6)
        
        print(f"{brand.upper()} - Week of {week_start.date()}:")
        print("-" * 70)
        
        # Get daily boycott mention counts
        daily_query = f"""
        SELECT 
            DATE(ts) AS date,
            COUNT(*) AS boycott_mentions
        FROM silver.brandwatch_mentions
        WHERE brand = '{brand}'
          AND DATE(ts) >= '{week_start.date()}'
          AND DATE(ts) <= '{week_end.date()}'
          AND is_boycott = TRUE
        GROUP BY DATE(ts)
        ORDER BY DATE(ts);
        """
        
        try:
            daily_social = con.execute(daily_query).df()
            print("  Social media boycott mentions by day:")
            for _, row in daily_social.iterrows():
                print(f"    {row['date']}: {row['boycott_mentions']} mentions")
        except Exception as e:
            print(f"  ✗ Error: {e}")
        
        # Get RavenPack events for that week
        rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
        if rp_path.exists():
            try:
                rp_events = pd.read_csv(rp_path, low_memory=False)
                rp_events['timestamp_utc'] = pd.to_datetime(rp_events['timestamp_utc'], errors='coerce')
                
                # Get entity ID for brand (from config)
                entity_ids = {
                    'starbucks': '3CBA2A',
                    'chipotle': 'A63820',
                    'wendy': '71E2EF',
                    'krispy kreme': '88B4EB',
                    'deliveroo': '0CEEE2'
                }
                
                entity_id = entity_ids.get(brand)
                if entity_id:
                    brand_rp = rp_events[
                        (rp_events['rp_entity_id'] == entity_id) &
                        (rp_events['timestamp_utc'] >= week_start) &
                        (rp_events['timestamp_utc'] <= week_end)
                    ].copy()
                    
                    print(f"\n  RavenPack events by day:")
                    if len(brand_rp) > 0:
                        brand_rp['date'] = brand_rp['timestamp_utc'].dt.date
                        daily_rp = brand_rp.groupby('date').size()
                        for date, count in daily_rp.items():
                            print(f"    {date}: {count} events")
                    else:
                        print("    No events found")
            except Exception as e:
                print(f"  ✗ Error loading RP: {e}")
        
        print()
    
    con.close()


def check_5_geographic_coding():
    """Check 5: Geographic coding reliability."""
    print("=" * 70)
    print("CHECK 5: GEOGRAPHIC CODING RELIABILITY")
    print("=" * 70)
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # Starbucks Gaza week
    print("Starbucks Gaza week (2023-10-30):")
    print("-" * 70)
    
    geo_query = """
    SELECT 
        country_code,
        COUNT(*) AS n_posts,
        SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS boycott_posts
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND DATE_TRUNC('week', ts) = '2023-10-30'
    GROUP BY country_code
    ORDER BY n_posts DESC;
    """
    
    try:
        geo_dist = con.execute(geo_query).df()
        print("  Geographic distribution:")
        print(geo_dist.to_string(index=False))
        
        # Check % with country_code assigned
        total = geo_dist['n_posts'].sum()
        with_code = geo_dist[geo_dist['country_code'].notna()]['n_posts'].sum()
        print(f"\n  Posts with country_code: {with_code}/{total} ({100*with_code/total:.1f}%)")
        
        # Sample MENA posts
        mena_countries = ['SAU', 'UAE', 'QAT', 'KWT', 'BHR', 'OMN', 'JOR', 'EGY', 
                         'IRQ', 'LBN', 'PSE', 'SYR', 'YEM', 'LBY', 'TUN', 'DZA', 'MAR', 'SDN']
        mena_list = "', '".join(mena_countries)
        
        mena_query = f"""
        SELECT 
            ts,
            country_code,
            language,
            "Full Text" AS full_text,
            Title AS title,
            Snippet AS snippet
        FROM silver.brandwatch_mentions
        WHERE brand = 'starbucks'
          AND DATE_TRUNC('week', ts) = '2023-10-30'
          AND country_code IN ('{mena_list}')
          AND is_boycott = TRUE
        ORDER BY ts
        LIMIT 10;
        """
        
        mena_posts = con.execute(mena_query).df()
        if len(mena_posts) > 0:
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "starbucks_gaza_mena_posts.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            mena_posts.to_csv(output_path, index=False)
            print(f"\n  ✓ Sampled {len(mena_posts)} MENA-coded posts → {output_path}")
        
        # Sample US posts
        us_query = """
        SELECT 
            ts,
            country_code,
            language,
            "Full Text" AS full_text,
            Title AS title,
            Snippet AS snippet
        FROM silver.brandwatch_mentions
        WHERE brand = 'starbucks'
          AND DATE_TRUNC('week', ts) = '2023-10-30'
          AND country_code = 'USA'
          AND is_boycott = TRUE
        ORDER BY ts
        LIMIT 10;
        """
        
        us_posts = con.execute(us_query).df()
        if len(us_posts) > 0:
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "starbucks_gaza_us_posts.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            us_posts.to_csv(output_path, index=False)
            print(f"  ✓ Sampled {len(us_posts)} US-coded posts → {output_path}")
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    con.close()
    print()


def check_6_news_backed_definition():
    """Check 6: What are those 52 RavenPack events actually about?"""
    print("=" * 70)
    print("CHECK 6: NEWS-BACKED DEFINITION (Starbucks Gaza 52 RP Events)")
    print("=" * 70)
    print()
    
    rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    if not rp_path.exists():
        print(f"  ⚠️  RavenPack file not found: {rp_path}")
        return
    
    print("  Loading RavenPack events for Starbucks Gaza week...")
    
    try:
        rp_events = pd.read_csv(rp_path, low_memory=False)
        rp_events['timestamp_utc'] = pd.to_datetime(rp_events['timestamp_utc'], errors='coerce')
        
        # Starbucks entity ID: 3CBA2A
        # Week of 2023-10-30
        week_start = pd.Timestamp('2023-10-30')
        week_end = week_start + timedelta(days=6)
        
        starbucks_rp = rp_events[
            (rp_events['rp_entity_id'] == '3CBA2A') &
            (rp_events['timestamp_utc'] >= week_start) &
            (rp_events['timestamp_utc'] <= week_end)
        ].copy()
        
        print(f"  Found {len(starbucks_rp)} RavenPack events for Starbucks (Oct 30 - Nov 5, 2023)")
        
        if len(starbucks_rp) > 0:
            # Extract key fields
            output_cols = ['timestamp_utc', 'title', 'topic', 'type', 'sub_type', 
                          'entity_sentiment', 'event_sentiment', 'event_text', 'category']
            available_cols = [col for col in output_cols if col in starbucks_rp.columns]
            
            starbucks_rp_output = starbucks_rp[available_cols].copy()
            
            output_path = PROJECT_ROOT / "data" / "processed" / "stress_test" / "starbucks_gaza_52_rp_events.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            starbucks_rp_output.to_csv(output_path, index=False)
            print(f"  ✓ Saved to {output_path}")
            
            # Show all headlines
            if 'title' in starbucks_rp.columns:
                print("\n  All Event Headlines:")
                for idx, row in starbucks_rp.iterrows():
                    title = str(row.get('title', 'N/A'))[:100]
                    date = str(row.get('timestamp_utc', 'N/A'))[:19]
                    topic = str(row.get('topic', 'N/A'))[:30]
                    print(f"    [{date}] [{topic}] {title}")
            
            # Check for boycott-related keywords
            if 'title' in starbucks_rp.columns:
                boycott_keywords = ['boycott', 'protest', 'gaza', 'palestine', 'israel', 'bds']
                boycott_events = starbucks_rp[
                    starbucks_rp['title'].str.contains('|'.join(boycott_keywords), case=False, na=False)
                ]
                print(f"\n  Events with boycott-related keywords: {len(boycott_events)}/{len(starbucks_rp)}")
                if len(boycott_events) < len(starbucks_rp):
                    print("  ⚠️  POTENTIAL ISSUE: Not all 52 events are about the boycott")
                    print("     Some may be about other Starbucks news (earnings, products, etc.)")
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print()


def main():
    """Run all stress tests."""
    print("\n" * 2)
    print("=" * 70)
    print("STRESS-TESTING KEY FINDINGS")
    print("=" * 70)
    print()
    
    check_1_classifier_validation_outliers()
    check_2_wendys_confound()
    check_3_false_negatives()
    check_4_temporal_sequence()
    check_5_geographic_coding()
    check_6_news_backed_definition()
    
    print("=" * 70)
    print("STRESS TEST COMPLETE")
    print("=" * 70)
    print()
    print("All outputs saved to: data/processed/stress_test/")
    print()
    print("⚠️  MANUAL REVIEW REQUIRED:")
    print("   1. Review sampled posts for classifier accuracy")
    print("   2. Check Wendy's RavenPack events for confounds")
    print("   3. Review false negatives for recall issues")
    print("   4. Analyze temporal sequence patterns")
    print("   5. Verify geographic coding quality")
    print("   6. Determine if 'news-backed' events are actually about boycotts")


if __name__ == "__main__":
    main()

