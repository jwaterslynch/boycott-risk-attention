#!/usr/bin/env python3
"""Create representative sample of RavenPack events for data quality audit.

Generates:
- 100 random events across all brands/years (unfiltered)
- 10 boycott matches (from broken filter)
- 10 strike/union matches (from broken filter)

This gives a representative view of what RavenPack actually contains.
"""

from __future__ import annotations

import sys
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

RAVENPACK_FILE = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "ravenpack_audit_sample.csv"

# Brand name mapping
BRAND_MAPPING = {
    'Starbucks Corp.': 'starbucks',
    'Chipotle Mexican Grill Inc.': 'chipotle',
    "The Wendy's Co.": 'wendy',
    'Krispy Kreme Inc.': 'krispykreme',
}

# Keywords for filtering
BOYCOTT_KEYWORDS = [
    'boycott', 'boycotting', 'boycotts', 'boycotted',
    'bds', 'fair food', 'ciw',
    'free palestine', 'palestine', 'gaza', 'israel',
]

LABOR_KEYWORDS = [
    'union', 'strike', 'labor', 'labour',
    'workers', 'employee', 'staff',
]


def normalize_text(text):
    """Normalize text for keyword matching."""
    if pd.isna(text) or text == '':
        return ''
    return str(text).lower()


def matches_keywords(title, event_text, keywords):
    """Check if text matches any keywords and return which ones."""
    combined = f"{title} {event_text}"
    text_lower = normalize_text(combined)
    
    matched = []
    for keyword in keywords:
        if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
            matched.append(keyword)
    
    return matched


def main():
    """Create representative sample of RavenPack events."""
    print("=" * 80)
    print("RAVENPACK DATA QUALITY AUDIT SAMPLE")
    print("=" * 80)
    print()
    
    # Load RavenPack data
    print("Loading RavenPack data...", end=" ", flush=True)
    df = pd.read_csv(RAVENPACK_FILE, low_memory=False)
    print(f"✓ {len(df):,} total events")
    print()
    
    # Filter to our brands
    our_brands = list(BRAND_MAPPING.keys())
    df = df[df['ENTITY_NAME'].isin(our_brands)].copy()
    print(f"Filtered to our brands: {len(df):,} events")
    print()
    
    # Add brand mapping
    df['brand'] = df['ENTITY_NAME'].map(BRAND_MAPPING)
    
    # Parse timestamp
    df['timestamp'] = pd.to_datetime(df['TIMESTAMP_UTC'], errors='coerce')
    df['year'] = df['timestamp'].dt.year
    
    # Apply keyword filters
    print("Applying keyword filters...")
    df['boycott_matches'] = df.apply(
        lambda row: matches_keywords(
            row.get('TITLE', ''),
            row.get('EVENT_TEXT', ''),
            BOYCOTT_KEYWORDS
        ),
        axis=1
    )
    df['labor_matches'] = df.apply(
        lambda row: matches_keywords(
            row.get('TITLE', ''),
            row.get('EVENT_TEXT', ''),
            LABOR_KEYWORDS
        ),
        axis=1
    )
    
    df['has_boycott'] = df['boycott_matches'].apply(lambda x: len(x) > 0)
    df['has_labor'] = df['labor_matches'].apply(lambda x: len(x) > 0)
    
    boycott_events = df[df['has_boycott']].copy()
    labor_events = df[df['has_labor'] & ~df['has_boycott']].copy()  # Labor but not boycott
    
    print(f"  Boycott matches: {len(boycott_events):,}")
    print(f"  Labor/strike matches (not boycott): {len(labor_events):,}")
    print()
    
    # Sample 100 random events (unfiltered)
    print("Sampling 100 random events...")
    random_sample = df.sample(n=min(100, len(df)), random_state=42)
    random_sample['sample_type'] = 'random'
    print(f"  ✓ Sampled {len(random_sample)} events")
    print()
    
    # Sample boycott matches
    print("Sampling boycott matches...")
    if len(boycott_events) >= 10:
        boycott_sample = boycott_events.sample(n=10, random_state=42)
    else:
        boycott_sample = boycott_events.copy()
    boycott_sample['sample_type'] = 'boycott_match'
    print(f"  ✓ Sampled {len(boycott_sample)} events")
    print()
    
    # Sample labor/strike matches (not boycott)
    print("Sampling labor/strike matches...")
    if len(labor_events) >= 10:
        labor_sample = labor_events.sample(n=10, random_state=42)
    else:
        labor_sample = labor_events.copy()
    labor_sample['sample_type'] = 'labor_match'
    print(f"  ✓ Sampled {len(labor_sample)} events")
    print()
    
    # Combine samples
    print("Combining samples...")
    samples = pd.concat([
        random_sample,
        boycott_sample,
        labor_sample
    ], ignore_index=True)
    
    # Remove duplicates (if any event appears in multiple samples, keep first)
    samples = samples.drop_duplicates(subset=['RP_DOCUMENT_ID'], keep='first')
    
    print(f"  ✓ Total unique events in sample: {len(samples):,}")
    print()
    
    # Select columns for output
    output_cols = [
        'sample_type',
        'RP_DOCUMENT_ID',
        'ENTITY_NAME',
        'brand',
        'TIMESTAMP_UTC',
        'year',
        'TYPE',
        'TITLE',
        'EVENT_TEXT',
        'boycott_matches',
        'labor_matches',
        'ENTITY_RELEVANCE',
    ]
    
    # Add any missing columns
    for col in output_cols:
        if col not in samples.columns:
            samples[col] = None
    
    output = samples[output_cols].copy()
    
    # Convert lists to strings for CSV
    output['boycott_matches'] = output['boycott_matches'].apply(
        lambda x: ', '.join(x) if isinstance(x, list) and len(x) > 0 else ''
    )
    output['labor_matches'] = output['labor_matches'].apply(
        lambda x: ', '.join(x) if isinstance(x, list) and len(x) > 0 else ''
    )
    
    # Sort by sample type, then date
    output = output.sort_values(['sample_type', 'TIMESTAMP_UTC'], ascending=[True, False])
    
    # Save to CSV
    print("Saving sample to CSV...", end=" ", flush=True)
    output.to_csv(OUTPUT_FILE, index=False)
    print(f"✓")
    print()
    
    # Print summary
    print("=" * 80)
    print("SAMPLE SUMMARY")
    print("=" * 80)
    print()
    print(f"Output file: {OUTPUT_FILE}")
    print()
    print("Breakdown by sample type:")
    type_counts = output['sample_type'].value_counts()
    for sample_type, count in type_counts.items():
        print(f"  {sample_type:20s}: {count:>3} events")
    print()
    print("Breakdown by brand:")
    brand_counts = output['brand'].value_counts()
    for brand, count in brand_counts.items():
        print(f"  {brand:20s}: {count:>3} events")
    print()
    print("Breakdown by year:")
    year_counts = output['year'].value_counts().sort_index()
    for year, count in year_counts.items():
        print(f"  {str(year):20s}: {count:>3} events")
    print()
    print("Event type distribution:")
    type_dist = output['TYPE'].value_counts().head(10)
    for event_type, count in type_dist.items():
        print(f"  {str(event_type):40s}: {count:>3} events")
    print()
    print("=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print()
    print("1. Review the CSV file:")
    print(f"   {OUTPUT_FILE}")
    print()
    print("2. Check:")
    print("   - Entity matching quality (are we getting the right companies?)")
    print("   - Event type distribution (earnings? stock price? analyst ratings?)")
    print("   - Date coverage (gaps or clusters?)")
    print("   - Boycott matches (real coverage or incidental mentions?)")
    print("   - Labor matches (union strikes vs boycott coverage?)")
    print()
    print("3. Use findings to:")
    print("   - Validate entity matching")
    print("   - Understand typical coverage patterns")
    print("   - Refine boycott filter")
    print()


if __name__ == '__main__':
    main()

