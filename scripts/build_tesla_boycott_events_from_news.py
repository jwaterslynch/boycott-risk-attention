#!/usr/bin/env python3
"""
Build Tesla boycott events directly from RavenPack news text.

Since Tesla has no Brandwatch data, we identify boycott events by searching
RavenPack EVENT_TEXT and TITLE fields for boycott-related keywords.

This creates a Tesla-specific event list that can be used by tesla_event_study.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

RAW = PROJECT_ROOT / "data" / "raw" / "ravenpack"
OUT = PROJECT_ROOT / "data" / "processed"


def find_tesla_boycott_events() -> pd.DataFrame:
    """
    Find Tesla boycott-related events in RavenPack data.
    
    Returns DataFrame with columns: brand, event_id, event_date, and metadata.
    """
    # Find RavenPack file
    rp_candidates = list(RAW.glob("events_all_brands*.csv")) + list(RAW.glob("events_all_brands*.parquet"))
    
    if not rp_candidates:
        raise FileNotFoundError(
            f"Could not find RavenPack events file in {RAW}. "
            "Expected: events_all_brands_2019_2024.csv or similar"
        )
    
    rp_path = rp_candidates[0]
    print(f"Loading RavenPack data from: {rp_path.name}")
    
    # Load data
    if rp_path.suffix == ".parquet":
        df = pd.read_parquet(rp_path)
    else:
        df = pd.read_csv(rp_path, low_memory=False)
    
    print(f"  Total rows: {len(df):,}")
    
    # Filter to Tesla
    tesla = df[df["RP_ENTITY_ID"] == "228D42"].copy()
    print(f"  Tesla events: {len(tesla):,}")
    
    if tesla.empty:
        raise ValueError("No Tesla events found in RavenPack data")
    
    # Check date range
    if "TIMESTAMP_UTC" in tesla.columns:
        tesla["date"] = pd.to_datetime(tesla["TIMESTAMP_UTC"])
        print(f"  Date range: {tesla['date'].min()} to {tesla['date'].max()}")
        print(f"  Events in 2025: {(tesla['date'] >= '2025-01-01').sum()}")
        print(f"  Note: If 2025 events are missing, re-export RavenPack data")
    
    # Define boycott keywords
    boycott_keywords = [
        "boycott",
        "boycotting", 
        "boycotts",
        "call to boycott",
        "calls to boycott",
        "stop buying",
        "stop buying tesla",
        "cancel tesla",
        "divest from tesla",
        "divest tesla",
        "tesla boycott",
        "boycott tesla",
        "avoid tesla",
        "avoid buying tesla",
        "protest tesla",
        "tesla protest",
    ]
    
    # Find text columns
    text_cols = []
    for col in ["EVENT_TEXT", "TITLE", "headline", "story_body", "story_text"]:
        if col in tesla.columns:
            text_cols.append(col)
    
    if not text_cols:
        raise ValueError(
            f"No text columns found to search. Available columns: {list(tesla.columns)[:20]}"
        )
    
    print(f"\nSearching text columns: {text_cols}")
    print(f"Keywords: {len(boycott_keywords)}")
    
    # Build boolean mask for boycott-related stories
    is_boycott = np.zeros(len(tesla), dtype=bool)
    
    for keyword in boycott_keywords:
        for col in text_cols:
            if col in tesla.columns:
                col_mask = tesla[col].fillna("").astype(str).str.contains(
                    keyword, case=False, na=False, regex=False
                )
                is_boycott |= col_mask
    
    tesla_boycott = tesla[is_boycott].copy()
    print(f"\n{'='*60}")
    print(f"TESLA BOYCOTT-RELATED STORIES FOUND: {len(tesla_boycott)}")
    print(f"{'='*60}")
    
    if tesla_boycott.empty:
        print("\n⚠️  No boycott-related stories found.")
        print("   Possible reasons:")
        print("   1. Date range doesn't include recent boycott episodes (check if 2025 data is missing)")
        print("   2. Keywords need expansion")
        print("   3. Boycott stories are in different fields or format")
        return pd.DataFrame(columns=["brand", "event_id", "event_date"])
    
    # Show sample
    print("\nSample boycott events:")
    sample = tesla_boycott.sort_values("TIMESTAMP_UTC").head(10)
    for idx, row in sample.iterrows():
        date_str = str(row.get("TIMESTAMP_UTC", ""))[:19]
        title = str(row.get("TITLE", ""))[:100] if pd.notna(row.get("TITLE")) else ""
        event_text = str(row.get("EVENT_TEXT", ""))[:150] if pd.notna(row.get("EVENT_TEXT")) else ""
        text = title or event_text
        print(f"  {date_str}: {text}...")
    
    # Construct events (collapse to one per date)
    tesla_boycott["event_date"] = pd.to_datetime(tesla_boycott["TIMESTAMP_UTC"]).dt.normalize()
    
    # Group by date and take first headline/title as representative
    events = (
        tesla_boycott
        .sort_values("TIMESTAMP_UTC")
        .groupby("event_date")
        .agg({
            "TITLE": "first" if "TITLE" in tesla_boycott.columns else lambda x: "",
            "EVENT_TEXT": "first" if "EVENT_TEXT" in tesla_boycott.columns else lambda x: "",
            "TIMESTAMP_UTC": "first",
        })
        .reset_index()
    )
    
    events["brand"] = "tesla"
    events["event_id"] = "tesla_" + events["event_date"].dt.strftime("%Y%m%d")
    
    # Select final columns
    final_cols = ["brand", "event_id", "event_date"]
    if "TITLE" in events.columns:
        final_cols.append("TITLE")
    if "EVENT_TEXT" in events.columns:
        final_cols.append("EVENT_TEXT")
    
    events = events[final_cols].copy()
    
    print(f"\n{'='*60}")
    print(f"UNIQUE BOYCOTT EVENT DATES: {len(events)}")
    print(f"{'='*60}")
    
    return events


def main() -> None:
    """Main entry point."""
    print("=" * 70)
    print("BUILDING TESLA BOYCOTT EVENTS FROM RAVENPACK NEWS")
    print("=" * 70)
    print()
    
    events = find_tesla_boycott_events()
    
    if events.empty:
        print("\n⚠️  No events to save. Check date range and keywords.")
        return
    
    # Save
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / "tesla_boycott_events_from_news.csv"
    events.to_csv(out_path, index=False)
    
    print(f"\n✓ Saved Tesla boycott events to: {out_path}")
    print(f"  Total events: {len(events)}")
    print(f"  Date range: {events['event_date'].min()} to {events['event_date'].max()}")
    print()
    print("Next steps:")
    print("  1. Review events: python -c \"import pandas as pd; print(pd.read_csv('data/processed/tesla_boycott_events_from_news.csv'))\"")
    print("  2. Update tesla_event_study.py to use this event list")
    print("  3. Run: python scripts/tesla_event_study.py")


if __name__ == "__main__":
    main()

