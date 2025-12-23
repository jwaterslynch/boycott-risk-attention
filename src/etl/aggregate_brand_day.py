#!/usr/bin/env python3
"""Step 3.1: Aggregate clean posts to brand-day panel (Layer 2)."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER1_FILE = OUTPUT_DIR / "layer1_clean_posts.parquet"


def compute_herfindahl(series):
    """Compute Herfindahl index of concentration."""
    if series.sum() == 0:
        return None
    shares = series / series.sum()
    return (shares ** 2).sum()


def aggregate_brand_day(df):
    """
    Aggregate clean posts to brand-day level.
    """
    print("Aggregating to brand-day level...")
    
    # Group by brand and date
    grouped = df.groupby(['brand', 'date_only'])
    
    # Basic counts
    print("  Computing basic counts...", end=" ", flush=True)
    panel = grouped.agg(
        total_mentions=('full_text', 'count'),
        unique_posts=('text_fingerprint', 'nunique'),
        total_echo=('echo_count', 'sum'),
    ).reset_index()
    print("✓")
    
    # Echo ratio (virality measure)
    panel['echo_ratio'] = panel['total_echo'] / panel['unique_posts']
    
    # Platform breakdown
    print("  Computing platform breakdown...", end=" ", flush=True)
    platform_counts = df.groupby(['brand', 'date_only', 'platform']).size().unstack(fill_value=0)
    platform_counts.columns = [f'n_{c.lower().replace(" ", "_")}' for c in platform_counts.columns]
    panel = panel.merge(platform_counts.reset_index(), on=['brand', 'date_only'], how='left')
    print("✓")
    
    # Sentiment breakdown
    print("  Computing sentiment breakdown...", end=" ", flush=True)
    sentiment_counts = df.groupby(['brand', 'date_only', 'sentiment']).size().unstack(fill_value=0)
    
    # Ensure we have all sentiment columns
    for col in ['positive', 'negative', 'neutral']:
        if col not in sentiment_counts.columns:
            sentiment_counts[col] = 0
    
    # Only keep the three main sentiment columns
    sentiment_cols = ['positive', 'negative', 'neutral']
    sentiment_counts = sentiment_counts[[c for c in sentiment_cols if c in sentiment_counts.columns]]
    sentiment_counts.columns = ['n_positive', 'n_negative', 'n_neutral']
    panel = panel.merge(sentiment_counts.reset_index(), on=['brand', 'date_only'], how='left')
    print("✓")
    
    # Fill missing sentiment columns with 0
    for col in ['n_positive', 'n_negative', 'n_neutral']:
        if col not in panel.columns:
            panel[col] = 0
        panel[col] = panel[col].fillna(0).astype(int)
    
    # Sentiment shares
    panel['total_sentiment'] = panel['n_positive'] + panel['n_negative'] + panel['n_neutral']
    
    # Avoid division by zero
    panel['pos_share'] = np.where(
        panel['total_sentiment'] > 0,
        panel['n_positive'] / panel['total_sentiment'],
        0.0
    )
    panel['neg_share'] = np.where(
        panel['total_sentiment'] > 0,
        panel['n_negative'] / panel['total_sentiment'],
        0.0
    )
    panel['neutral_share'] = np.where(
        panel['total_sentiment'] > 0,
        panel['n_neutral'] / panel['total_sentiment'],
        0.0
    )
    
    # Geographic concentration (Herfindahl by country)
    print("  Computing geographic concentration...", end=" ", flush=True)
    # Filter out null country codes for HHI calculation
    df_with_country = df[df['country_code'].notna()].copy()
    
    if len(df_with_country) > 0:
        geo_counts = df_with_country.groupby(['brand', 'date_only', 'country_code']).size().unstack(fill_value=0)
        geo_hhi = geo_counts.apply(compute_herfindahl, axis=1)
        geo_hhi = geo_hhi.reset_index()
        geo_hhi.columns = ['brand', 'date_only', 'geo_hhi']
        panel = panel.merge(geo_hhi, on=['brand', 'date_only'], how='left')
    else:
        panel['geo_hhi'] = None
    
    # Top country
    if len(df_with_country) > 0:
        top_country = df_with_country.groupby(['brand', 'date_only', 'country_code']).size().reset_index(name='count')
        top_country = top_country.sort_values('count', ascending=False).drop_duplicates(['brand', 'date_only'])
        top_country = top_country[['brand', 'date_only', 'country_code']].rename(columns={'country_code': 'top_country'})
        panel = panel.merge(top_country, on=['brand', 'date_only'], how='left')
    else:
        panel['top_country'] = None
    
    print("✓")
    
    # Sort
    panel = panel.sort_values(['brand', 'date_only']).reset_index(drop=True)
    
    return panel


def main():
    """Create Layer 2 brand-day panel."""
    print("=" * 70)
    print("PHASE 3.1: BUILD LAYER 2 (BRAND-DAY PANEL)")
    print("=" * 70)
    print()
    
    # Load Layer 1
    print("Loading Layer 1 data...", end=" ", flush=True)
    df = pd.read_parquet(LAYER1_FILE)
    print(f"✓ {len(df):,} posts")
    print()
    
    # Aggregate
    panel = aggregate_brand_day(df)
    print()
    
    # Save
    parquet_path = OUTPUT_DIR / 'layer2_brand_day_panel.parquet'
    csv_path = OUTPUT_DIR / 'layer2_brand_day_panel.csv'
    
    print("Saving Layer 2...", end=" ", flush=True)
    panel.to_parquet(parquet_path, index=False)
    print("✓ Parquet", end=" ", flush=True)
    
    panel.to_csv(csv_path, index=False)
    print("✓ CSV")
    print()
    
    print(f"✓ Saved Layer 2: {len(panel):,} brand-days")
    print(f"  - Parquet: {parquet_path}")
    print(f"  - CSV: {csv_path}")
    print()
    
    # Print summary
    print("=" * 70)
    print("LAYER 2 SUMMARY")
    print("=" * 70)
    print()
    print(f"Total brand-days: {len(panel):,}")
    print(f"Date range: {panel['date_only'].min()} to {panel['date_only'].max()}")
    print(f"Brands: {panel['brand'].nunique()} ({', '.join(sorted(panel['brand'].unique()))})")
    print()
    
    print("Brand-day counts by brand:")
    brand_counts = panel.groupby('brand').size().sort_values(ascending=False)
    for brand, count in brand_counts.items():
        print(f"  {brand:15s}: {count:>6,} days")
    print()
    
    print("Total mentions by brand:")
    mention_counts = panel.groupby('brand')['total_mentions'].sum().sort_values(ascending=False)
    for brand, count in mention_counts.items():
        print(f"  {brand:15s}: {count:>10,} mentions")
    print()
    
    print("=" * 70)
    
    return panel


if __name__ == '__main__':
    main()

