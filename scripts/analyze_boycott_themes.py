#!/usr/bin/env python3
"""Analyze boycott events by theme, ideology, and trigger type."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Analyze themes, ideologies, and triggers."""
    print("=" * 70)
    print("ANALYZING BOYCOTT THEMES, IDEOLOGIES, AND TRIGGERS")
    print("=" * 70)
    print()
    
    # Load coded events
    coded_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_coded.parquet"
    
    if not coded_path.exists():
        print(f"⚠️  Coded events not found: {coded_path}")
        print("   Run: python scripts/aggregate_boycott_coding.py")
        print("   (After coding boycott_text_coding_template.csv)")
        return
    
    print(f"Loading coded events: {coded_path}...")
    events = pd.read_parquet(coded_path)
    print(f"  Loaded {len(events)} events")
    print()
    
    # Filter to events with coding
    coded_events = events[
        events["theme_primary_mode"].notna() & (events["theme_primary_mode"] != "")
    ].copy()
    
    if len(coded_events) == 0:
        print("⚠️  No events have been coded yet.")
        print("   Please code some samples in boycott_text_coding_template.csv")
        print("   Then run: python scripts/aggregate_boycott_coding.py")
        return
    
    print(f"Events with coding: {len(coded_events)}")
    print()
    
    # 1. Theme summary
    print("=" * 70)
    print("1. THEME SUMMARY")
    print("=" * 70)
    print()
    
    theme_summary = (
        coded_events.groupby("theme_primary_mode")
        .agg({
            "brand": "count",
            "boycott_mentions": ["mean", "sum"],
            "boycott_share": "mean",
            "news_backed": "sum",
            "car": ["mean", "median"],
        })
        .round(4)
    )
    theme_summary.columns = [
        "n_events",
        "mean_boycott_mentions",
        "total_boycott_mentions",
        "mean_boycott_share",
        "n_news_backed",
        "mean_car",
        "median_car",
    ]
    theme_summary = theme_summary.sort_values("n_events", ascending=False)
    
    print(theme_summary)
    print()
    
    # Save theme summary
    output_dir = PROJECT_ROOT / "data" / "processed"
    theme_path = output_dir / "boycott_theme_summary.csv"
    theme_summary.to_csv(theme_path)
    print(f"✓ Saved {theme_path}")
    print()
    
    # 2. Ideology summary
    print("=" * 70)
    print("2. IDEOLOGY SUMMARY")
    print("=" * 70)
    print()
    
    ideology_summary = (
        coded_events.groupby("ideology_mode")
        .agg({
            "brand": "count",
            "boycott_mentions": ["mean", "sum"],
            "boycott_share": "mean",
            "news_backed": "sum",
            "car": ["mean", "median"],
        })
        .round(4)
    )
    ideology_summary.columns = [
        "n_events",
        "mean_boycott_mentions",
        "total_boycott_mentions",
        "mean_boycott_share",
        "n_news_backed",
        "mean_car",
        "median_car",
    ]
    ideology_summary = ideology_summary.sort_values("n_events", ascending=False)
    
    print(ideology_summary)
    print()
    
    # Save ideology summary
    ideology_path = output_dir / "boycott_ideology_summary.csv"
    ideology_summary.to_csv(ideology_path)
    print(f"✓ Saved {ideology_path}")
    print()
    
    # 3. Trigger type summary
    print("=" * 70)
    print("3. TRIGGER TYPE SUMMARY")
    print("=" * 70)
    print()
    
    trigger_summary = (
        coded_events.groupby("trigger_type_mode")
        .agg({
            "brand": "count",
            "boycott_mentions": ["mean", "sum"],
            "boycott_share": "mean",
            "news_backed": "sum",
            "car": ["mean", "median"],
        })
        .round(4)
    )
    trigger_summary.columns = [
        "n_events",
        "mean_boycott_mentions",
        "total_boycott_mentions",
        "mean_boycott_share",
        "n_news_backed",
        "mean_car",
        "median_car",
    ]
    trigger_summary = trigger_summary.sort_values("n_events", ascending=False)
    
    print(trigger_summary)
    print()
    
    # Save trigger summary
    trigger_path = output_dir / "boycott_trigger_summary.csv"
    trigger_summary.to_csv(trigger_path)
    print(f"✓ Saved {trigger_path}")
    print()
    
    # 4. Cross-tabs
    print("=" * 70)
    print("4. CROSS-TABS")
    print("=" * 70)
    print()
    
    print("Theme × Brand:")
    theme_brand = pd.crosstab(
        coded_events["theme_primary_mode"],
        coded_events["brand"],
        margins=True,
    )
    print(theme_brand)
    print()
    
    print("Ideology × Brand:")
    ideology_brand = pd.crosstab(
        coded_events["ideology_mode"],
        coded_events["brand"],
        margins=True,
    )
    print(ideology_brand)
    print()
    
    # Save cross-tabs
    theme_brand_path = output_dir / "boycott_theme_brand_crosstab.csv"
    ideology_brand_path = output_dir / "boycott_ideology_brand_crosstab.csv"
    
    theme_brand.to_csv(theme_brand_path)
    ideology_brand.to_csv(ideology_brand_path)
    
    print(f"✓ Saved {theme_brand_path}")
    print(f"✓ Saved {ideology_brand_path}")
    print()
    
    print("=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()

