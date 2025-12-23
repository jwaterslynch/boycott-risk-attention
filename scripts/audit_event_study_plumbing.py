#!/usr/bin/env python3
"""Audit event study plumbing: join keys, CAR calculation, confounds."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

from boycott_risk.config import PROJECT_ROOT


def audit_wendys_join_keys():
    """Check 1: Show join keys for Wendy's brand→ticker→returns."""
    print("=" * 70)
    print("AUDIT 1: WENDY'S JOIN KEYS (Brand → Ticker → Returns)")
    print("=" * 70)
    print()
    
    # Load dimension table
    dim_path = PROJECT_ROOT / "config" / "dim_brand_company.csv"
    dim = pd.read_csv(dim_path)
    
    wendys_dim = dim[dim["brand"] == "wendy"]
    print("Dimension Table (Brand → Company):")
    print(wendys_dim.to_string(index=False))
    print()
    
    # Load returns data
    returns_path = PROJECT_ROOT / "data" / "processed" / "returns_brand_day.parquet"
    if returns_path.exists():
        returns = pd.read_parquet(returns_path)
        wendys_returns = returns[returns["brand"] == "wendy"]
        
        if len(wendys_returns) > 0:
            print("Returns Data Sample (Wendy's):")
            print(f"  RIC used: {wendys_returns['ric'].iloc[0] if 'ric' in wendys_returns.columns else 'N/A'}")
            print(f"  Date range: {wendys_returns['date'].min()} to {wendys_returns['date'].max()}")
            print(f"  Total trading days: {len(wendys_returns)}")
            print()
            
            # Check June 2021 specifically
            june_2021 = wendys_returns[
                (wendys_returns["date"] >= "2021-06-01") &
                (wendys_returns["date"] <= "2021-06-30")
            ]
            print("June 2021 Returns (Wendy's):")
            print(june_2021[["date", "close", "ret", "ret_simple"]].to_string(index=False))
            print()
        else:
            print("  ⚠️  No Wendy's returns found")
    else:
        print("  ⚠️  Returns file not found")
    
    print()


def audit_wendys_car_calculation():
    """Check 2: Detailed audit of Wendy's -22.3% CAR calculation."""
    print("=" * 70)
    print("AUDIT 2: WENDY'S CAR CALCULATION (-22.3%)")
    print("=" * 70)
    print()
    
    # Load event windows
    windows_path = PROJECT_ROOT / "data" / "processed" / "event_windows.parquet"
    car_path = PROJECT_ROOT / "data" / "processed" / "car.parquet"
    
    if not windows_path.exists() or not car_path.exists():
        print("  ⚠️  Event windows or CAR file not found")
        return
    
    windows = pd.read_parquet(windows_path)
    car = pd.read_parquet(car_path)
    
    # Get Wendy's 2021-06-14 event
    wendys_event = car[
        (car["brand"] == "wendy") &
        (car["event_date"] == pd.Timestamp("2021-06-14"))
    ]
    
    if len(wendys_event) == 0:
        print("  ⚠️  Event not found in CAR data")
        return
    
    print("Event Details:")
    print(wendys_event[["brand", "event_date", "week_start", "boycott_mentions", 
                         "boycott_share", "news_backed", "rp_events", "car", "car_simple"]].to_string(index=False))
    print()
    
    # Get event window
    wendys_window = windows[
        (windows["brand"] == "wendy") &
        (windows["event_date"] == pd.Timestamp("2021-06-14"))
    ].sort_values("days_from_event")
    
    print("Event Window [-5, +5] Daily Returns:")
    print("-" * 70)
    print(wendys_window[["days_from_event", "date", "close", "ret", "ret_simple"]].to_string(index=False))
    print()
    
    # Calculate CAR manually
    car_manual = wendys_window["ret"].sum()
    car_simple_manual = wendys_window["ret_simple"].sum()
    
    print("CAR Calculation Check:")
    print(f"  Sum of log returns (ret): {car_manual:.6f} ({car_manual*100:.2f}%)")
    print(f"  Sum of simple returns (ret_simple): {car_simple_manual:.6f} ({car_simple_manual*100:.2f}%)")
    print(f"  CAR from file: {wendys_event['car'].iloc[0]:.6f} ({wendys_event['car'].iloc[0]*100:.2f}%)")
    print()
    
    # Identify which days drive the CAR
    print("Days Driving CAR (sorted by absolute return):")
    wendys_window_sorted = wendys_window.copy()
    wendys_window_sorted["abs_ret"] = wendys_window_sorted["ret"].abs()
    wendys_window_sorted = wendys_window_sorted.sort_values("abs_ret", ascending=False)
    print(wendys_window_sorted[["days_from_event", "date", "ret", "ret_simple", "close"]].head(10).to_string(index=False))
    print()
    
    # Check for extreme days
    extreme_days = wendys_window[wendys_window["ret"].abs() > 0.05]  # >5% moves
    if len(extreme_days) > 0:
        print("⚠️  EXTREME DAYS (>5% move):")
        print(extreme_days[["days_from_event", "date", "ret", "ret_simple"]].to_string(index=False))
        print()
    
    # Check raw prices around the window
    returns_path = PROJECT_ROOT / "data" / "processed" / "returns_brand_day.parquet"
    if returns_path.exists():
        returns = pd.read_parquet(returns_path)
        wendys_returns = returns[returns["brand"] == "wendy"]
        
        # Extended window for context
        extended_start = pd.Timestamp("2021-06-01")
        extended_end = pd.Timestamp("2021-06-30")
        
        extended = wendys_returns[
            (wendys_returns["date"] >= extended_start) &
            (wendys_returns["date"] <= extended_end)
        ].sort_values("date")
        
        print("Extended Context (June 2021, all trading days):")
        print(extended[["date", "close", "ret", "ret_simple"]].to_string(index=False))
        print()
        
        # Check for meme-stock pattern (spike then reversal)
        if len(extended) > 0:
            max_price = extended["close"].max()
            max_date = extended.loc[extended["close"].idxmax(), "date"]
            min_after_max = extended[extended["date"] > max_date]["close"].min() if len(extended[extended["date"] > max_date]) > 0 else None
            
            print("Price Pattern Analysis:")
            print(f"  Max price in June: ${max_price:.2f} on {max_date.date()}")
            if min_after_max:
                print(f"  Min price after max: ${min_after_max:.2f}")
                print(f"  Drop from max: {((min_after_max - max_price) / max_price * 100):.2f}%")
            print()
    
    print()


def audit_top_negative_events():
    """Check 3: Top 10 most negative CAR events with confound flags."""
    print("=" * 70)
    print("AUDIT 3: TOP 10 MOST NEGATIVE CAR EVENTS")
    print("=" * 70)
    print()
    
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    
    # Get top 10 most negative
    top_negative = car.nsmallest(10, "car").copy()
    
    print("Top 10 Most Negative CAR Events:")
    print("-" * 70)
    
    # Add confound check columns
    top_negative["event_week_start"] = pd.to_datetime(top_negative["week_start"])
    top_negative["event_week_end"] = top_negative["event_week_start"] + pd.Timedelta(days=6)
    top_negative["event_date_parsed"] = pd.to_datetime(top_negative["event_date"])
    
    # Load RavenPack to check for earnings/guidance
    rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    # Entity ID mapping
    entity_ids = {
        'starbucks': '3CBA2A',
        'chipotle': 'A63820',
        'wendy': '71E2EF',
        'krispy kreme': '88B4EB',
        'deliveroo': '0CEEE2'
    }
    
    confound_keywords = ['earnings', 'guidance', 'quarter', 'q1', 'q2', 'q3', 'q4',
                        'ceo', 'executive', 'management', 'acquisition', 'merger', 'm&a',
                        'bankruptcy', 'litigation', 'lawsuit', 'regulatory']
    
    results = []
    
    for idx, event in top_negative.iterrows():
        brand = event['brand']
        entity_id = entity_ids.get(brand)
        
        result = {
            'brand': brand,
            'event_date': event['event_date'],
            'car': event['car'],
            'boycott_mentions': event['boycott_mentions'],
            'news_backed': event['news_backed'],
            'rp_events': event['rp_events'],
            'has_confound': False,
            'confound_details': []
        }
        
        # Check RavenPack for confounds
        if rp_path.exists() and entity_id:
            try:
                rp_events = pd.read_csv(rp_path, low_memory=False)
                rp_events['timestamp_utc'] = pd.to_datetime(rp_events['timestamp_utc'], errors='coerce')
                
                # Check week window
                week_start = event['event_week_start']
                week_end = event['event_week_end']
                
                brand_rp = rp_events[
                    (rp_events['rp_entity_id'] == entity_id) &
                    (rp_events['timestamp_utc'] >= week_start) &
                    (rp_events['timestamp_utc'] <= week_end)
                ]
                
                if len(brand_rp) > 0 and 'title' in brand_rp.columns:
                    # Check for confound keywords
                    for keyword in confound_keywords:
                        matches = brand_rp[
                            brand_rp['title'].str.contains(keyword, case=False, na=False)
                        ]
                        if len(matches) > 0:
                            result['has_confound'] = True
                            result['confound_details'].append(f"{keyword}: {len(matches)} events")
                
            except Exception as e:
                result['confound_details'].append(f"Error checking RP: {e}")
        
        results.append(result)
    
    # Create summary table
    summary = pd.DataFrame(results)
    
    print(summary[['brand', 'event_date', 'car', 'boycott_mentions', 
                   'news_backed', 'rp_events', 'has_confound']].to_string(index=False))
    print()
    
    # Count confounds
    n_confounded = summary['has_confound'].sum()
    print(f"⚠️  Events with potential confounds: {n_confounded}/10")
    if n_confounded > 0:
        print("\nConfound Details:")
        for result in results:
            if result['has_confound']:
                print(f"  {result['brand']} {result['event_date'].date()}: {', '.join(result['confound_details'])}")
    
    print()


def audit_car_distribution():
    """Check 4: CAR distribution analysis (medians, quantiles, winsorizing)."""
    print("=" * 70)
    print("AUDIT 4: CAR DISTRIBUTION ANALYSIS")
    print("=" * 70)
    print()
    
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    
    print("Overall CAR Distribution:")
    print("-" * 70)
    print(f"  N: {len(car)}")
    print(f"  Mean: {car['car'].mean():.6f} ({car['car'].mean()*100:.2f}%)")
    print(f"  Median: {car['car'].median():.6f} ({car['car'].median()*100:.2f}%)")
    print(f"  Std: {car['car'].std():.6f} ({car['car'].std()*100:.2f}%)")
    print(f"  Min: {car['car'].min():.6f} ({car['car'].min()*100:.2f}%)")
    print(f"  Max: {car['car'].max():.6f} ({car['car'].max()*100:.2f}%)")
    print()
    
    # Quantiles
    quantiles = [0.1, 0.25, 0.5, 0.75, 0.9]
    print("Quantiles:")
    for q in quantiles:
        val = car['car'].quantile(q)
        print(f"  {int(q*100)}th percentile: {val:.6f} ({val*100:.2f}%)")
    print()
    
    # By news-backed status
    print("By News-Backed Status:")
    print("-" * 70)
    
    for news_backed in [True, False]:
        subset = car[car['news_backed'] == news_backed]
        label = "News-Backed" if news_backed else "Social-Only"
        
        print(f"\n{label} (n={len(subset)}):")
        print(f"  Mean: {subset['car'].mean():.6f} ({subset['car'].mean()*100:.2f}%)")
        print(f"  Median: {subset['car'].median():.6f} ({subset['car'].median()*100:.2f}%)")
        print(f"  Std: {subset['car'].std():.6f} ({subset['car'].std()*100:.2f}%)")
        print(f"  10th percentile: {subset['car'].quantile(0.1):.6f} ({subset['car'].quantile(0.1)*100:.2f}%)")
        print(f"  90th percentile: {subset['car'].quantile(0.9):.6f} ({subset['car'].quantile(0.9)*100:.2f}%)")
    
    print()
    
    # Winsorized means (trim top/bottom 5%)
    print("Winsorized Means (trim top/bottom 5%):")
    print("-" * 70)
    
    for news_backed in [True, False]:
        subset = car[car['news_backed'] == news_backed]
        label = "News-Backed" if news_backed else "Social-Only"
        
        # Trim 5% from each tail
        lower = subset['car'].quantile(0.05)
        upper = subset['car'].quantile(0.95)
        winsorized = subset['car'].clip(lower=lower, upper=upper)
        
        print(f"{label}: {winsorized.mean():.6f} ({winsorized.mean()*100:.2f}%)")
    
    print()
    
    # Check for skewness (optional, scipy may not be installed)
    try:
        from scipy import stats
        print("Distribution Shape:")
        print("-" * 70)
        print(f"  Skewness: {stats.skew(car['car']):.2f}")
        print(f"  Kurtosis: {stats.kurtosis(car['car']):.2f}")
        if abs(stats.skew(car['car'])) > 1:
            print("  ⚠️  Highly skewed distribution - mean may be misleading")
        print()
    except ImportError:
        print("  (scipy not available for skewness/kurtosis)")
        print()


def main():
    """Run all audits."""
    print("\n" * 2)
    print("=" * 70)
    print("EVENT STUDY PLUMBING AUDIT")
    print("=" * 70)
    print()
    
    audit_wendys_join_keys()
    audit_wendys_car_calculation()
    audit_top_negative_events()
    audit_car_distribution()
    
    print("=" * 70)
    print("AUDIT COMPLETE")
    print("=" * 70)
    print()
    print("Key Questions Answered:")
    print("  1. Are join keys correct? (Brand → Ticker → Returns)")
    print("  2. Is CAR calculation correct? (Daily returns sum)")
    print("  3. Are top negatives confounded? (Earnings/guidance in window)")
    print("  4. Is distribution skewed? (Mean vs. median, winsorized)")
    print()


if __name__ == "__main__":
    main()

