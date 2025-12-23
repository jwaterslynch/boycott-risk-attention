#!/usr/bin/env python3
"""
Phase 5: Complete Event Study Pipeline

This script:
1. Fetches S&P 500 returns (market benchmark)
2. Calculates abnormal returns (stock - market)
3. Defines boycott events (threshold-based)
4. Calculates CARs for multiple event windows
5. Handles confounds (earnings, event clustering)
6. Produces event study output files

Author: Claude Code
Date: 2024-12-22
"""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime, timedelta
import warnings

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
import yfinance as yf

# Suppress yfinance warnings
warnings.filterwarnings('ignore', category=FutureWarning)

# Configuration
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"
MARKET_FILE = OUTPUT_DIR / "sp500_daily_returns.csv"
EVENT_STUDY_FILE = OUTPUT_DIR / "event_study_cars.csv"
EVENT_STUDY_PARQUET = OUTPUT_DIR / "event_study_cars.parquet"

# US brands only (exclude Deliveroo - UK listed)
US_BRANDS = ['starbucks', 'chipotle', 'wendy', 'krispy kreme']

# Event windows to calculate
EVENT_WINDOWS = [
    (0, 0),      # Same-day
    (-1, 1),     # 3-day
    (-1, 5),     # 7-day
    (-5, 5),     # 11-day
    (-2, 2),     # 5-day
]

# Boycott event threshold options
THRESHOLD_PERCENTILE = 90  # Top 10% of boycott days per brand


def fetch_sp500_returns(start_date: str, end_date: str) -> pd.DataFrame:
    """Fetch S&P 500 daily returns from Yahoo Finance."""
    print("=" * 70)
    print("STEP 1: FETCH S&P 500 RETURNS")
    print("=" * 70)
    print()

    print(f"Fetching S&P 500 (^GSPC) from {start_date} to {end_date}...")

    # Download S&P 500 data
    sp500 = yf.download('^GSPC', start=start_date, end=end_date, progress=False)

    if sp500.empty:
        raise ValueError("Failed to fetch S&P 500 data from Yahoo Finance")

    # Handle multi-level columns (yfinance returns MultiIndex columns)
    if isinstance(sp500.columns, pd.MultiIndex):
        sp500.columns = sp500.columns.get_level_values(0)

    # Reset index to get Date as column
    sp500 = sp500.reset_index()

    # Use Close price (Adj Close may not exist in newer yfinance)
    close_col = 'Adj Close' if 'Adj Close' in sp500.columns else 'Close'
    sp500['market_return'] = sp500[close_col].pct_change()

    # Keep only date and return
    sp500 = sp500[['Date', close_col, 'market_return']].copy()
    sp500.columns = ['date', 'sp500_close', 'market_return']
    sp500['date'] = pd.to_datetime(sp500['date']).dt.date

    # Save for reference
    sp500.to_csv(MARKET_FILE, index=False)

    print(f"  Downloaded {len(sp500):,} trading days")
    print(f"  Date range: {sp500['date'].min()} to {sp500['date'].max()}")
    print(f"  Missing returns: {sp500['market_return'].isna().sum()}")
    print(f"  Saved to: {MARKET_FILE}")
    print()

    return sp500


def merge_market_returns(panel: pd.DataFrame, market: pd.DataFrame) -> pd.DataFrame:
    """Merge market returns into panel and calculate abnormal returns."""
    print("=" * 70)
    print("STEP 2: CALCULATE ABNORMAL RETURNS")
    print("=" * 70)
    print()

    # Ensure date types match
    panel['date_only'] = pd.to_datetime(panel['date_only']).dt.date
    market['date'] = pd.to_datetime(market['date']).dt.date

    # Merge market returns
    panel = panel.merge(
        market[['date', 'market_return']],
        left_on='date_only',
        right_on='date',
        how='left'
    )

    # Drop duplicate date column
    if 'date' in panel.columns:
        panel = panel.drop(columns=['date'])

    # Calculate abnormal return: stock return - market return
    panel['abnormal_return'] = panel['stock_return'] - panel['market_return']

    # Stats
    has_stock = panel['stock_return'].notna().sum()
    has_market = panel['market_return'].notna().sum()
    has_ar = panel['abnormal_return'].notna().sum()

    print(f"  Brand-days with stock returns: {has_stock:,}")
    print(f"  Brand-days with market returns: {has_market:,}")
    print(f"  Brand-days with abnormal returns: {has_ar:,}")
    print()

    # Sample
    sample = panel[panel['abnormal_return'].notna()].head(5)[
        ['brand', 'date_only', 'stock_return', 'market_return', 'abnormal_return']
    ]
    print("Sample abnormal returns:")
    for _, row in sample.iterrows():
        print(f"  {row['brand']:12s} {row['date_only']}: "
              f"stock={row['stock_return']:+.4f}, market={row['market_return']:+.4f}, "
              f"AR={row['abnormal_return']:+.4f}")
    print()

    return panel


def define_boycott_events(panel: pd.DataFrame, percentile: int = 90) -> pd.DataFrame:
    """Define boycott events using percentile threshold per brand."""
    print("=" * 70)
    print("STEP 3: DEFINE BOYCOTT EVENTS")
    print("=" * 70)
    print()

    # Filter to US brands only
    panel_us = panel[panel['brand'].isin(US_BRANDS)].copy()
    print(f"Filtering to US brands: {US_BRANDS}")
    print(f"  US brand-days: {len(panel_us):,}")
    print()

    # Only consider days with boycott activity
    boycott_days = panel_us[panel_us['boycott_mentions'] > 0].copy()
    print(f"  Brand-days with any boycott activity: {len(boycott_days):,}")

    # Calculate threshold per brand
    thresholds = {}
    for brand in US_BRANDS:
        brand_data = boycott_days[boycott_days['brand'] == brand]['boycott_mentions']
        if len(brand_data) > 0:
            threshold = brand_data.quantile(percentile / 100)
            thresholds[brand] = threshold
            n_above = (brand_data >= threshold).sum()
            print(f"  {brand:15s}: threshold={threshold:>5.0f} mentions (p{percentile}), n_events={n_above}")
    print()

    # Define events: top percentile of boycott mentions per brand
    def is_boycott_event(row):
        if row['brand'] not in thresholds:
            return False
        if pd.isna(row['boycott_mentions']) or row['boycott_mentions'] == 0:
            return False
        return row['boycott_mentions'] >= thresholds[row['brand']]

    panel_us['is_boycott_event'] = panel_us.apply(is_boycott_event, axis=1)

    # Handle event clustering: mark first day of consecutive boycott events
    panel_us = panel_us.sort_values(['brand', 'date_only'])
    panel_us['prev_event'] = panel_us.groupby('brand')['is_boycott_event'].shift(1).fillna(False)
    panel_us['is_first_event'] = panel_us['is_boycott_event'] & ~panel_us['prev_event']

    n_events = panel_us['is_boycott_event'].sum()
    n_first_events = panel_us['is_first_event'].sum()

    print(f"Total boycott events (top {100-percentile}%): {n_events}")
    print(f"First events (cluster starts): {n_first_events}")
    print()

    # Show top events
    print("Top 10 boycott events by intensity:")
    top_events = panel_us[panel_us['is_boycott_event']].nlargest(10, 'boycott_mentions')[
        ['brand', 'date_only', 'boycott_mentions', 'boycott_share', 'is_first_event']
    ]
    for _, row in top_events.iterrows():
        first_flag = "*" if row['is_first_event'] else " "
        print(f"  {first_flag} {row['brand']:15s} {row['date_only']}: "
              f"{row['boycott_mentions']:>4.0f} mentions ({row['boycott_share']*100:>5.1f}% of daily)")
    print("  (* = first event in cluster)")
    print()

    return panel_us


def calculate_car(panel: pd.DataFrame, event_day: pd.Series, window: tuple) -> dict:
    """Calculate CAR for a single event."""
    brand = event_day['brand']
    event_date = event_day['date_only']
    window_start, window_end = window

    # Get brand's sorted data
    brand_data = panel[panel['brand'] == brand].sort_values('date_only').copy()
    brand_data = brand_data.reset_index(drop=True)

    # Find event index
    event_mask = brand_data['date_only'] == event_date
    if not event_mask.any():
        return None
    event_idx = brand_data[event_mask].index[0]

    # Get window indices
    start_idx = max(0, event_idx + window_start)
    end_idx = min(len(brand_data) - 1, event_idx + window_end)

    # Get abnormal returns in window
    window_data = brand_data.iloc[start_idx:end_idx + 1]
    ar_values = window_data['abnormal_return'].dropna()

    if len(ar_values) == 0:
        return None

    # Calculate CAR
    car = ar_values.sum()
    n_days = len(ar_values)
    expected_days = window_end - window_start + 1

    return {
        'brand': brand,
        'event_date': event_date,
        'window': f"[{window_start:+d},{window_end:+d}]",
        'window_start': window_start,
        'window_end': window_end,
        'car': car,
        'n_days': n_days,
        'expected_days': expected_days,
        'complete_window': n_days == expected_days,
        'boycott_mentions': event_day['boycott_mentions'],
        'boycott_share': event_day['boycott_share'],
        'is_first_event': event_day['is_first_event'],
    }


def calculate_all_cars(panel: pd.DataFrame, windows: list) -> pd.DataFrame:
    """Calculate CARs for all events and windows."""
    print("=" * 70)
    print("STEP 4: CALCULATE CUMULATIVE ABNORMAL RETURNS")
    print("=" * 70)
    print()

    # Get events (first events only to avoid clustering bias)
    events = panel[panel['is_first_event']].copy()
    print(f"Calculating CARs for {len(events)} first-in-cluster events")
    print(f"Event windows: {windows}")
    print()

    results = []
    for window in windows:
        window_name = f"[{window[0]:+d},{window[1]:+d}]"
        print(f"  Processing window {window_name}...", end=" ", flush=True)

        for _, event in events.iterrows():
            result = calculate_car(panel, event, window)
            if result:
                results.append(result)

        n_window = len([r for r in results if r['window'] == window_name])
        print(f"{n_window} events calculated")

    print()

    if not results:
        print("WARNING: No CARs calculated!")
        return pd.DataFrame()

    cars_df = pd.DataFrame(results)

    # Add summary stats per window
    print("CAR Summary by Window:")
    print("-" * 70)
    for window in windows:
        window_name = f"[{window[0]:+d},{window[1]:+d}]"
        window_cars = cars_df[cars_df['window'] == window_name]['car']

        if len(window_cars) == 0:
            continue

        mean_car = window_cars.mean()
        std_car = window_cars.std()
        t_stat = mean_car / (std_car / np.sqrt(len(window_cars))) if std_car > 0 else 0
        pct_negative = (window_cars < 0).mean() * 100

        sig_marker = "**" if abs(t_stat) > 2 else "*" if abs(t_stat) > 1.5 else ""

        print(f"  {window_name:>10s}: n={len(window_cars):>3}, "
              f"mean={mean_car*100:>+6.2f}%, std={std_car*100:>5.2f}%, "
              f"t={t_stat:>+5.2f}{sig_marker}, %neg={pct_negative:>5.1f}%")
    print()

    return cars_df


def flag_confounds(cars_df: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Flag potential confounds for each event."""
    print("=" * 70)
    print("STEP 5: FLAG CONFOUNDS")
    print("=" * 70)
    print()

    # For now, we'll flag:
    # 1. Events with abnormally high volatility (potential earnings/other news)
    # 2. Small sample warning (incomplete windows)

    # Flag incomplete windows
    cars_df['incomplete_window'] = ~cars_df['complete_window']
    n_incomplete = cars_df['incomplete_window'].sum()
    print(f"Incomplete windows (missing trading days): {n_incomplete}")

    # Flag high volatility events (|CAR| > 10%)
    cars_df['high_volatility'] = cars_df['car'].abs() > 0.10
    n_high_vol = cars_df['high_volatility'].sum()
    print(f"High volatility events (|CAR| > 10%): {n_high_vol}")

    # Flag cluster events (not first)
    cars_df['is_cluster_follow'] = ~cars_df['is_first_event']
    n_cluster = cars_df['is_cluster_follow'].sum()
    print(f"Cluster follow events: {n_cluster}")

    # Overall confound flag
    cars_df['has_confound'] = (
        cars_df['incomplete_window'] |
        cars_df['high_volatility'] |
        cars_df['is_cluster_follow']
    )
    n_confound = cars_df['has_confound'].sum()
    n_clean = (~cars_df['has_confound']).sum()
    print(f"\nTotal with any confound flag: {n_confound}")
    print(f"Clean events: {n_clean}")
    print()

    return cars_df


def save_results(cars_df: pd.DataFrame, panel: pd.DataFrame):
    """Save event study results and updated panel."""
    print("=" * 70)
    print("STEP 6: SAVE RESULTS")
    print("=" * 70)
    print()

    # Save CAR results
    cars_df.to_csv(EVENT_STUDY_FILE, index=False)
    cars_df.to_parquet(EVENT_STUDY_PARQUET, index=False)
    print(f"Saved CARs: {EVENT_STUDY_FILE}")
    print(f"Saved CARs: {EVENT_STUDY_PARQUET}")

    # Save updated panel with abnormal returns
    panel.to_parquet(LAYER2_FILE, index=False)
    panel.to_csv(OUTPUT_DIR / 'layer2_brand_day_panel.csv', index=False)
    print(f"Updated panel: {LAYER2_FILE}")
    print()


def print_final_summary(cars_df: pd.DataFrame, panel: pd.DataFrame):
    """Print final summary of event study results."""
    print("=" * 70)
    print("EVENT STUDY RESULTS SUMMARY")
    print("=" * 70)
    print()

    # Panel stats
    us_panel = panel[panel['brand'].isin(US_BRANDS)]
    print("Panel Statistics (US brands only):")
    print(f"  Total brand-days: {len(us_panel):,}")
    print(f"  Days with abnormal returns: {us_panel['abnormal_return'].notna().sum():,}")
    print(f"  Boycott days (any activity): {(us_panel['boycott_mentions'] > 0).sum():,}")
    print(f"  Boycott events (top 10%): {us_panel['is_boycott_event'].sum():,}")
    print(f"  First-in-cluster events: {us_panel['is_first_event'].sum():,}")
    print()

    if cars_df.empty:
        print("No CAR results to summarize.")
        return

    # CAR stats by window (clean events only)
    clean_cars = cars_df[~cars_df['has_confound']]
    print(f"CAR Statistics (n={len(clean_cars)} clean event-windows):")
    print("-" * 70)

    windows = cars_df['window'].unique()
    for window in sorted(windows):
        window_data = clean_cars[clean_cars['window'] == window]['car']
        if len(window_data) == 0:
            continue

        mean_car = window_data.mean()
        std_car = window_data.std()
        n = len(window_data)
        t_stat = mean_car / (std_car / np.sqrt(n)) if std_car > 0 and n > 0 else 0
        pct_neg = (window_data < 0).mean() * 100

        sig = ""
        if abs(t_stat) > 2.58: sig = "***"
        elif abs(t_stat) > 1.96: sig = "**"
        elif abs(t_stat) > 1.65: sig = "*"

        print(f"  {window:>12s}: mean CAR = {mean_car*100:>+6.2f}% {sig:3s} "
              f"(t={t_stat:>+5.2f}, n={n:>3}, {pct_neg:.0f}% negative)")

    print()
    print("Significance: * p<0.10, ** p<0.05, *** p<0.01 (two-tailed)")
    print()

    # Top negative CAR events
    print("Top 5 Most Negative CAR Events ([-1,+1] window):")
    window_11 = clean_cars[clean_cars['window'] == '[-1,+1]']
    if len(window_11) > 0:
        top_neg = window_11.nsmallest(5, 'car')
        for _, row in top_neg.iterrows():
            print(f"  {row['brand']:15s} {row['event_date']}: "
                  f"CAR={row['car']*100:>+6.2f}%, mentions={row['boycott_mentions']:.0f}")
    print()

    # Top positive CAR events
    print("Top 5 Most Positive CAR Events ([-1,+1] window):")
    if len(window_11) > 0:
        top_pos = window_11.nlargest(5, 'car')
        for _, row in top_pos.iterrows():
            print(f"  {row['brand']:15s} {row['event_date']}: "
                  f"CAR={row['car']*100:>+6.2f}%, mentions={row['boycott_mentions']:.0f}")
    print()


def main():
    """Run complete event study pipeline."""
    print()
    print("=" * 70)
    print("PHASE 5: COMPLETE EVENT STUDY PIPELINE")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Load panel
    print("Loading panel...", end=" ", flush=True)
    panel = pd.read_parquet(LAYER2_FILE)
    print(f"✓ {len(panel):,} brand-days")
    print()

    # Get date range
    dates = pd.to_datetime(panel['date_only'])
    start_date = (dates.min() - timedelta(days=30)).strftime('%Y-%m-%d')
    end_date = (dates.max() + timedelta(days=30)).strftime('%Y-%m-%d')

    # Step 1: Fetch S&P 500
    market = fetch_sp500_returns(start_date, end_date)

    # Step 2: Calculate abnormal returns
    panel = merge_market_returns(panel, market)

    # Step 3: Define boycott events
    panel = define_boycott_events(panel, percentile=THRESHOLD_PERCENTILE)

    # Step 4: Calculate CARs
    cars_df = calculate_all_cars(panel, EVENT_WINDOWS)

    # Step 5: Flag confounds
    if not cars_df.empty:
        cars_df = flag_confounds(cars_df, panel)

    # Step 6: Save results
    save_results(cars_df, panel)

    # Final summary
    print_final_summary(cars_df, panel)

    print("=" * 70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()

    return cars_df, panel


if __name__ == '__main__':
    cars_df, panel = main()
