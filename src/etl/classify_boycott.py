#!/usr/bin/env python3
"""Step 4.1: Build high-precision boycott classifier."""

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
LAYER1_FILE = OUTPUT_DIR / "layer1_clean_posts.parquet"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"

# HIGH-PRECISION PATTERNS (conservative, restrictive)
# Goal: High precision (>85%), accept lower recall
# Strategy: Require brand proximity for direct boycott terms (Option A)

BOYCOTT_PATTERNS = {
    # Direct boycott language (word boundaries required)
    # NOTE: These require brand proximity (see classify_post)
    'direct': [
        r'\bboycott\b',
        r'\bboycotting\b',
        r'\bboycotts\b',
        r'\bboycotted\b',
    ],
    
    # Call to action (explicit "don't buy" language)
    # These are already brand-specific by construction
    'call_to_action': [
        r"don'?t\s+buy\s+from",
        r"stop\s+buying\s+from",
        r"refuse\s+to\s+buy",
        r"never\s+buying\s+from\s+.*\s+again",
        r"never\s+purchase\s+.*\s+from",  # "never purchase another thing from y'all"
        r"will\s+never\s+purchase\s+.*\s+from",  # "I will never purchase another thing from y'all"
        r"won'?t\s+buy\s+from",
        r"avoid\s+buying\s+from",
    ],
    
    # Brand-specific hashtags (exact matches)
    'hashtags': [
        r'#boycottstarbucks',
        r'#boycottwendys',
        r'#boycottwendy',
        r'#boycottchipotle',
        r'#boycottkrispykreme',
        r'#boycottdeliveroo',
        r'#boycottwendys',
    ],
    
    # Context terms (require brand co-occurrence - already filtered by brand query)
    'context': [
        r'\bfree\s+palestine\b',  # 2023 Gaza context
        r'\bfair\s+food\b',       # Wendy's campaign
        r'\bciw\b',               # Coalition of Immokalee Workers
        r'\bfair\s+food\s+program\b',
    ]
}

# EXCLUSION PATTERNS (high-precision exclusions)
EXCLUDE_PATTERNS = [
    r'\bban\s+evasion\b',           # Reddit automod
    r'\bbanned\s+from\b',           # Account bans
    r'\bwendy\s+(williams|briones|[A-Z][a-z]+\s+[A-Z])',  # Person named Wendy
    r'\$\d+',                       # Price lists (spam)
    r'selling.*accounts?',          # Account selling spam
    r'i\s+am\s+a\s+bot',            # Bot messages
    r'\bautomod\b',                 # Reddit automod
    r'credit\s+report\s+repair',    # Spam
]

# Brand name variations for proximity checking
BRAND_NAMES = {
    'starbucks': ['starbucks', '@starbucks'],
    'wendy': ['wendys', 'wendy\'s', '@wendys', '@wendy'],
    'chipotle': ['chipotle', '@chipotle'],
    'krispykreme': ['krispy kreme', 'krispykreme', '@krispykreme'],
    'deliveroo': ['deliveroo', '@deliveroo'],
}


def normalize_text(text):
    """Normalize text for pattern matching."""
    if pd.isna(text) or text == '':
        return ''
    return str(text).lower()


def check_brand_proximity(text_lower, brand, boycott_positions, max_distance=50):
    """
    Check if boycott terms appear within max_distance characters of brand name.
    
    Args:
        text_lower: Lowercase text
        brand: Brand name (e.g., 'starbucks', 'wendy')
        boycott_positions: List of (start, end) positions of boycott matches
        max_distance: Maximum character distance (default 50)
    
    Returns:
        bool: True if any boycott term is within max_distance of brand name
    """
    if brand not in BRAND_NAMES:
        # If brand not in mapping, skip proximity check (fallback)
        return True
    
    brand_variants = BRAND_NAMES[brand]
    
    # Find all brand name positions
    brand_positions = []
    for variant in brand_variants:
        for match in re.finditer(re.escape(variant), text_lower):
            brand_positions.append((match.start(), match.end()))
    
    if not brand_positions:
        # Brand name not found - can't check proximity
        return False
    
    # Check if any boycott term is within max_distance of any brand mention
    for boycott_start, boycott_end in boycott_positions:
        boycott_center = (boycott_start + boycott_end) // 2
        for brand_start, brand_end in brand_positions:
            brand_center = (brand_start + brand_end) // 2
            distance = abs(boycott_center - brand_center)
            if distance <= max_distance:
                return True
    
    return False


def classify_post(text, brand):
    """
    Classify a single post as boycott-related or not.
    
    Returns: (is_boycott: bool, match_type: str or None)
    
    Strategy: High precision, lower recall (Option A: Brand proximity)
    - Direct boycott language requires brand proximity (~50 chars)
    - Match explicit call-to-action (already brand-specific)
    - Match brand-specific hashtags
    - Match context terms (already filtered by brand)
    - Exclude spam/bot/incidental mentions
    """
    if pd.isna(text) or text == '':
        return False, None
    
    text_lower = normalize_text(text)
    
    # Check exclusions first (high priority)
    for pattern in EXCLUDE_PATTERNS:
        if re.search(pattern, text_lower):
            return False, 'excluded'
    
    # Check direct boycott patterns WITH brand proximity requirement
    boycott_positions = []
    for pattern in BOYCOTT_PATTERNS['direct']:
        for match in re.finditer(pattern, text_lower):
            boycott_positions.append((match.start(), match.end()))
    
    if boycott_positions:
        # Require brand proximity for direct boycott terms
        if check_brand_proximity(text_lower, brand, boycott_positions, max_distance=50):
            return True, 'direct'
        # If no proximity, don't flag (reduces false positives from meta-discussion)
    
    # Check call-to-action patterns (already brand-specific by construction)
    for pattern in BOYCOTT_PATTERNS['call_to_action']:
        if re.search(pattern, text_lower):
            return True, 'call_to_action'
    
    # Check brand-specific hashtags
    for pattern in BOYCOTT_PATTERNS['hashtags']:
        if re.search(pattern, text_lower):
            return True, 'hashtag'
    
    # Check context terms (brand already filtered by query)
    for pattern in BOYCOTT_PATTERNS['context']:
        if re.search(pattern, text_lower):
            return True, 'context'
    
    return False, None


def classify_layer1(df):
    """
    Apply classifier to Layer 1 posts.
    Returns DataFrame with is_boycott and boycott_match_type columns.
    """
    print("Applying boycott classifier to Layer 1 posts...")
    print(f"  Total posts: {len(df):,}")
    
    # Apply classifier (pass brand for proximity checking)
    results = df.apply(
        lambda row: classify_post(row['full_text'], row['brand']),
        axis=1
    )
    
    df['is_boycott'] = [r[0] for r in results]
    df['boycott_match_type'] = [r[1] for r in results]
    
    # Count matches
    boycott_count = df['is_boycott'].sum()
    boycott_pct = 100 * boycott_count / len(df)
    
    print(f"  Posts flagged as boycott: {boycott_count:,} ({boycott_pct:.2f}%)")
    print()
    
    # Breakdown by match type
    print("  Breakdown by match type:")
    match_types = df[df['is_boycott']]['boycott_match_type'].value_counts()
    for match_type, count in match_types.items():
        print(f"    {match_type:20s}: {count:>8,}")
    print()
    
    return df


def aggregate_boycott_to_layer2(layer1, layer2):
    """
    Aggregate boycott flags to Layer 2 brand-day panel.
    """
    print("Aggregating boycott flags to Layer 2...")
    
    # Drop existing boycott columns if they exist (from previous runs)
    boycott_cols = ['boycott_mentions', 'boycott_unique_posts', 'boycott_echo', 'boycott_share']
    layer2 = layer2.drop(columns=[c for c in boycott_cols if c in layer2.columns])
    
    # Filter to boycott posts only
    boycott_posts = layer1[layer1['is_boycott'] == True].copy()
    
    if len(boycott_posts) == 0:
        # No boycott posts - set all to zero
        layer2['boycott_mentions'] = 0
        layer2['boycott_unique_posts'] = 0
        layer2['boycott_echo'] = 0
        layer2['boycott_share'] = 0.0
        return layer2
    
    # Group by brand and date
    boycott_agg = boycott_posts.groupby(['brand', 'date_only']).agg(
        boycott_mentions=('is_boycott', 'sum'),  # Total mentions (with echo)
        boycott_unique_posts=('is_boycott', 'count'),  # Count of unique flagged posts
        boycott_echo=('echo_count', 'sum'),  # Total echo count for boycott posts
    ).reset_index()
    
    # Merge directly into Layer 2 (left merge to keep all brand-days)
    layer2 = layer2.merge(
        boycott_agg,
        on=['brand', 'date_only'],
        how='left'
    )
    
    # Fill missing values (days with no boycott posts)
    layer2['boycott_mentions'] = layer2['boycott_mentions'].fillna(0).astype(int)
    layer2['boycott_unique_posts'] = layer2['boycott_unique_posts'].fillna(0).astype(int)
    layer2['boycott_echo'] = layer2['boycott_echo'].fillna(0).astype(int)
    
    # Calculate boycott share
    layer2['boycott_share'] = np.where(
        layer2['unique_posts'] > 0,
        layer2['boycott_unique_posts'] / layer2['unique_posts'],
        0.0
    )
    
    print(f"  Brand-days with boycott activity: {(layer2['boycott_mentions'] > 0).sum():,}")
    print(f"  Total boycott mentions: {layer2['boycott_mentions'].sum():,}")
    print()
    
    return layer2


def main():
    """Build boycott classifier and apply to Layers 1 and 2."""
    print("=" * 70)
    print("PHASE 4.1: BUILD BOYCOTT CLASSIFIER")
    print("=" * 70)
    print()
    print("Strategy: HIGH PRECISION, lower recall (Option A: Brand Proximity)")
    print("  - Direct boycott language requires brand proximity (~50 chars)")
    print("  - Explicit call-to-action (already brand-specific)")
    print("  - Brand-specific hashtags")
    print("  - Context terms (already brand-filtered)")
    print("  - Exclude spam/bot/incidental mentions")
    print()
    
    # Load Layer 1
    print("Loading Layer 1...", end=" ", flush=True)
    layer1 = pd.read_parquet(LAYER1_FILE)
    print(f"✓ {len(layer1):,} posts")
    print()
    
    # Classify Layer 1
    layer1 = classify_layer1(layer1)
    
    # Save Layer 1 with classifications
    print("Saving Layer 1 with classifications...", end=" ", flush=True)
    layer1.to_parquet(LAYER1_FILE, index=False)
    print("✓")
    print()
    
    # Load Layer 2
    print("Loading Layer 2...", end=" ", flush=True)
    layer2 = pd.read_parquet(LAYER2_FILE)
    print(f"✓ {len(layer2):,} brand-days")
    print()
    
    # Aggregate to Layer 2
    layer2 = aggregate_boycott_to_layer2(layer1, layer2)
    
    # Save Layer 2 with boycott flags
    print("Saving Layer 2 with boycott flags...", end=" ", flush=True)
    layer2.to_parquet(LAYER2_FILE, index=False)
    layer2.to_csv(OUTPUT_DIR / 'layer2_brand_day_panel.csv', index=False)
    print("✓")
    print()
    
    # Print summary
    print("=" * 70)
    print("CLASSIFIER SUMMARY")
    print("=" * 70)
    print()
    
    total_boycott_posts = layer1['is_boycott'].sum()
    total_posts = len(layer1)
    boycott_pct = 100 * total_boycott_posts / total_posts
    
    print(f"Layer 1 (Posts):")
    print(f"  Total posts: {total_posts:,}")
    print(f"  Boycott-flagged: {total_boycott_posts:,} ({boycott_pct:.2f}%)")
    print()
    
    brand_days_with_boycott = (layer2['boycott_mentions'] > 0).sum()
    total_brand_days = len(layer2)
    
    print(f"Layer 2 (Brand-Days):")
    print(f"  Total brand-days: {total_brand_days:,}")
    print(f"  Brand-days with boycott activity: {brand_days_with_boycott:,}")
    print()
    
    print("Top 10 brand-days by boycott mentions:")
    top_boycott = layer2.nlargest(10, 'boycott_mentions')[
        ['brand', 'date_only', 'boycott_mentions', 'boycott_share', 'total_mentions']
    ]
    for _, row in top_boycott.iterrows():
        print(f"  {row['brand']:15s} {row['date_only']}: {row['boycott_mentions']:>6,} mentions "
              f"({row['boycott_share']*100:>5.1f}% share, {row['total_mentions']:>6,} total)")
    print()
    
    print("=" * 70)
    print("NEXT STEP: Manual validation (Step 4.2)")
    print("=" * 70)
    print()
    print("Sample posts for manual review will be created.")
    print("Review the classifier output before trusting results.")
    print()
    
    return layer1, layer2


if __name__ == '__main__':
    main()

