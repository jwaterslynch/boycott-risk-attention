#!/usr/bin/env python3
"""Inspect what the boycott filter is actually matching in RavenPack."""

from __future__ import annotations

import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

RAVENPACK_FILE = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"

# Boycott-related keywords (same as in link_ravenpack.py)
BOYCOTT_KEYWORDS = [
    'boycott',
    'boycotting',
    'boycotts',
    'boycotted',
    'bds',  # Boycott, Divestment, Sanctions
    'fair food',  # Wendy's campaign
    'ciw',  # Coalition of Immokalee Workers
    'free palestine',  # Gaza context
    'palestine',
    'gaza',
    'israel',
    'union',  # Union-related boycotts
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
    """Show what the boycott filter is matching."""
    print("=" * 70)
    print("RAVENPACK BOYCOTT FILTER INSPECTION")
    print("=" * 70)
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
    
    # Show breakdown by matched keyword
    print("Breakdown by matched keyword:")
    all_keywords = []
    for keywords in boycott_events['matched_keywords']:
        all_keywords.extend(keywords)
    keyword_counts = pd.Series(all_keywords).value_counts()
    for keyword, count in keyword_counts.items():
        print(f"  {keyword:20s}: {count:>4,}")
    print()
    
    # Show 20 sample events
    print("=" * 70)
    print("20 SAMPLE BOYCOTT-RELATED EVENTS")
    print("=" * 70)
    print()
    
    # Sample 20 events (stratified by brand if possible)
    sample_size = min(20, len(boycott_events))
    if len(boycott_events) > sample_size:
        # Try to get samples from each brand
        samples = []
        events_per_brand = sample_size // len(our_brands)
        for brand in our_brands:
            brand_events = boycott_events[boycott_events['ENTITY_NAME'] == brand]
            if len(brand_events) > 0:
                n = min(events_per_brand, len(brand_events))
                samples.append(brand_events.sample(n=n, random_state=42))
        
        # Fill remaining slots with random
        remaining = sample_size - sum(len(s) for s in samples)
        if remaining > 0:
            remaining_events = boycott_events[~boycott_events.index.isin(
                pd.concat(samples).index
            )]
            if len(remaining_events) > 0:
                samples.append(remaining_events.sample(n=min(remaining, len(remaining_events)), random_state=42))
        
        sample = pd.concat(samples).head(sample_size)
    else:
        sample = boycott_events
    
    # Display samples
    for idx, (_, row) in enumerate(sample.iterrows(), 1):
        print(f"\n{'='*70}")
        print(f"EVENT {idx}/{len(sample)}")
        print(f"{'='*70}")
        print(f"Entity:      {row['ENTITY_NAME']}")
        print(f"Date:        {row['TIMESTAMP_UTC']}")
        print(f"Event Type:  {row.get('TYPE', 'N/A')}")
        print(f"Matched:     {', '.join(row['matched_keywords'])}")
        print()
        print(f"Title:")
        title = str(row.get('TITLE', 'N/A'))
        print(f"  {title}")
        print()
        print(f"Event Text (first 200 chars):")
        event_text = str(row.get('EVENT_TEXT', 'N/A'))
        if len(event_text) > 200:
            event_text = event_text[:200] + "..."
        print(f"  {event_text}")
        print()
    
    # Summary statistics
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print(f"Total events in file: {len(df):,}")
    print(f"Events flagged as boycott-related: {len(boycott_events):,} ({100*len(boycott_events)/len(df):.2f}%)")
    print()
    print("Breakdown by brand:")
    for brand in our_brands:
        brand_total = len(df[df['ENTITY_NAME'] == brand])
        brand_boycott = len(boycott_events[boycott_events['ENTITY_NAME'] == brand])
        if brand_total > 0:
            print(f"  {brand:40s}: {brand_boycott:>4,} / {brand_total:>6,} ({100*brand_boycott/brand_total:>5.2f}%)")
    print()
    print("Breakdown by event type (top 10):")
    type_counts = boycott_events['TYPE'].value_counts().head(10)
    for event_type, count in type_counts.items():
        print(f"  {event_type:40s}: {count:>4,}")
    print()


if __name__ == '__main__':
    main()


