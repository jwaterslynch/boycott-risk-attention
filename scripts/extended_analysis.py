#!/usr/bin/env python3
"""
Extended Analysis: Squeezing More from the Brandwatch Data

Tasks:
6. Continuous panel regression (not just events)
7. Alternative outcomes (volatility, volume)
8. Sustained vs spike effects
9. Platform breakdown
10. Starbucks deep dive
11. Sentiment interaction
12. Geographic concentration

Author: Claude Code
Date: 2024-12-22
"""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime, timedelta
import warnings

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

warnings.filterwarnings('ignore')

# Configuration
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"
CARS_FILE = OUTPUT_DIR / "event_study_cars.parquet"

US_BRANDS = ['starbucks', 'chipotle', 'wendy', 'krispy kreme']


def load_data():
    """Load panel data."""
    print("Loading data...")
    panel = pd.read_parquet(LAYER2_FILE)
    panel['date_only'] = pd.to_datetime(panel['date_only'])

    # Filter to US brands
    panel = panel[panel['brand'].isin(US_BRANDS)].copy()
    print(f"  Panel: {len(panel):,} US brand-days")
    print(f"  With returns: {panel['abnormal_return'].notna().sum():,}")
    print()
    return panel


# =============================================================================
# TASK 10: STARBUCKS DEEP DIVE
# =============================================================================

def task10_starbucks_deep_dive(panel: pd.DataFrame):
    """Deep dive on Starbucks - the one significant result."""
    print("=" * 70)
    print("TASK 10: STARBUCKS DEEP DIVE")
    print("=" * 70)
    print()

    # Filter to Starbucks
    sbux = panel[panel['brand'] == 'starbucks'].copy()
    sbux = sbux.sort_values('date_only')

    # Load CARs
    cars = pd.read_parquet(CARS_FILE)
    cars['event_date'] = pd.to_datetime(cars['event_date'])
    sbux_cars = cars[cars['brand'] == 'starbucks'].copy()

    # Get the events (based on is_boycott_event or is_first_event)
    sbux_events = sbux[sbux.get('is_first_event', sbux.get('is_boycott_event', False)) == True].copy()

    print(f"Starbucks total brand-days: {len(sbux)}")
    print(f"Starbucks boycott events: {len(sbux_events)}")
    print()

    # Get 3-day and 5-day CARs for each event
    car_3day = sbux_cars[sbux_cars['window'] == '[-1,+1]'][['event_date', 'car', 'boycott_mentions']].copy()
    car_3day.columns = ['date_only', 'car_3day', 'mentions']
    car_5day = sbux_cars[sbux_cars['window'] == '[-2,+2]'][['event_date', 'car']].copy()
    car_5day.columns = ['date_only', 'car_5day']

    # Merge
    sbux_events = sbux_events.merge(car_3day, on='date_only', how='left')
    sbux_events = sbux_events.merge(car_5day, on='date_only', how='left')

    # Categorize by period
    def categorize_period(date):
        if date >= datetime(2023, 10, 1) and date <= datetime(2023, 12, 31):
            return 'Gaza (Oct-Dec 2023)'
        elif date >= datetime(2020, 6, 1) and date <= datetime(2020, 6, 30):
            return 'BLM (June 2020)'
        elif date >= datetime(2021, 12, 1) and date <= datetime(2021, 12, 31):
            return 'Union (Dec 2021)'
        else:
            return 'Other'

    sbux_events['period'] = sbux_events['date_only'].apply(categorize_period)

    # Print all events
    print("All Starbucks Events:")
    print("-" * 100)
    print(f"{'Date':<12} {'Period':<20} {'Mentions':>10} {'Share':>8} {'CAR_3d':>10} {'CAR_5d':>10}")
    print("-" * 100)

    for _, row in sbux_events.sort_values('date_only').iterrows():
        car3 = f"{row['car_3day']*100:>+7.2f}%" if pd.notna(row['car_3day']) else "    N/A"
        car5 = f"{row['car_5day']*100:>+7.2f}%" if pd.notna(row['car_5day']) else "    N/A"
        print(f"{str(row['date_only'].date()):<12} {row['period']:<20} "
              f"{row['boycott_mentions']:>10.0f} {row['boycott_share']*100:>7.1f}% "
              f"{car3:>10} {car5:>10}")
    print()

    # Stats by period
    print("Summary by Period:")
    print("-" * 60)
    for period in ['Gaza (Oct-Dec 2023)', 'BLM (June 2020)', 'Union (Dec 2021)', 'Other']:
        period_data = sbux_events[sbux_events['period'] == period]
        if len(period_data) == 0:
            continue
        mean_car = period_data['car_3day'].mean() * 100 if period_data['car_3day'].notna().any() else np.nan
        n = len(period_data)
        print(f"  {period:<25}: n={n:>2}, mean CAR_3d={mean_car:>+6.2f}%")
    print()

    # Which events drove the negative CAR?
    print("Top 5 Most Negative CAR Events:")
    print("-" * 60)
    top_neg = sbux_events.dropna(subset=['car_3day']).nsmallest(5, 'car_3day')
    for _, row in top_neg.iterrows():
        print(f"  {str(row['date_only'].date())}: CAR_3d={row['car_3day']*100:>+6.2f}%, "
              f"mentions={row['boycott_mentions']:.0f}, period={row['period']}")
    print()

    # Save detailed CSV
    output_cols = ['date_only', 'period', 'boycott_mentions', 'boycott_share',
                   'car_3day', 'car_5day', 'abnormal_return', 'stock_return']
    sbux_events_out = sbux_events[[c for c in output_cols if c in sbux_events.columns]].copy()
    sbux_events_out.to_csv(OUTPUT_DIR / 'starbucks_deep_dive.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'starbucks_deep_dive.csv'}")
    print()

    # Create timeline visualization
    print("Creating timeline visualization...")

    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

    # Plot 1: Boycott mentions
    ax1 = axes[0]
    ax1.fill_between(sbux['date_only'], sbux['boycott_mentions'], alpha=0.7, color='red', label='Boycott Mentions')
    ax1.set_ylabel('Boycott Mentions')
    ax1.set_title('Starbucks: Boycott Activity and Stock Returns Over Time')
    ax1.legend(loc='upper left')

    # Mark event dates
    for _, row in sbux_events.iterrows():
        ax1.axvline(row['date_only'], color='black', linestyle='--', alpha=0.3)

    # Plot 2: Abnormal returns
    ax2 = axes[1]
    sbux_with_ar = sbux.dropna(subset=['abnormal_return'])
    colors = ['green' if x >= 0 else 'red' for x in sbux_with_ar['abnormal_return']]
    ax2.bar(sbux_with_ar['date_only'], sbux_with_ar['abnormal_return'] * 100,
            color=colors, alpha=0.6, width=1)
    ax2.axhline(0, color='black', linewidth=0.5)
    ax2.set_ylabel('Abnormal Return (%)')
    ax2.set_ylim(-10, 10)

    # Plot 3: Cumulative abnormal return
    ax3 = axes[2]
    sbux_with_ar = sbux_with_ar.sort_values('date_only')
    sbux_with_ar['cum_ar'] = sbux_with_ar['abnormal_return'].cumsum() * 100
    ax3.plot(sbux_with_ar['date_only'], sbux_with_ar['cum_ar'], color='blue', linewidth=1)
    ax3.axhline(0, color='black', linewidth=0.5)
    ax3.set_ylabel('Cumulative AR (%)')
    ax3.set_xlabel('Date')

    # Highlight key periods
    for ax in axes:
        ax.axvspan(datetime(2023, 10, 1), datetime(2023, 12, 31), alpha=0.1, color='orange', label='Gaza Period')
        ax.axvspan(datetime(2020, 6, 1), datetime(2020, 6, 30), alpha=0.1, color='purple', label='BLM Period')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'starbucks_timeline.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {OUTPUT_DIR / 'starbucks_timeline.png'}")
    print()

    return sbux_events


# =============================================================================
# TASK 6: CONTINUOUS PANEL REGRESSION
# =============================================================================

def task6_continuous_regression(panel: pd.DataFrame):
    """Panel regression using continuous boycott intensity."""
    print("=" * 70)
    print("TASK 6: CONTINUOUS PANEL REGRESSION")
    print("=" * 70)
    print()

    # Prepare data
    panel = panel.sort_values(['brand', 'date_only']).copy()

    # Create lagged variables
    panel['boycott_mentions_lag1'] = panel.groupby('brand')['boycott_mentions'].shift(1)
    panel['boycott_mentions_lag2'] = panel.groupby('brand')['boycott_mentions'].shift(2)
    panel['return_lag1'] = panel.groupby('brand')['abnormal_return'].shift(1)

    # Create day of week
    panel['dow'] = panel['date_only'].dt.dayofweek

    # Filter to rows with returns and lagged data
    reg_data = panel.dropna(subset=['abnormal_return', 'boycott_mentions_lag1',
                                     'return_lag1', 'market_return']).copy()

    print(f"Regression sample: {len(reg_data):,} observations")
    print()

    results = []

    # Model 1: Same-day relationship
    print("Model 1: return_t ~ boycott_mentions_t")
    print("-" * 50)
    y = reg_data['abnormal_return']
    X = reg_data['boycott_mentions']
    slope, intercept, r, p, se = stats.linregress(X, y)
    t_stat = slope / se
    print(f"  Coefficient: {slope:.8f}")
    print(f"  t-stat: {t_stat:.3f}")
    print(f"  p-value: {p:.4f}")
    print(f"  R-squared: {r**2:.6f}")
    results.append({
        'model': 'Same-day',
        'variable': 'boycott_mentions_t',
        'coefficient': slope,
        't_stat': t_stat,
        'p_value': p,
        'r_squared': r**2,
        'n': len(reg_data)
    })
    print()

    # Model 2: Lagged relationship (predictive)
    print("Model 2: return_t ~ boycott_mentions_t-1")
    print("-" * 50)
    y = reg_data['abnormal_return']
    X = reg_data['boycott_mentions_lag1']
    slope, intercept, r, p, se = stats.linregress(X, y)
    t_stat = slope / se
    print(f"  Coefficient: {slope:.8f}")
    print(f"  t-stat: {t_stat:.3f}")
    print(f"  p-value: {p:.4f}")
    print(f"  R-squared: {r**2:.6f}")
    results.append({
        'model': 'Lagged (t-1)',
        'variable': 'boycott_mentions_t-1',
        'coefficient': slope,
        't_stat': t_stat,
        'p_value': p,
        'r_squared': r**2,
        'n': len(reg_data)
    })
    print()

    # Model 3: With controls (simple OLS with demeaned brand FE)
    print("Model 3: return_t ~ boycott_mentions_t-1 + return_t-1 + market_return_t")
    print("-" * 50)

    # Demean by brand (simple fixed effects)
    for col in ['abnormal_return', 'boycott_mentions_lag1', 'return_lag1']:
        reg_data[f'{col}_dm'] = reg_data.groupby('brand')[col].transform(lambda x: x - x.mean())

    # Multiple regression
    from numpy.linalg import lstsq

    y = reg_data['abnormal_return_dm'].values
    X = np.column_stack([
        np.ones(len(reg_data)),
        reg_data['boycott_mentions_lag1_dm'].values,
        reg_data['return_lag1_dm'].values,
        reg_data['market_return'].values
    ])

    # OLS
    coeffs, residuals, rank, s = lstsq(X, y, rcond=None)
    y_pred = X @ coeffs
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot

    # Standard errors (simplified)
    n = len(y)
    k = X.shape[1]
    mse = ss_res / (n - k)
    var_coef = mse * np.linalg.inv(X.T @ X).diagonal()
    se_coef = np.sqrt(var_coef)
    t_stats = coeffs / se_coef
    p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), n - k))

    var_names = ['intercept', 'boycott_mentions_t-1', 'return_t-1', 'market_return']
    for i, (var, coef, t, p) in enumerate(zip(var_names, coeffs, t_stats, p_values)):
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  {var:25s}: coef={coef:>12.8f}, t={t:>7.3f}{sig}")
        if var == 'boycott_mentions_t-1':
            results.append({
                'model': 'With controls (FE)',
                'variable': var,
                'coefficient': coef,
                't_stat': t,
                'p_value': p,
                'r_squared': r_squared,
                'n': n
            })
    print(f"  R-squared: {r_squared:.6f}")
    print()

    # Model 4: By brand
    print("Model 4: Lagged relationship BY BRAND")
    print("-" * 50)
    for brand in US_BRANDS:
        brand_data = reg_data[reg_data['brand'] == brand]
        if len(brand_data) < 30:
            continue
        y = brand_data['abnormal_return']
        X = brand_data['boycott_mentions_lag1']
        slope, intercept, r, p, se = stats.linregress(X, y)
        t_stat = slope / se
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  {brand:15s}: coef={slope:>12.8f}, t={t_stat:>6.2f}{sig}, n={len(brand_data)}")
        results.append({
            'model': f'By brand: {brand}',
            'variable': 'boycott_mentions_t-1',
            'coefficient': slope,
            't_stat': t_stat,
            'p_value': p,
            'r_squared': r**2,
            'n': len(brand_data)
        })
    print()

    # Save results
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'panel_regression_results.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'panel_regression_results.csv'}")
    print()

    return results_df


# =============================================================================
# TASK 8: SUSTAINED VS SPIKE
# =============================================================================

def task8_sustained_vs_spike(panel: pd.DataFrame):
    """Compare sustained campaigns vs one-day spikes."""
    print("=" * 70)
    print("TASK 8: SUSTAINED VS SPIKE EFFECTS")
    print("=" * 70)
    print()

    panel = panel.sort_values(['brand', 'date_only']).copy()

    # Create is_boycott_day if not exists
    if 'is_boycott_day' not in panel.columns:
        panel['is_boycott_day'] = panel['boycott_mentions'] > 0

    # Calculate boycott streak
    def calc_streak(group):
        streak = []
        current_streak = 0
        for val in group['is_boycott_day']:
            if val:
                current_streak += 1
            else:
                current_streak = 0
            streak.append(current_streak)
        return streak

    panel['boycott_streak'] = panel.groupby('brand').apply(
        lambda x: pd.Series(calc_streak(x), index=x.index)
    ).reset_index(level=0, drop=True)

    # Rolling sums
    panel['boycott_3d'] = panel.groupby('brand')['boycott_mentions'].transform(
        lambda x: x.rolling(3, min_periods=1).sum()
    )
    panel['boycott_7d'] = panel.groupby('brand')['boycott_mentions'].transform(
        lambda x: x.rolling(7, min_periods=1).sum()
    )

    print("Rolling boycott measures created")
    print(f"  Max streak: {panel['boycott_streak'].max()}")
    print(f"  Mean 3-day sum: {panel['boycott_3d'].mean():.2f}")
    print(f"  Mean 7-day sum: {panel['boycott_7d'].mean():.2f}")
    print()

    # Compare sustained (streak >= 3) vs spike (streak == 1)
    # Get the LAST day of each streak for comparison
    panel['streak_end'] = panel.groupby('brand')['boycott_streak'].transform(
        lambda x: (x.shift(-1).fillna(0) < x) | (x.shift(-1).isna())
    )

    sustained = panel[(panel['boycott_streak'] >= 3) & panel['streak_end']]
    spike = panel[(panel['boycott_streak'] == 1) & panel['streak_end']]

    print(f"Sustained campaigns (streak >= 3 days): {len(sustained)}")
    print(f"One-day spikes (streak == 1 day): {len(spike)}")
    print()

    results = []

    # Compare abnormal returns
    print("Abnormal Returns Comparison:")
    print("-" * 50)

    for name, data in [('Sustained (3+ days)', sustained), ('Spike (1 day)', spike)]:
        data_with_ar = data.dropna(subset=['abnormal_return'])
        if len(data_with_ar) == 0:
            continue
        mean_ar = data_with_ar['abnormal_return'].mean() * 100
        std_ar = data_with_ar['abnormal_return'].std() * 100
        n = len(data_with_ar)
        t_stat = (mean_ar / 100) / (std_ar / 100 / np.sqrt(n)) if std_ar > 0 else 0
        sig = '***' if abs(t_stat) > 2.58 else '**' if abs(t_stat) > 1.96 else '*' if abs(t_stat) > 1.65 else ''

        print(f"  {name:25s}: n={n:>3}, mean AR={mean_ar:>+6.2f}%, t={t_stat:>+5.2f}{sig}")
        results.append({
            'type': name,
            'n': n,
            'mean_ar': mean_ar,
            'std_ar': std_ar,
            't_stat': t_stat,
            'mean_mentions': data['boycott_mentions'].mean()
        })
    print()

    # Regression: Does streak length predict larger effects?
    print("Regression: AR ~ boycott_streak (among boycott days)")
    print("-" * 50)
    boycott_days = panel[(panel['boycott_mentions'] > 0) & panel['abnormal_return'].notna()].copy()

    if len(boycott_days) > 10:
        y = boycott_days['abnormal_return']
        X = boycott_days['boycott_streak']
        slope, intercept, r, p, se = stats.linregress(X, y)
        t_stat = slope / se
        print(f"  Coefficient: {slope:.8f}")
        print(f"  t-stat: {t_stat:.3f}")
        print(f"  p-value: {p:.4f}")
        print(f"  Interpretation: Each additional streak day → {slope*100:.4f}% AR")
    print()

    # Save
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'sustained_vs_spike.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'sustained_vs_spike.csv'}")
    print()

    return results_df


# =============================================================================
# TASK 7: ALTERNATIVE OUTCOMES (VOLATILITY)
# =============================================================================

def task7_alternative_outcomes(panel: pd.DataFrame):
    """Test alternative outcomes: volatility, extreme returns."""
    print("=" * 70)
    print("TASK 7: ALTERNATIVE OUTCOMES")
    print("=" * 70)
    print()

    panel = panel.sort_values(['brand', 'date_only']).copy()

    # A) Realized volatility (5-day rolling std)
    panel['realized_vol'] = panel.groupby('brand')['abnormal_return'].transform(
        lambda x: x.rolling(5, min_periods=3).std()
    )

    # B) Absolute return (return dispersion)
    panel['abs_ar'] = panel['abnormal_return'].abs()

    # C) Lagged boycott
    panel['boycott_lag1'] = panel.groupby('brand')['boycott_mentions'].shift(1)

    results = []

    # Test 1: Does boycott predict higher volatility?
    print("Test 1: realized_vol_t ~ boycott_mentions_t-1")
    print("-" * 50)
    reg_data = panel.dropna(subset=['realized_vol', 'boycott_lag1'])

    if len(reg_data) > 30:
        y = reg_data['realized_vol']
        X = reg_data['boycott_lag1']
        slope, intercept, r, p, se = stats.linregress(X, y)
        t_stat = slope / se
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  Coefficient: {slope:.8f}")
        print(f"  t-stat: {t_stat:.3f}{sig}")
        print(f"  p-value: {p:.4f}")
        print(f"  Interpretation: Each mention → {slope*100:.4f}pp increase in volatility")
        results.append({
            'outcome': 'realized_volatility',
            'predictor': 'boycott_mentions_t-1',
            'coefficient': slope,
            't_stat': t_stat,
            'p_value': p,
            'n': len(reg_data)
        })
    print()

    # Test 2: Does boycott predict more extreme returns?
    print("Test 2: |abnormal_return|_t ~ boycott_mentions_t")
    print("-" * 50)
    reg_data = panel.dropna(subset=['abs_ar', 'boycott_mentions'])

    if len(reg_data) > 30:
        y = reg_data['abs_ar']
        X = reg_data['boycott_mentions']
        slope, intercept, r, p, se = stats.linregress(X, y)
        t_stat = slope / se
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  Coefficient: {slope:.8f}")
        print(f"  t-stat: {t_stat:.3f}{sig}")
        print(f"  p-value: {p:.4f}")
        print(f"  Interpretation: Each mention → {slope*100:.4f}pp larger |return|")
        results.append({
            'outcome': 'absolute_return',
            'predictor': 'boycott_mentions_t',
            'coefficient': slope,
            't_stat': t_stat,
            'p_value': p,
            'n': len(reg_data)
        })
    print()

    # Test 3: High boycott days vs low boycott days
    print("Test 3: Compare volatility on high vs low boycott days")
    print("-" * 50)
    panel['high_boycott'] = panel['boycott_mentions'] > panel['boycott_mentions'].quantile(0.9)
    high_days = panel[panel['high_boycott'] & panel['realized_vol'].notna()]
    low_days = panel[~panel['high_boycott'] & panel['realized_vol'].notna()]

    if len(high_days) > 5 and len(low_days) > 5:
        mean_high = high_days['realized_vol'].mean() * 100
        mean_low = low_days['realized_vol'].mean() * 100
        # Two-sample t-test
        t_stat, p_val = stats.ttest_ind(high_days['realized_vol'], low_days['realized_vol'])

        print(f"  High boycott days (top 10%): mean vol = {mean_high:.3f}%, n={len(high_days)}")
        print(f"  Low boycott days: mean vol = {mean_low:.3f}%, n={len(low_days)}")
        print(f"  Difference: {mean_high - mean_low:+.3f}pp")
        print(f"  t-stat: {t_stat:.3f}, p-value: {p_val:.4f}")
    print()

    # Save
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'alternative_outcomes.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'alternative_outcomes.csv'}")
    print()

    return results_df


# =============================================================================
# TASK 9: PLATFORM BREAKDOWN
# =============================================================================

def task9_platform_effects(panel: pd.DataFrame):
    """Test if different platforms carry different signals."""
    print("=" * 70)
    print("TASK 9: PLATFORM EFFECTS")
    print("=" * 70)
    print()

    panel = panel.copy()

    # Calculate platform shares
    panel['twitter_share'] = panel['n_twitter'] / panel['total_mentions'].replace(0, np.nan)
    panel['reddit_share'] = panel['n_reddit'] / panel['total_mentions'].replace(0, np.nan)
    panel['tumblr_share'] = panel['n_tumblr'] / panel['total_mentions'].replace(0, np.nan)

    results = []

    # Filter to boycott days with returns
    boycott_days = panel[(panel['boycott_mentions'] > 0) & panel['abnormal_return'].notna()].copy()
    print(f"Boycott days with returns: {len(boycott_days)}")
    print()

    # Test each platform
    print("Platform share vs abnormal return (on boycott days):")
    print("-" * 60)

    for platform in ['twitter', 'reddit', 'tumblr']:
        col = f'{platform}_share'
        data = boycott_days.dropna(subset=[col])
        if len(data) < 20:
            continue

        y = data['abnormal_return']
        X = data[col]
        slope, intercept, r, p, se = stats.linregress(X, y)
        t_stat = slope / se
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''

        print(f"  {platform:10s}: coef={slope*100:>+7.3f}%, t={t_stat:>+5.2f}{sig}, n={len(data)}")
        results.append({
            'platform': platform,
            'coefficient': slope,
            't_stat': t_stat,
            'p_value': p,
            'n': len(data)
        })
    print()

    # Compare Twitter-led vs Reddit-led boycotts
    print("Comparison: Twitter-led vs Reddit-led boycotts")
    print("-" * 60)
    twitter_led = boycott_days[boycott_days['twitter_share'] > 0.5]
    reddit_led = boycott_days[boycott_days['reddit_share'] > 0.5]

    for name, data in [('Twitter-led (>50%)', twitter_led), ('Reddit-led (>50%)', reddit_led)]:
        if len(data) < 5:
            continue
        mean_ar = data['abnormal_return'].mean() * 100
        n = len(data)
        print(f"  {name:25s}: n={n:>3}, mean AR={mean_ar:>+6.2f}%")
    print()

    # Save
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'platform_effects.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'platform_effects.csv'}")
    print()

    return results_df


# =============================================================================
# TASK 11: SENTIMENT INTERACTION
# =============================================================================

def task11_sentiment_interaction(panel: pd.DataFrame):
    """Test if negative sentiment amplifies boycott effect."""
    print("=" * 70)
    print("TASK 11: SENTIMENT INTERACTION")
    print("=" * 70)
    print()

    panel = panel.copy()

    # Create interaction term
    panel['boycott_x_negative'] = panel['boycott_mentions'] * panel['neg_share']

    # Regression on boycott days
    boycott_days = panel[(panel['boycott_mentions'] > 0) & panel['abnormal_return'].notna()].copy()
    print(f"Boycott days with returns: {len(boycott_days)}")
    print()

    results = []

    # Simple regression: AR ~ boycott_mentions + neg_share + interaction
    print("Model: AR ~ boycott_mentions + neg_share + (boycott × neg_share)")
    print("-" * 60)

    y = boycott_days['abnormal_return'].values
    X = np.column_stack([
        np.ones(len(boycott_days)),
        boycott_days['boycott_mentions'].values,
        boycott_days['neg_share'].values,
        boycott_days['boycott_x_negative'].values
    ])

    # OLS
    coeffs, residuals, rank, s = np.linalg.lstsq(X, y, rcond=None)
    y_pred = X @ coeffs
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot

    n, k = len(y), X.shape[1]
    mse = ss_res / (n - k)
    var_coef = mse * np.linalg.inv(X.T @ X).diagonal()
    se_coef = np.sqrt(var_coef)
    t_stats = coeffs / se_coef
    p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), n - k))

    var_names = ['intercept', 'boycott_mentions', 'neg_share', 'boycott × neg_share']
    for var, coef, t, p in zip(var_names, coeffs, t_stats, p_values):
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  {var:25s}: coef={coef:>12.8f}, t={t:>+6.2f}{sig}")
        results.append({
            'variable': var,
            'coefficient': coef,
            't_stat': t,
            'p_value': p
        })

    print(f"  R-squared: {r_squared:.6f}")
    print()

    # Interpretation
    print("Interpretation:")
    if p_values[3] < 0.1:
        print("  The interaction term is significant → sentiment amplifies boycott effect")
    else:
        print("  The interaction term is not significant → sentiment doesn't amplify effect")
    print()

    # Save
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'sentiment_interaction.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'sentiment_interaction.csv'}")
    print()

    return results_df


# =============================================================================
# TASK 12: GEOGRAPHIC CONCENTRATION
# =============================================================================

def task12_geographic_effects(panel: pd.DataFrame):
    """Test if geographically concentrated boycotts have larger effects."""
    print("=" * 70)
    print("TASK 12: GEOGRAPHIC CONCENTRATION")
    print("=" * 70)
    print()

    panel = panel.copy()

    # geo_hhi already exists in panel
    # Create interaction
    panel['boycott_x_geo'] = panel['boycott_mentions'] * panel['geo_hhi']

    boycott_days = panel[(panel['boycott_mentions'] > 0) &
                         panel['abnormal_return'].notna() &
                         panel['geo_hhi'].notna()].copy()

    print(f"Boycott days with geo data and returns: {len(boycott_days)}")
    print(f"Mean geo_hhi: {boycott_days['geo_hhi'].mean():.3f}")
    print(f"  (1.0 = all from one country, lower = more dispersed)")
    print()

    results = []

    # Simple correlation
    print("Correlation: geo_hhi vs abnormal_return")
    print("-" * 50)
    corr = boycott_days['geo_hhi'].corr(boycott_days['abnormal_return'])
    print(f"  Correlation: {corr:.4f}")
    print()

    # Split by concentration
    print("Comparison: Concentrated vs Dispersed boycotts")
    print("-" * 50)
    median_hhi = boycott_days['geo_hhi'].median()
    concentrated = boycott_days[boycott_days['geo_hhi'] > median_hhi]
    dispersed = boycott_days[boycott_days['geo_hhi'] <= median_hhi]

    for name, data in [('Concentrated (high HHI)', concentrated),
                       ('Dispersed (low HHI)', dispersed)]:
        mean_ar = data['abnormal_return'].mean() * 100
        n = len(data)
        print(f"  {name:25s}: n={n:>3}, mean AR={mean_ar:>+6.2f}%")
        results.append({
            'group': name,
            'n': n,
            'mean_ar': mean_ar,
            'mean_hhi': data['geo_hhi'].mean()
        })
    print()

    # Regression
    print("Regression: AR ~ boycott_mentions + geo_hhi + interaction")
    print("-" * 50)

    y = boycott_days['abnormal_return'].values
    X = np.column_stack([
        np.ones(len(boycott_days)),
        boycott_days['boycott_mentions'].values,
        boycott_days['geo_hhi'].values,
        boycott_days['boycott_x_geo'].values
    ])

    coeffs, residuals, rank, s = np.linalg.lstsq(X, y, rcond=None)
    n, k = len(y), X.shape[1]
    ss_res = np.sum((y - X @ coeffs) ** 2)
    mse = ss_res / (n - k)
    var_coef = mse * np.linalg.inv(X.T @ X).diagonal()
    se_coef = np.sqrt(var_coef)
    t_stats = coeffs / se_coef
    p_values = 2 * (1 - stats.t.cdf(np.abs(t_stats), n - k))

    var_names = ['intercept', 'boycott_mentions', 'geo_hhi', 'boycott × geo_hhi']
    for var, coef, t, p in zip(var_names, coeffs, t_stats, p_values):
        sig = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f"  {var:25s}: coef={coef:>12.8f}, t={t:>+6.2f}{sig}")
    print()

    # Save
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUTPUT_DIR / 'geographic_effects.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'geographic_effects.csv'}")
    print()

    return results_df


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Run all extended analyses."""
    print()
    print("=" * 70)
    print("EXTENDED ANALYSIS: SQUEEZING MORE FROM BRANDWATCH DATA")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Load data
    panel = load_data()

    # Run tasks in priority order
    results = {}

    # Task 10: Starbucks deep dive (PRIORITY 1)
    results['starbucks'] = task10_starbucks_deep_dive(panel)

    # Task 6: Continuous regression (PRIORITY 2)
    results['regression'] = task6_continuous_regression(panel)

    # Task 8: Sustained vs spike (PRIORITY 3)
    results['sustained'] = task8_sustained_vs_spike(panel)

    # Task 7: Alternative outcomes (PRIORITY 4)
    results['alternatives'] = task7_alternative_outcomes(panel)

    # Task 9: Platform effects
    results['platform'] = task9_platform_effects(panel)

    # Task 11: Sentiment interaction
    results['sentiment'] = task11_sentiment_interaction(panel)

    # Task 12: Geographic effects
    results['geographic'] = task12_geographic_effects(panel)

    print("=" * 70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()

    return results


if __name__ == '__main__':
    results = main()
