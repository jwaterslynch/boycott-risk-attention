#!/usr/bin/env python3
"""Investigate key boycott events to understand what's driving CAR patterns."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import polars as pl

from boycott_risk.config import PROJECT_ROOT


def investigate_wendys_june_2021():
    """Investigate Wendy's 2021-06-14 event (CAR = -22.3%)."""
    print("=" * 70)
    print("INVESTIGATING WENDY'S 2021-06-14 EVENT (CAR = -22.3%)")
    print("=" * 70)
    print()
    
    # Load CAR data
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    event_windows = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "event_windows.parquet")
    
    # Get Wendy's 2021-06-14 event
    wendys_event = car[
        (car["brand"] == "wendy") & 
        (car["event_date"] == "2021-06-14")
    ]
    
    if len(wendys_event) == 0:
        print("Event not found in CAR data")
        return
    
    print("Event Details:")
    print(wendys_event[["brand", "event_date", "boycott_mentions", "boycott_share", 
                         "neg_share", "news_backed", "rp_events", "car"]].to_string(index=False))
    print()
    
    # Get event window returns
    wendys_window = event_windows[
        (event_windows["brand"] == "wendy") &
        (event_windows["event_date"] == pd.Timestamp("2021-06-14"))
    ].sort_values("days_from_event")
    
    print("Returns in Event Window [-5, +5]:")
    print(wendys_window[["days_from_event", "date", "close", "ret", "ret_simple"]].to_string(index=False))
    print()
    
    # Check for other Wendy's events around this time
    wendys_events_2021 = car[
        (car["brand"] == "wendy") &
        (car["event_date"] >= "2021-06-01") &
        (car["event_date"] <= "2021-07-01")
    ].sort_values("event_date")
    
    print("Other Wendy's Events in June 2021:")
    print(wendys_events_2021[["event_date", "boycott_mentions", "car", "news_backed"]].to_string(index=False))
    print()
    
    # Check if there were earnings or other major news
    print("⚠️  MANUAL CHECK NEEDED:")
    print("   - Check Wendy's earnings dates around June 2021")
    print("   - Check for management changes, guidance updates")
    print("   - Review RavenPack events for that week")
    print("   - Check if boycott mentions were actually about boycott or something else")
    print()


def investigate_starbucks_gaza():
    """Investigate Starbucks Gaza boycott (2023-10-30, CAR = +8.1%)."""
    print("=" * 70)
    print("INVESTIGATING STARBUCKS GAZA BOYCOTT (2023-10-30, CAR = +8.1%)")
    print("=" * 70)
    print()
    
    # Load CAR data
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    event_windows = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "event_windows.parquet")
    
    # Get Starbucks 2023-10-30 event
    starbucks_event = car[
        (car["brand"] == "starbucks") &
        (car["event_date"] == "2023-10-30")
    ]
    
    if len(starbucks_event) == 0:
        print("Event not found in CAR data")
        return
    
    print("Event Details:")
    print(starbucks_event[["brand", "event_date", "boycott_mentions", "boycott_share", 
                           "neg_share", "news_backed", "rp_events", "car"]].to_string(index=False))
    print()
    
    # Get event window returns
    starbucks_window = event_windows[
        (event_windows["brand"] == "starbucks") &
        (event_windows["event_date"] == pd.Timestamp("2023-10-30"))
    ].sort_values("days_from_event")
    
    print("Returns in Event Window [-5, +5]:")
    print(starbucks_window[["days_from_event", "date", "close", "ret", "ret_simple"]].to_string(index=False))
    print()
    
    # Check for other Starbucks events around this time
    starbucks_events_oct = car[
        (car["brand"] == "starbucks") &
        (car["event_date"] >= "2023-10-23") &
        (car["event_date"] <= "2023-11-06")
    ].sort_values("event_date")
    
    print("Other Starbucks Events in October-November 2023:")
    print(starbucks_events_oct[["event_date", "boycott_mentions", "car", "news_backed", "rp_events"]].to_string(index=False))
    print()
    
    print("⚠️  MANUAL CHECK NEEDED:")
    print("   - Check Starbucks earnings dates around October 2023")
    print("   - Review RavenPack events (52 events!) - what were they about?")
    print("   - Check if news coverage was about boycott or other factors")
    print("   - Geographic analysis: Was boycott concentrated in MENA?")
    print("   - Market context: What was happening in broader market?")
    print()


def analyze_news_backed_by_brand():
    """Break out CAR by brand within news-backed group."""
    print("=" * 70)
    print("CAR BY BRAND WITHIN NEWS-BACKED GROUP")
    print("=" * 70)
    print()
    
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    
    # Filter to news-backed only
    news_backed = car[car["news_backed"]].copy()
    
    # By brand
    by_brand = news_backed.groupby("brand").agg({
        "car": ["count", "mean", "median", "std", "min", "max"],
        "boycott_mentions": "mean",
        "rp_events": "mean",
    }).round(4)
    
    print("News-Backed Events by Brand:")
    print(by_brand)
    print()
    
    # Show distribution
    print("CAR Distribution by Brand (News-Backed Only):")
    for brand in news_backed["brand"].unique():
        brand_car = news_backed[news_backed["brand"] == brand]["car"]
        print(f"\n{brand.upper()}:")
        print(f"  N: {len(brand_car)}")
        print(f"  Mean: {brand_car.mean():.4f}")
        print(f"  Median: {brand_car.median():.4f}")
        print(f"  Std: {brand_car.std():.4f}")
        print(f"  Range: [{brand_car.min():.4f}, {brand_car.max():.4f}]")
        print(f"  Events: {sorted(brand_car.tolist(), reverse=True)}")
    print()
    
    # Check if effects are driven by specific brands
    print("Top 5 Most Negative News-Backed Events by Brand:")
    for brand in news_backed["brand"].unique():
        brand_events = news_backed[news_backed["brand"] == brand].nsmallest(5, "car")
        print(f"\n{brand.upper()}:")
        print(brand_events[["event_date", "boycott_mentions", "car", "rp_events"]].to_string(index=False))
    print()


def test_skepticism_hypothesis():
    """Test the hypothesis that markets are systematically skeptical of boycott effectiveness."""
    print("=" * 70)
    print("TESTING 'MARKETS ARE SKEPTICAL' HYPOTHESIS")
    print("=" * 70)
    print()
    
    car = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    
    # Key test: Largest boycott events should show negative CAR if markets take them seriously
    print("1. LARGEST BOYCOTT EVENTS AND THEIR CAR:")
    largest = car.nlargest(10, "boycott_mentions")[
        ["brand", "event_date", "boycott_mentions", "boycott_share", 
         "news_backed", "rp_events", "car"]
    ]
    print(largest.to_string(index=False))
    print()
    
    # Count how many of top 10 have negative vs positive CAR
    top10_negative = (largest["car"] < 0).sum()
    top10_positive = (largest["car"] > 0).sum()
    print(f"   Top 10 largest events: {top10_negative} negative CAR, {top10_positive} positive CAR")
    print()
    
    # Test: News-backed events with highest news coverage
    print("2. MOST NEWS-COVERED EVENTS AND THEIR CAR:")
    most_news = car.nlargest(10, "rp_events")[
        ["brand", "event_date", "boycott_mentions", "rp_events", "news_backed", "car"]
    ]
    print(most_news.to_string(index=False))
    print()
    
    most_news_negative = (most_news["car"] < 0).sum()
    most_news_positive = (most_news["car"] > 0).sum()
    print(f"   Top 10 most news-covered: {most_news_negative} negative CAR, {most_news_positive} positive CAR")
    print()
    
    # Test: Events with highest boycott share (most concentrated)
    print("3. EVENTS WITH HIGHEST BOYCOTT SHARE AND THEIR CAR:")
    highest_share = car.nlargest(10, "boycott_share")[
        ["brand", "event_date", "boycott_mentions", "boycott_share", 
         "news_backed", "rp_events", "car"]
    ]
    print(highest_share.to_string(index=False))
    print()
    
    highest_share_negative = (highest_share["car"] < 0).sum()
    highest_share_positive = (highest_share["car"] > 0).sum()
    print(f"   Top 10 highest boycott share: {highest_share_negative} negative CAR, {highest_share_positive} positive CAR")
    print()
    
    # Summary interpretation
    print("=" * 70)
    print("INTERPRETATION:")
    print("=" * 70)
    print()
    print("If markets were systematically taking boycotts seriously, we'd expect:")
    print("  - Largest events → negative CAR")
    print("  - Most news-covered → negative CAR")
    print("  - Highest boycott share → negative CAR")
    print()
    print("If markets are skeptical, we'd expect:")
    print("  - Mixed or positive CAR even for largest/most-covered events")
    print("  - News coverage might signal 'boycott happening but won't matter'")
    print()


def main():
    """Run all investigations."""
    investigate_wendys_june_2021()
    print("\n" * 2)
    investigate_starbucks_gaza()
    print("\n" * 2)
    analyze_news_backed_by_brand()
    print("\n" * 2)
    test_skepticism_hypothesis()


if __name__ == "__main__":
    main()

