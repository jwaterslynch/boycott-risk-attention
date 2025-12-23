#!/usr/bin/env python3
"""Explore top boycott events by various metrics."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Create ranked tables of top boycott events."""
    print("=" * 70)
    print("EXPLORING TOP BOYCOTT EVENTS")
    print("=" * 70)
    print()
    
    # Load events
    events_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_all_brands.parquet"
    car_path = PROJECT_ROOT / "data" / "processed" / "car.parquet"
    coded_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_coded.parquet"
    
    print("Loading data...")
    events = pd.read_parquet(events_path)
    events = events[events["is_boycott_event"]].copy()
    print(f"  Events: {len(events)}")
    
    car = pd.read_parquet(car_path)
    print(f"  CAR data: {len(car)} events")
    
    # Merge CAR
    events = events.merge(
        car[["brand", "week_start", "car", "car_simple"]],
        on=["brand", "week_start"],
        how="left",
    )
    
    # Merge coding (if available)
    if coded_path.exists():
        coded = pd.read_parquet(coded_path)
        coded = coded[
            coded["theme_primary_mode"].notna() & (coded["theme_primary_mode"] != "")
        ]
        
        if len(coded) > 0:
            events = events.merge(
                coded[
                    [
                        "brand",
                        "week_start",
                        "theme_primary_mode",
                        "ideology_mode",
                        "trigger_type_mode",
                    ]
                ],
                on=["brand", "week_start"],
                how="left",
            )
            print(f"  Coded events: {len(coded)}")
    
    print()
    
    # Create rankings
    rankings = {}
    
    # 1. Top by boycott_mentions
    print("1. Top events by boycott_mentions:")
    top_mentions = (
        events.nlargest(20, "boycott_mentions")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(top_mentions.to_string(index=False))
    print()
    rankings["top_by_mentions"] = top_mentions
    
    # 2. Top by boycott_share
    print("2. Top events by boycott_share:")
    top_share = (
        events.nlargest(20, "boycott_share")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(top_share.to_string(index=False))
    print()
    rankings["top_by_share"] = top_share
    
    # 3. Top by negative sentiment
    print("3. Top events by negative sentiment (neg_share):")
    top_neg = (
        events.nlargest(20, "neg_share")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(top_neg.to_string(index=False))
    print()
    rankings["top_by_neg_sentiment"] = top_neg
    
    # 4. Most news-backed
    print("4. Most news-backed events (by rp_events):")
    top_news = (
        events.nlargest(20, "rp_events")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(top_news.to_string(index=False))
    print()
    rankings["top_by_news"] = top_news
    
    # 5. Highest CAR
    print("5. Highest CAR events:")
    top_car = (
        events[events["car"].notna()].nlargest(20, "car")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(top_car.to_string(index=False))
    print()
    rankings["top_by_car"] = top_car
    
    # 6. Lowest CAR
    print("6. Lowest CAR events:")
    bottom_car = (
        events[events["car"].notna()].nsmallest(20, "car")[
            [
                "brand",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
                "car",
                "theme_primary_mode",
                "ideology_mode",
            ]
        ]
        .copy()
    )
    print(bottom_car.to_string(index=False))
    print()
    rankings["bottom_by_car"] = bottom_car
    
    # Combine all rankings
    all_rankings = pd.concat(
        [
            top_mentions.assign(ranking_type="top_by_mentions"),
            top_share.assign(ranking_type="top_by_share"),
            top_neg.assign(ranking_type="top_by_neg_sentiment"),
            top_news.assign(ranking_type="top_by_news"),
            top_car.assign(ranking_type="top_by_car"),
            bottom_car.assign(ranking_type="bottom_by_car"),
        ],
        ignore_index=True,
    )
    
    # Save
    output_path = PROJECT_ROOT / "data" / "processed" / "top_boycotts_overview.csv"
    all_rankings.to_csv(output_path, index=False)
    
    print("=" * 70)
    print("EXPLORATION COMPLETE")
    print("=" * 70)
    print(f"\n✓ Saved {output_path}")
    print(f"  Total rows: {len(all_rankings)}")


if __name__ == "__main__":
    main()

