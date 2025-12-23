#!/usr/bin/env python3
"""Show 20 RavenPack events flagged as boycott-related for manual review."""

from __future__ import annotations

import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

RAVENPACK_FILE = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"

# Boycott-related keywords (same as in link_ravenpack.py)
BOYCOTT_KEYWORDS = [
    'boycott',
    'boycotting',
    'boycotts',
    'boycotted',
    'bds',
    'fair food',
    'ciw',
    'free palestine',
    'palestine',
    'gaza',
    'israel',
    'union',
    'strike',
    'labor',
]


def normalize_text(text):
    """Normalize text for keyword matching."""
    if pd.isna(text) or text == '':
        return ''
    return str(text).lower()


def is_boycott_related(title, event_text):
    """Check if RavenPack event is boycott-related (same logic as link_ravenpack.py)."""
    combined = f"{title} {event_text}"
    text_lower = normalize_text(combined)
    
    matched_keywords = []
    for keyword in BOYCOTT_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
            matched_keywords.append(keyword)
    
    return len(matched_keywords) > 0, matched_keywords


def main():
    """Show 20 boycott-flagged events for manual review."""
    print("=" * 80)
    print("20 RAVENPACK EVENTS FLAGGED AS 'BOYCOTT-RELATED'")
    print("=" * 80)
    print()
    print("Review these to determine if filter is catching real boycott coverage")
    print("or incidental mentions (e.g., 'boycott' in earnings discussions).")
    print()
    
    # Load RavenPack data
    print("Loading RavenPack data...", end=" ", flush=True)
    df = pd.read_csv(RAVENPACK_FILE, low_memory=False)
    print(f"✓ {len(df):,} events")
    print()
    
    # Filter to our brands
    brand_mapping = {
        'Starbucks Corp.': 'starbucks',
        'Chipotle Mexican Grill Inc.': 'chipotle',
        "The Wendy's Co.": 'wendy',
        'Krispy Kreme Inc.': 'krispykreme',
    }
    
    our_brands = list(brand_mapping.keys())
    df = df[df['ENTITY_NAME'].isin(our_brands)].copy()
    print(f"Filtered to our brands: {len(df):,} events")
    print()
    
    # Apply boycott filter
    print("Applying boycott filter...")
    results = df.apply(
        lambda row: is_boycott_related(
            row.get('TITLE', ''),
            row.get('EVENT_TEXT', '')
        ),
        axis=1
    )
    
    df['is_boycott_related'] = [r[0] for r in results]
    df['matched_keywords'] = [r[1] for r in results]
    
    boycott_events = df[df['is_boycott_related']].copy()
    print(f"Events flagged as boycott-related: {len(boycott_events):,}")
    print()
    
    # Sort by date (most recent first) and take 20
    boycott_events = boycott_events.sort_values('TIMESTAMP_UTC', ascending=False)
    sample = boycott_events.head(20)
    
    # Display each event
    for idx, (_, row) in enumerate(sample.iterrows(), 1):
        print(f"\n{'='*80}")
        print(f"EVENT {idx}/20")
        print(f"{'='*80}")
        print(f"Entity Name:  {row['ENTITY_NAME']}")
        print(f"Date:         {row['TIMESTAMP_UTC']}")
        print(f"Event Type:   {row.get('TYPE', 'N/A')}")
        print(f"Matched:      {', '.join(row['matched_keywords'])}")
        print()
        print(f"Title/Headline:")
        title = str(row.get('TITLE', 'N/A'))
        print(f"  {title}")
        print()
        print(f"Event Text (first 200 chars):")
        event_text = str(row.get('EVENT_TEXT', 'N/A'))
        if len(event_text) > 200:
            event_text = event_text[:200] + "..."
        print(f"  {event_text}")
        print()
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    print(f"Total events flagged: {len(boycott_events):,}")
    print(f"Showing: 20 (most recent)")
    print()
    print("KEYWORDS MATCHED:")
    all_keywords = []
    for keywords in boycott_events['matched_keywords']:
        all_keywords.extend(keywords)
    keyword_counts = pd.Series(all_keywords).value_counts()
    for keyword, count in keyword_counts.items():
        print(f"  {keyword:20s}: {count:>4,}")
    print()
    print("BREAKDOWN BY BRAND:")
    for brand in our_brands:
        brand_count = len(boycott_events[boycott_events['ENTITY_NAME'] == brand])
        if brand_count > 0:
            print(f"  {brand:40s}: {brand_count:>4,}")
    print()


if __name__ == '__main__':
    main()

