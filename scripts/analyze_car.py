#!/usr/bin/env python3
"""Analyze Cumulative Abnormal Returns (CAR) for boycott events."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import polars as pl


def main():
    """Analyze CAR patterns."""
    base = Path("data/processed")
    
    print("=" * 70)
    print("CAR ANALYSIS: NEWS-BACKED VS SOCIAL-ONLY")
    print("=" * 70)
    print()
    
    # Load CAR data
    car = pl.read_parquet(base / "car.parquet")
    
    print(f"Total events with CAR: {len(car)}")
    print(f"Events by news-backed status:")
    print(car.group_by("news_backed").agg(pl.len().alias("n_events")))
    print()
    
    # CAR at +5 days
    print("=" * 70)
    print("CAR(+5) BY NEWS-BACKED STATUS")
    print("=" * 70)
    print()
    
    car5_stats = (
        car.group_by("news_backed")
        .agg([
            pl.len().alias("n_events"),
            pl.col("car").mean().round(4).alias("mean_car"),
            pl.col("car").median().round(4).alias("median_car"),
            pl.col("car").std().round(4).alias("std_car"),
            pl.col("car").min().round(4).alias("min_car"),
            pl.col("car").max().round(4).alias("max_car"),
        ])
    )
    print(car5_stats)
    print()
    
    # By brand and news-backed
    print("=" * 70)
    print("CAR(+5) BY BRAND AND NEWS-BACKED STATUS")
    print("=" * 70)
    print()
    
    car5_by_brand = (
        car.group_by(["brand", "news_backed"])
        .agg([
            pl.len().alias("n_events"),
            pl.col("car").mean().round(4).alias("mean_car"),
            pl.col("car").median().round(4).alias("median_car"),
        ])
        .sort(["brand", "news_backed"])
    )
    print(car5_by_brand)
    print()
    
    # Top and bottom events
    print("=" * 70)
    print("TOP 10 MOST NEGATIVE CAR EVENTS")
    print("=" * 70)
    print()
    
    top_negative = (
        car.select([
            "brand",
            "event_date",
            "car",
            "boycott_mentions",
            "boycott_share",
            "news_backed",
            "rp_events",
        ])
        .sort("car")
        .head(10)
    )
    print(top_negative)
    print()
    
    print("=" * 70)
    print("TOP 10 MOST POSITIVE CAR EVENTS")
    print("=" * 70)
    print()
    
    top_positive = (
        car.select([
            "brand",
            "event_date",
            "car",
            "boycott_mentions",
            "boycott_share",
            "news_backed",
            "rp_events",
        ])
        .sort("car", descending=True)
        .head(10)
    )
    print(top_positive)
    print()
    
    # Largest boycott events
    print("=" * 70)
    print("TOP 10 LARGEST BOYCOTT EVENTS (by mentions)")
    print("=" * 70)
    print()
    
    largest = (
        car.select([
            "brand",
            "event_date",
            "car",
            "boycott_mentions",
            "boycott_share",
            "news_backed",
            "rp_events",
        ])
        .sort("boycott_mentions", descending=True)
        .head(10)
    )
    print(largest)
    print()
    
    # Summary statistics
    print("=" * 70)
    print("SUMMARY STATISTICS")
    print("=" * 70)
    print()
    
    print(f"Overall mean CAR: {car['car'].mean():.4f}")
    print(f"Overall median CAR: {car['car'].median():.4f}")
    print(f"Overall std CAR: {car['car'].std():.4f}")
    print()
    
    news_backed = car.filter(pl.col("news_backed"))
    social_only = car.filter(~pl.col("news_backed"))
    
    print(f"News-backed events (n={len(news_backed)}):")
    print(f"  Mean CAR: {news_backed['car'].mean():.4f}")
    print(f"  Median CAR: {news_backed['car'].median():.4f}")
    print()
    
    print(f"Social-only events (n={len(social_only)}):")
    print(f"  Mean CAR: {social_only['car'].mean():.4f}")
    print(f"  Median CAR: {social_only['car'].median():.4f}")
    print()
    
    # Difference
    diff = news_backed['car'].mean() - social_only['car'].mean()
    print(f"Difference (news-backed - social-only): {diff:.4f}")
    print()
    
    print("=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()

