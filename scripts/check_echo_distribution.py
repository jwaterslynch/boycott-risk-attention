#!/usr/bin/env python3
"""Sanity check: echo_count distribution in Layer 1."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

LAYER1_FILE = PROJECT_ROOT / "data" / "processed" / "layer1_clean_posts.parquet"


def main():
    """Check echo_count distribution."""
    print("=" * 70)
    print("ECHO_COUNT DISTRIBUTION SANITY CHECK")
    print("=" * 70)
    print()
    
    # Load Layer 1
    print("Loading Layer 1 data...", end=" ", flush=True)
    df = pd.read_parquet(LAYER1_FILE)
    print(f"✓ {len(df):,} rows")
    print()
    
    # 1. Distribution statistics
    print("=" * 70)
    print("1. ECHO_COUNT DISTRIBUTION")
    print("=" * 70)
    print()
    
    echo_counts = df['echo_count']
    
    stats = {
        'min': echo_counts.min(),
        '25%': echo_counts.quantile(0.25),
        '50% (median)': echo_counts.quantile(0.50),
        '75%': echo_counts.quantile(0.75),
        '95%': echo_counts.quantile(0.95),
        '99%': echo_counts.quantile(0.99),
        'max': echo_counts.max(),
        'mean': echo_counts.mean(),
        'std': echo_counts.std(),
    }
    
    for stat_name, value in stats.items():
        if 'mean' in stat_name or 'std' in stat_name:
            print(f"{stat_name:20s}: {value:>10.2f}")
        else:
            print(f"{stat_name:20s}: {value:>10.0f}")
    
    print()
    
    # 2. Top 10 posts by echo_count
    print("=" * 70)
    print("2. TOP 10 POSTS BY ECHO_COUNT")
    print("=" * 70)
    print()
    
    top_10 = df.nlargest(10, 'echo_count')[
        ['brand', 'date_only', 'platform', 'echo_count', 'full_text']
    ].copy()
    
    for idx, (_, row) in enumerate(top_10.iterrows(), 1):
        print(f"{idx}. {row['brand'].upper()} - {row['date_only']}")
        print(f"   Echo count: {row['echo_count']:,}")
        print(f"   Platform: {row['platform']}")
        text_preview = str(row['full_text'])[:100].replace('\n', ' ')
        if len(str(row['full_text'])) > 100:
            text_preview += "..."
        print(f"   Text: {text_preview}")
        print()
    
    # 3. Percentage with echo_count > 1
    print("=" * 70)
    print("3. POSTS WITH ECHO_COUNT > 1")
    print("=" * 70)
    print()
    
    total_posts = len(df)
    echoed_posts = len(df[df['echo_count'] > 1])
    pct_echoed = 100 * echoed_posts / total_posts
    
    print(f"Total posts: {total_posts:,}")
    print(f"Posts with echo_count > 1: {echoed_posts:,}")
    print(f"Percentage: {pct_echoed:.2f}%")
    print()
    
    # Additional breakdown
    print("Breakdown by echo_count ranges:")
    ranges = [
        (1, 1, "Unique (no echoes)"),
        (2, 2, "2 echoes"),
        (3, 5, "3-5 echoes"),
        (6, 10, "6-10 echoes"),
        (11, 50, "11-50 echoes"),
        (51, 100, "51-100 echoes"),
        (101, 1000, "101-1000 echoes"),
        (1001, None, "1000+ echoes (viral)"),
    ]
    
    for min_echo, max_echo, label in ranges:
        if max_echo is None:
            count = len(df[df['echo_count'] >= min_echo])
        else:
            count = len(df[(df['echo_count'] >= min_echo) & (df['echo_count'] <= max_echo)])
        pct = 100 * count / total_posts
        print(f"  {label:30s}: {count:>8,} ({pct:>5.2f}%)")
    
    print()
    
    # Brand breakdown
    print("=" * 70)
    print("4. ECHO_COUNT BY BRAND")
    print("=" * 70)
    print()
    
    brand_stats = df.groupby('brand')['echo_count'].agg([
        ('mean', 'mean'),
        ('median', 'median'),
        ('max', 'max'),
        ('pct_echoed', lambda x: 100 * (x > 1).sum() / len(x))
    ]).round(2)
    
    brand_stats.columns = ['Mean', 'Median', 'Max', '% Echoed']
    print(brand_stats.to_string())
    print()
    
    # High-echo content check
    print("=" * 70)
    print("5. HIGH-ECHO CONTENT CHECK")
    print("=" * 70)
    print()
    
    high_echo = df[df['echo_count'] >= 100]
    print(f"Posts with echo_count >= 100: {len(high_echo):,}")
    
    if len(high_echo) > 0:
        print("\nTop 5 high-echo posts by brand:")
        for brand in df['brand'].unique():
            brand_high = high_echo[high_echo['brand'] == brand].nlargest(1, 'echo_count')
            if len(brand_high) > 0:
                row = brand_high.iloc[0]
                print(f"\n  {brand.upper()}:")
                print(f"    Date: {row['date_only']}")
                print(f"    Echo count: {row['echo_count']:,}")
                text_preview = str(row['full_text'])[:150].replace('\n', ' ')
                if len(str(row['full_text'])) > 150:
                    text_preview += "..."
                print(f"    Text: {text_preview}")
    
    print()
    print("=" * 70)
    print("SANITY CHECK COMPLETE")
    print("=" * 70)
    print()
    print("✓ Review the top posts above - they should be recognizable viral content")
    print("✓ High echo_count posts should align with known boycott campaigns")
    print()


if __name__ == "__main__":
    main()

