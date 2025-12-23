#!/usr/bin/env python3
"""Categorize RavenPack boycott-filtered events as real boycott coverage vs incidental mentions."""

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


def categorize_event(row):
    """Categorize event as real boycott coverage vs incidental mention."""
    title = str(row.get('TITLE', '')).lower()
    event_text = str(row.get('EVENT_TEXT', '')).lower()
    combined = f"{title} {event_text}"
    matched_keywords = row['matched_keywords']
    
    # Explicit boycott mentions
    explicit_boycott = any(kw in ['boycott', 'boycotting', 'boycotts', 'boycotted', 'bds'] 
                          for kw in matched_keywords)
    
    # Consumer boycott context (gaza, palestine, fair food, ciw)
    consumer_boycott = any(kw in ['gaza', 'palestine', 'israel', 'fair food', 'ciw', 'free palestine'] 
                          for kw in matched_keywords)
    
    # Union/labor context
    union_labor = any(kw in ['union', 'strike', 'labor'] for kw in matched_keywords)
    
    # Categorize
    if explicit_boycott:
        if 'earnings' in combined or 'profit' in combined or 'cost' in combined:
            return "INCIDENTAL: Boycott mentioned in earnings/financial context"
        else:
            return "REAL: Explicit boycott coverage"
    elif consumer_boycott:
        return "REAL: Consumer boycott campaign (Gaza/Fair Food)"
    elif union_labor:
        if 'cost' in combined or 'margin' in combined or 'earnings' in combined:
            return "INCIDENTAL: Labor costs, not boycott"
        elif 'strike' in combined or 'union' in combined:
            return "UNCLEAR: Union strike (could trigger consumer boycott)"
        else:
            return "INCIDENTAL: General labor news"
    else:
        return "UNKNOWN: Matched but unclear why"


def main():
    """Show categorized boycott-filtered events."""
    print("=" * 80)
    print("RAVENPACK BOYCOTT FILTER: REAL COVERAGE VS INCIDENTAL MENTIONS")
    print("=" * 80)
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
    
    # Categorize events
    boycott_events['category'] = boycott_events.apply(categorize_event, axis=1)
    
    # Show category breakdown
    print("=" * 80)
    print("CATEGORY BREAKDOWN")
    print("=" * 80)
    print()
    category_counts = boycott_events['category'].value_counts()
    for category, count in category_counts.items():
        pct = 100 * count / len(boycott_events)
        print(f"  {category:60s}: {count:>3} ({pct:>5.1f}%)")
    print()
    
    # Show all REAL boycott coverage first
    real_boycott = boycott_events[boycott_events['category'].str.startswith('REAL')].copy()
    print("=" * 80)
    print(f"REAL BOYCOTT COVERAGE ({len(real_boycott)} events)")
    print("=" * 80)
    print()
    
    if len(real_boycott) > 0:
        for idx, (_, row) in enumerate(real_boycott.iterrows(), 1):
            print(f"\n{'─'*80}")
            print(f"EVENT {idx}/{len(real_boycott)}")
            print(f"{'─'*80}")
            print(f"Entity:      {row['ENTITY_NAME']}")
            print(f"Date:        {row['TIMESTAMP_UTC']}")
            print(f"Event Type:  {row.get('TYPE', 'N/A')}")
            print(f"Matched:     {', '.join(row['matched_keywords'])}")
            print(f"Category:    {row['category']}")
            print()
            print(f"Title:")
            title = str(row.get('TITLE', 'N/A'))
            print(f"  {title}")
            print()
            print(f"Event Text (first 300 chars):")
            event_text = str(row.get('EVENT_TEXT', 'N/A'))
            if len(event_text) > 300:
                event_text = event_text[:300] + "..."
            print(f"  {event_text}")
            print()
    else:
        print("  No events categorized as REAL boycott coverage.")
        print()
    
    # Show sample of INCIDENTAL mentions
    incidental = boycott_events[boycott_events['category'].str.startswith('INCIDENTAL')].copy()
    print("=" * 80)
    print(f"INCIDENTAL MENTIONS (Sample of {min(10, len(incidental))} events)")
    print("=" * 80)
    print()
    
    if len(incidental) > 0:
        sample = incidental.sample(n=min(10, len(incidental)), random_state=42)
        for idx, (_, row) in enumerate(sample.iterrows(), 1):
            print(f"\n{'─'*80}")
            print(f"EVENT {idx}/{len(sample)}")
            print(f"{'─'*80}")
            print(f"Entity:      {row['ENTITY_NAME']}")
            print(f"Date:        {row['TIMESTAMP_UTC']}")
            print(f"Event Type:  {row.get('TYPE', 'N/A')}")
            print(f"Matched:     {', '.join(row['matched_keywords'])}")
            print(f"Category:    {row['category']}")
            print()
            print(f"Title:")
            title = str(row.get('TITLE', 'N/A'))
            print(f"  {title}")
            print()
    else:
        print("  No events categorized as INCIDENTAL mentions.")
        print()
    
    # Show UNCLEAR cases (union strikes)
    unclear = boycott_events[boycott_events['category'].str.startswith('UNCLEAR')].copy()
    if len(unclear) > 0:
        print("=" * 80)
        print(f"UNCLEAR CASES: Union Strikes (Sample of {min(5, len(unclear))} events)")
        print("=" * 80)
        print()
        print("These are union strikes that could trigger consumer boycotts in solidarity.")
        print()
        sample = unclear.sample(n=min(5, len(unclear)), random_state=42)
        for idx, (_, row) in enumerate(sample.iterrows(), 1):
            print(f"\n{'─'*80}")
            print(f"EVENT {idx}/{len(sample)}")
            print(f"{'─'*80}")
            print(f"Entity:      {row['ENTITY_NAME']}")
            print(f"Date:        {row['TIMESTAMP_UTC']}")
            print(f"Event Type:  {row.get('TYPE', 'N/A')}")
            print(f"Title:       {row.get('TITLE', 'N/A')}")
            print()
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    real_count = len(real_boycott)
    incidental_count = len(incidental)
    unclear_count = len(unclear)
    total = len(boycott_events)
    
    print(f"Total flagged events: {total}")
    print(f"  REAL boycott coverage: {real_count} ({100*real_count/total:.1f}%)")
    print(f"  INCIDENTAL mentions: {incidental_count} ({100*incidental_count/total:.1f}%)")
    print(f"  UNCLEAR (union strikes): {unclear_count} ({100*unclear_count/total:.1f}%)")
    print()
    print("RECOMMENDATION:")
    if real_count < total * 0.5:
        print("  ⚠️  Filter is too broad. Most matches are incidental labor cost discussions.")
        print("  → Tighten filter to require explicit boycott language or consumer campaign context.")
    else:
        print("  ✓ Filter is capturing real boycott coverage.")
    print()


if __name__ == '__main__':
    main()

