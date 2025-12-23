#!/usr/bin/env python3
"""Quick analyses of the combined boycott + news panel."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import polars as pl

PANEL_PATH = PROJECT_ROOT / "data" / "processed" / "combined_boycott_news_panel.parquet"


def analysis_a_crosstab():
    """A. Basic cross-tab: events by brand and type."""
    print("=" * 70)
    print("A. EVENTS BY BRAND AND NEWS-BACKED STATUS")
    print("=" * 70)
    print()
    
    df = pl.read_parquet(PANEL_PATH)
    events = df.filter(pl.col("is_boycott_event"))
    
    print("Events by brand and news-backed status:")
    result = (
        events.group_by(["brand"])
        .agg([
            pl.len().alias("event_weeks"),
            pl.col("rp_events").gt(0).sum().alias("news_backed_weeks"),
            pl.col("rp_events").eq(0).sum().alias("social_only_weeks"),
        ])
        .sort("brand")
    )
    print(result)
    print()
    
    print("Non-event weeks with RP coverage:")
    result2 = (
        df.filter(~pl.col("is_boycott_event"))
        .group_by("brand")
        .agg([
            pl.len().alias("non_event_weeks"),
            pl.col("rp_events").gt(0).sum().alias("rp_weeks_non_event")
        ])
        .sort("brand")
    )
    print(result2)
    print()


def analysis_b_intensity():
    """B. Intensity differences: news-backed vs social-only."""
    print("=" * 70)
    print("B. INTENSITY: NEWS-BACKED VS SOCIAL-ONLY")
    print("=" * 70)
    print()
    
    df = pl.read_parquet(PANEL_PATH)
    events = df.filter(pl.col("is_boycott_event"))
    
    events = events.with_columns(
        (pl.col("rp_events") > 0).alias("news_backed")
    )
    
    result = (
        events.group_by("news_backed")
        .agg([
            pl.len().alias("n_events"),
            pl.col("boycott_mentions").mean().round(1).alias("mean_boycott_mentions"),
            pl.col("boycott_share").mean().round(3).alias("mean_boycott_share"),
            pl.col("neg_share").mean().round(3).alias("mean_neg_share"),
        ])
    )
    print(result)
    print()


def analysis_c_brand_patterns():
    """C. Brand-specific patterns."""
    print("=" * 70)
    print("C. BRAND-SPECIFIC PATTERNS (Top Events)")
    print("=" * 70)
    print()
    
    df = pl.read_parquet(PANEL_PATH)
    events = df.filter(pl.col("is_boycott_event"))
    
    for brand in ["starbucks", "wendy", "chipotle"]:
        print(f"\n{'=' * 70}")
        print(f"{brand.upper()}")
        print("=" * 70)
        
        sub = events.filter(pl.col("brand") == brand)
        
        if len(sub) == 0:
            print(f"No boycott events for {brand}")
            continue
        
        # Top events by boycott_mentions
        top_events = (
            sub.select([
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "rp_events",
                (pl.col("rp_events") > 0).alias("news_backed")
            ])
            .sort("boycott_mentions", descending=True)
            .head(10)
        )
        
        print(f"\nTop 10 boycott events (by boycott_mentions):")
        print(top_events)
        
        # Summary stats
        print(f"\nSummary for {brand}:")
        print(f"  Total boycott events: {len(sub)}")
        print(f"  News-backed: {(sub['rp_events'] > 0).sum()}")
        print(f"  Social-only: {(sub['rp_events'] == 0).sum()}")
        print(f"  Mean boycott_mentions: {sub['boycott_mentions'].mean():.1f}")
        print(f"  Mean boycott_share: {sub['boycott_share'].mean():.3f}")


def main():
    """Run all analyses."""
    if not PANEL_PATH.exists():
        print(f"❌ Combined panel not found: {PANEL_PATH}")
        print("Run: python scripts/build_combined_boycott_news_panel.py")
        sys.exit(1)
    
    analysis_a_crosstab()
    analysis_b_intensity()
    analysis_c_brand_patterns()
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()


