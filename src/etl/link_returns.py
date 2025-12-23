#!/usr/bin/env python3
"""Step 5.1: Link stock returns to brand-day panel."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from datetime import datetime

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"
RETURNS_FILE = OUTPUT_DIR / "returns_brand_day.parquet"

# Brand to RIC mapping (for reference)
BRAND_TO_RIC = {
    'starbucks': 'SBUX.OQ',
    'chipotle': 'CMG.N',
    'wendy': 'WEN.OQ',
    'krispykreme': 'DNUT.OQ',
    'krispy kreme': 'DNUT.OQ',  # Handle space variant
}


def load_returns():
    """Load returns data."""
    print("Loading returns data...", end=" ", flush=True)
    returns = pd.read_parquet(RETURNS_FILE)
    print(f"✓ {len(returns):,} rows")
    print()
    
    # Standardize brand names (handle "krispy kreme" vs "krispykreme")
    returns['brand'] = returns['brand'].str.lower().str.replace(' ', '')
    
    # Parse date
    returns['date'] = pd.to_datetime(returns['date']).dt.date
    
    # Rename columns for clarity
    returns = returns.rename(columns={
        'ret': 'stock_return',
        'ret_simple': 'stock_return_simple',
    })
    
    print(f"  Brands: {sorted(returns['brand'].unique())}")
    print(f"  Date range: {returns['date'].min()} to {returns['date'].max()}")
    print(f"  Missing returns: {returns['stock_return'].isna().sum():,} ({100*returns['stock_return'].isna().sum()/len(returns):.1f}%)")
    print()
    
    return returns


def link_to_layer2(returns, layer2):
    """Link returns to Layer 2 brand-day panel."""
    print("Linking returns to Layer 2...")
    
    # Merge returns on brand and date
    layer2 = layer2.merge(
        returns[['brand', 'date', 'ric', 'close', 'stock_return', 'stock_return_simple']],
        left_on=['brand', 'date_only'],
        right_on=['brand', 'date'],
        how='left'
    )
    
    # Drop the duplicate date column
    if 'date' in layer2.columns:
        layer2 = layer2.drop(columns=['date'])
    
    # Count matches
    matched = layer2['stock_return'].notna().sum()
    total = len(layer2)
    match_pct = 100 * matched / total
    
    print(f"  Brand-days with returns: {matched:,} / {total:,} ({match_pct:.1f}%)")
    print()
    
    # Show missing by brand
    missing_by_brand = layer2[layer2['stock_return'].isna()]['brand'].value_counts()
    if len(missing_by_brand) > 0:
        print("  Missing returns by brand:")
        for brand, count in missing_by_brand.items():
            print(f"    {brand:15s}: {count:>4,} days")
        print()
    
    return layer2


def main():
    """Link returns to Layer 2."""
    print("=" * 70)
    print("PHASE 5.1: LINK RETURNS TO BRAND-DAY PANEL")
    print("=" * 70)
    print()
    
    # Load returns
    returns = load_returns()
    
    # Load Layer 2
    print("Loading Layer 2...", end=" ", flush=True)
    layer2 = pd.read_parquet(LAYER2_FILE)
    print(f"✓ {len(layer2):,} brand-days")
    print()
    
    # Link returns
    layer2 = link_to_layer2(returns, layer2)
    
    # Save Layer 2 with returns
    print("Saving Layer 2 with returns...", end=" ", flush=True)
    layer2.to_parquet(LAYER2_FILE, index=False)
    layer2.to_csv(OUTPUT_DIR / 'layer2_brand_day_panel.csv', index=False)
    print("✓")
    print()
    
    # Print summary
    print("=" * 70)
    print("RETURNS LINKAGE SUMMARY")
    print("=" * 70)
    print()
    
    total_days = len(layer2)
    days_with_returns = layer2['stock_return'].notna().sum()
    boycott_days_with_returns = layer2[
        (layer2['boycott_mentions'] > 0) & 
        (layer2['stock_return'].notna())
    ].shape[0]
    total_boycott_days = (layer2['boycott_mentions'] > 0).sum()
    
    print(f"Total brand-days: {total_days:,}")
    print(f"Days with returns: {days_with_returns:,} ({100*days_with_returns/total_days:.1f}%)")
    print()
    print(f"Boycott days: {total_boycott_days:,}")
    print(f"Boycott days with returns: {boycott_days_with_returns:,} ({100*boycott_days_with_returns/total_boycott_days:.1f}% of boycott days)")
    print()
    
    # Show sample boycott days with returns
    print("Sample boycott days with returns:")
    sample = layer2[
        (layer2['boycott_mentions'] > 0) & 
        (layer2['stock_return'].notna())
    ].nlargest(10, 'boycott_mentions')[
        ['brand', 'date_only', 'boycott_mentions', 'stock_return', 'news_backed']
    ]
    for _, row in sample.iterrows():
        news_flag = "✓" if row['news_backed'] else " "
        print(f"  {news_flag} {row['brand']:12s} {row['date_only']}: {row['boycott_mentions']:>3} mentions, "
              f"return={row['stock_return']:>7.4f}")
    print()
    
    print("=" * 70)
    print("NEXT STEP: Calculate market-adjusted returns and CARs")
    print("=" * 70)
    print()
    print("Note: Market-adjusted returns require S&P 500 index data.")
    print("Current returns are raw stock returns (not market-adjusted).")
    print()
    
    return layer2


if __name__ == '__main__':
    main()

