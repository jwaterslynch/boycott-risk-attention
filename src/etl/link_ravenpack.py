#!/usr/bin/env python3
"""Step 4.3: Link RavenPack events to brand-day panel."""

from __future__ import annotations

import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"
RAVENPACK_FILE = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"

# Brand name mapping: RavenPack entity name → our brand name
BRAND_MAPPING = {
    'Starbucks Corp.': 'starbucks',
    'Chipotle Mexican Grill Inc.': 'chipotle',
    "The Wendy's Co.": 'wendy',
    'Krispy Kreme Inc.': 'krispykreme',
    # Note: Tesla excluded from main analysis
}

# Boycott-related keywords for filtering RavenPack events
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
    """Check if RavenPack event is boycott-related."""
    combined = f"{title} {event_text}"
    text_lower = normalize_text(combined)
    
    for keyword in BOYCOTT_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
            return True
    
    return False


def load_ravenpack():
    """Load and filter RavenPack events."""
    print("Loading RavenPack data...", end=" ", flush=True)
    df = pd.read_csv(RAVENPACK_FILE, low_memory=False)
    print(f"✓ {len(df):,} events")
    print()
    
    # Filter to brands we care about
    df = df[df['ENTITY_NAME'].isin(BRAND_MAPPING.keys())].copy()
    print(f"  Filtered to our brands: {len(df):,} events")
    
    # Map entity names to our brand names
    df['brand'] = df['ENTITY_NAME'].map(BRAND_MAPPING)
    df = df[df['brand'].notna()].copy()
    
    # Parse timestamp to date
    df['timestamp'] = pd.to_datetime(df['TIMESTAMP_UTC'], errors='coerce')
    df = df[df['timestamp'].notna()].copy()
    df['date_only'] = df['timestamp'].dt.date
    
    # Filter for boycott-related events
    df['is_boycott_related'] = df.apply(
        lambda row: is_boycott_related(
            row.get('TITLE', ''),
            row.get('EVENT_TEXT', '')
        ),
        axis=1
    )
    
    boycott_events = df[df['is_boycott_related']].copy()
    print(f"  Boycott-related events: {len(boycott_events):,}")
    print()
    
    return boycott_events


def link_to_layer2(ravenpack_events, layer2):
    """Link RavenPack events to Layer 2 brand-day panel."""
    print("Linking RavenPack events to Layer 2...")
    
    # Aggregate RavenPack events by brand-date
    ravenpack_agg = ravenpack_events.groupby(['brand', 'date_only']).agg(
        ravenpack_event_count=('RP_DOCUMENT_ID', 'count'),
        ravenpack_titles=('TITLE', lambda x: ' | '.join(x.astype(str).head(3).tolist())),  # First 3 titles
    ).reset_index()
    
    # Merge into Layer 2
    layer2 = layer2.merge(
        ravenpack_agg,
        on=['brand', 'date_only'],
        how='left'
    )
    
    # Create news_backed flag: boycott activity AND RavenPack event on same day
    layer2['news_backed'] = (
        (layer2['boycott_mentions'] > 0) & 
        (layer2['ravenpack_event_count'].notna())
    )
    
    # Fill missing values
    layer2['ravenpack_event_count'] = layer2['ravenpack_event_count'].fillna(0).astype(int)
    layer2['news_backed'] = layer2['news_backed'].fillna(False).astype(bool)
    
    print(f"  Brand-days with RavenPack events: {(layer2['ravenpack_event_count'] > 0).sum():,}")
    print(f"  News-backed boycott days: {layer2['news_backed'].sum():,}")
    print()
    
    return layer2


def main():
    """Link RavenPack events to Layer 2."""
    print("=" * 70)
    print("PHASE 4.3: LINK RAVENPACK EVENTS")
    print("=" * 70)
    print()
    
    # Load RavenPack events
    ravenpack_events = load_ravenpack()
    
    # Show sample boycott events
    print("Sample boycott-related RavenPack events:")
    sample = ravenpack_events[['brand', 'date_only', 'TITLE', 'EVENT_TEXT']].head(10)
    for _, row in sample.iterrows():
        title = str(row['TITLE'])[:80] if pd.notna(row['TITLE']) else ''
        print(f"  {row['brand']:12s} {row['date_only']}: {title}...")
    print()
    
    # Load Layer 2
    print("Loading Layer 2...", end=" ", flush=True)
    layer2 = pd.read_parquet(LAYER2_FILE)
    print(f"✓ {len(layer2):,} brand-days")
    print()
    
    # Link events
    layer2 = link_to_layer2(ravenpack_events, layer2)
    
    # Save Layer 2 with RavenPack linkage
    print("Saving Layer 2 with RavenPack linkage...", end=" ", flush=True)
    layer2.to_parquet(LAYER2_FILE, index=False)
    layer2.to_csv(OUTPUT_DIR / 'layer2_brand_day_panel.csv', index=False)
    print("✓")
    print()
    
    # Print summary
    print("=" * 70)
    print("RAVENPACK LINKAGE SUMMARY")
    print("=" * 70)
    print()
    
    total_boycott_days = (layer2['boycott_mentions'] > 0).sum()
    news_backed_days = layer2['news_backed'].sum()
    news_backed_pct = 100 * news_backed_days / total_boycott_days if total_boycott_days > 0 else 0
    
    print(f"Brand-days with boycott activity: {total_boycott_days:,}")
    print(f"News-backed boycott days: {news_backed_days:,} ({news_backed_pct:.1f}%)")
    print()
    
    print("Top 10 news-backed boycott days:")
    top_news = layer2[layer2['news_backed']].nlargest(10, 'boycott_mentions')[
        ['brand', 'date_only', 'boycott_mentions', 'ravenpack_event_count', 'ravenpack_titles']
    ]
    for _, row in top_news.iterrows():
        titles = str(row['ravenpack_titles'])[:60] if pd.notna(row['ravenpack_titles']) else ''
        print(f"  {row['brand']:12s} {row['date_only']}: {row['boycott_mentions']:>3} mentions, "
              f"{row['ravenpack_event_count']} RP events")
        if titles:
            print(f"    {titles}...")
    print()
    
    print("=" * 70)
    print("NEXT STEP: Create Layer 3 documentation (Step 4.4)")
    print("=" * 70)
    print()
    
    return layer2


if __name__ == '__main__':
    main()

