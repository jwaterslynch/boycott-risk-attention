#!/usr/bin/env python3
"""
Final Cleanup Tasks

Tasks:
13. Starbucks Q4 2023 confound check
14. Summary statistics table
15. Variable definitions document
16. Final file inventory

Author: Claude Code
Date: 2024-12-22
"""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime, timedelta
import warnings
import os

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

warnings.filterwarnings('ignore')

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"

US_BRANDS = ['starbucks', 'chipotle', 'wendy', 'krispy kreme']


# =============================================================================
# TASK 13: STARBUCKS CONFOUND CHECK
# =============================================================================

def task13_starbucks_confounds():
    """Check for confounds around Starbucks Gaza-period events."""
    print("=" * 70)
    print("TASK 13: STARBUCKS Q4 2023 CONFOUND CHECK")
    print("=" * 70)
    print()

    # Load panel
    panel = pd.read_parquet(LAYER2_FILE)
    panel['date_only'] = pd.to_datetime(panel['date_only'])

    # Load S&P 500 data
    sp500 = pd.read_csv(OUTPUT_DIR / 'sp500_daily_returns.csv')
    sp500['date'] = pd.to_datetime(sp500['date'])

    # Starbucks events from deep dive
    sbux_events = pd.read_csv(OUTPUT_DIR / 'starbucks_deep_dive.csv')
    sbux_events['date_only'] = pd.to_datetime(sbux_events['date_only'])

    # Filter to Gaza period
    gaza_events = sbux_events[sbux_events['period'] == 'Gaza (Oct-Dec 2023)'].copy()

    print(f"Gaza-period Starbucks events: {len(gaza_events)}")
    print()

    # Key dates in Q4 2023
    # FOMC meetings: Nov 1, Dec 13
    # Starbucks earnings: typically early November (Q4 FY2023 was Nov 2, 2023)
    fomc_dates = [datetime(2023, 11, 1), datetime(2023, 12, 13)]
    earnings_date = datetime(2023, 11, 2)  # SBUX Q4 FY2023 earnings

    results = []

    print("Event-by-event analysis:")
    print("-" * 90)
    print(f"{'Date':<12} {'Mentions':>8} {'CAR_5d':>8} {'Mkt Ret':>8} {'Earnings':>10} {'FOMC':>8} {'Notes':<30}")
    print("-" * 90)

    for _, event in gaza_events.iterrows():
        event_date = event['date_only']

        # Get market return
        mkt_row = sp500[sp500['date'].dt.date == event_date.date()]
        mkt_return = mkt_row['market_return'].values[0] * 100 if len(mkt_row) > 0 else np.nan

        # Check for earnings within ±5 days
        days_from_earnings = abs((event_date - earnings_date).days)
        earnings_nearby = days_from_earnings <= 5

        # Check for FOMC within ±2 days
        fomc_nearby = any(abs((event_date - fomc).days) <= 2 for fomc in fomc_dates)

        # Notes
        notes = []
        if earnings_nearby:
            notes.append(f"Earnings {days_from_earnings}d away")
        if fomc_nearby:
            notes.append("Near FOMC")
        if mkt_return < -1:
            notes.append("Mkt down >1%")
        notes_str = "; ".join(notes) if notes else "-"

        car_5d = event.get('car_5day', np.nan)
        car_str = f"{car_5d*100:>+6.2f}%" if pd.notna(car_5d) else "    N/A"
        mkt_str = f"{mkt_return:>+6.2f}%" if pd.notna(mkt_return) else "    N/A"

        print(f"{str(event_date.date()):<12} {event['boycott_mentions']:>8.0f} "
              f"{car_str:>8} {mkt_str:>8} "
              f"{'Yes' if earnings_nearby else 'No':>10} "
              f"{'Yes' if fomc_nearby else 'No':>8} {notes_str:<30}")

        results.append({
            'date': event_date.date(),
            'boycott_mentions': event['boycott_mentions'],
            'car_5day': car_5d,
            'market_return': mkt_return / 100 if pd.notna(mkt_return) else np.nan,
            'earnings_nearby': earnings_nearby,
            'fomc_nearby': fomc_nearby,
            'days_from_earnings': days_from_earnings,
            'notes': notes_str
        })

    print()

    # Summary
    df = pd.DataFrame(results)
    n_earnings = df['earnings_nearby'].sum()
    n_fomc = df['fomc_nearby'].sum()
    mean_mkt = df['market_return'].mean() * 100

    print("Summary:")
    print("-" * 50)
    print(f"  Events near earnings (±5 days): {n_earnings} / {len(df)}")
    print(f"  Events near FOMC (±2 days): {n_fomc} / {len(df)}")
    print(f"  Mean market return on event days: {mean_mkt:+.2f}%")
    print()

    # Interpretation
    print("Interpretation:")
    print("-" * 50)
    if n_earnings > 0:
        print(f"  ⚠️ {n_earnings} events within 5 days of earnings — potential confound")
    if n_fomc > 0:
        print(f"  ⚠️ {n_fomc} events near FOMC meetings — potential confound")
    if mean_mkt < -0.1:
        print(f"  ⚠️ Market was down on average ({mean_mkt:.2f}%) — Starbucks CAR may reflect market weakness")
    print()

    # Save
    df.to_csv(OUTPUT_DIR / 'starbucks_confound_check.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'starbucks_confound_check.csv'}")
    print()

    return df


# =============================================================================
# TASK 14: SUMMARY STATISTICS
# =============================================================================

def task14_summary_statistics():
    """Create publication-ready summary statistics."""
    print("=" * 70)
    print("TASK 14: SUMMARY STATISTICS TABLE")
    print("=" * 70)
    print()

    # Load panel
    panel = pd.read_parquet(LAYER2_FILE)
    panel = panel[panel['brand'].isin(US_BRANDS)].copy()

    # Filter to analysis sample (with returns)
    sample = panel[panel['abnormal_return'].notna()].copy()
    print(f"Analysis sample: {len(sample):,} brand-days with returns")
    print()

    # Variables to summarize
    variables = [
        ('stock_return', 'Stock Return (daily)'),
        ('abnormal_return', 'Abnormal Return'),
        ('market_return', 'Market Return'),
        ('boycott_mentions', 'Boycott Mentions'),
        ('boycott_share', 'Boycott Share'),
        ('total_mentions', 'Total Mentions'),
        ('unique_posts', 'Unique Posts'),
        ('echo_ratio', 'Echo Ratio (virality)'),
        ('neg_share', 'Negative Sentiment Share'),
        ('pos_share', 'Positive Sentiment Share'),
        ('geo_hhi', 'Geographic HHI'),
        ('n_twitter', 'Twitter Posts'),
        ('n_reddit', 'Reddit Posts'),
        ('n_tumblr', 'Tumblr Posts'),
    ]

    # Calculate summary statistics
    stats_list = []
    for var, label in variables:
        if var not in sample.columns:
            continue
        data = sample[var].dropna()
        stats_list.append({
            'Variable': label,
            'N': len(data),
            'Mean': data.mean(),
            'Std Dev': data.std(),
            'Min': data.min(),
            'P25': data.quantile(0.25),
            'Median': data.quantile(0.50),
            'P75': data.quantile(0.75),
            'Max': data.max()
        })

    stats_df = pd.DataFrame(stats_list)

    # Format for display
    print("Summary Statistics (Analysis Sample)")
    print("-" * 100)
    print(f"{'Variable':<25} {'N':>6} {'Mean':>10} {'Std':>10} {'Min':>10} {'P50':>10} {'Max':>10}")
    print("-" * 100)
    for _, row in stats_df.iterrows():
        print(f"{row['Variable']:<25} {row['N']:>6.0f} {row['Mean']:>10.4f} "
              f"{row['Std Dev']:>10.4f} {row['Min']:>10.4f} {row['Median']:>10.4f} {row['Max']:>10.4f}")
    print()

    # Save
    stats_df.to_csv(OUTPUT_DIR / 'summary_statistics.csv', index=False)
    print(f"Saved: {OUTPUT_DIR / 'summary_statistics.csv'}")
    print()

    # Correlation matrix
    print("Correlation Matrix")
    print("-" * 70)
    corr_vars = ['abnormal_return', 'boycott_mentions', 'neg_share', 'echo_ratio', 'total_mentions']
    corr_vars = [v for v in corr_vars if v in sample.columns]
    corr_matrix = sample[corr_vars].corr()

    # Display
    print(corr_matrix.round(3).to_string())
    print()

    # Save
    corr_matrix.to_csv(OUTPUT_DIR / 'correlation_matrix.csv')
    print(f"Saved: {OUTPUT_DIR / 'correlation_matrix.csv'}")
    print()

    return stats_df, corr_matrix


# =============================================================================
# TASK 15: VARIABLE DEFINITIONS
# =============================================================================

def task15_variable_definitions():
    """Create variable definitions document."""
    print("=" * 70)
    print("TASK 15: VARIABLE DEFINITIONS DOCUMENT")
    print("=" * 70)
    print()

    definitions = """# Variable Definitions

**Dataset:** `layer2_brand_day_panel.parquet`
**Unit of Analysis:** Brand-day
**Date Range:** 2019-12-31 to 2023-12-31
**Brands:** Starbucks, Chipotle, Wendy's, Krispy Kreme

---

## Identification Variables

| Variable | Definition | Source |
|----------|------------|--------|
| `brand` | Brand name (lowercase) | Brandwatch |
| `date_only` | Calendar date | Constructed |

---

## Social Media Activity (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `total_mentions` | Sum of all brand mentions (including echoes/reblogs) | Brandwatch | Weighted by virality |
| `unique_posts` | Count of unique posts | Brandwatch | Excludes duplicates |
| `total_echo` | Total reblog/retweet count | Brandwatch | Virality measure |
| `echo_ratio` | `total_mentions / unique_posts` | Constructed | >1 indicates viral content |

---

## Platform Breakdown (Brandwatch)

| Variable | Definition | Source |
|----------|------------|--------|
| `n_twitter` | Posts from Twitter | Brandwatch |
| `n_reddit` | Posts from Reddit | Brandwatch |
| `n_tumblr` | Posts from Tumblr | Brandwatch |
| `n_blog` | Posts from blogs | Brandwatch |
| `n_forum` | Posts from forums | Brandwatch |
| `n_facebook_public` | Posts from public Facebook | Brandwatch |
| `n_youtube` | Posts from YouTube | Brandwatch |
| `n_review` | Posts from review sites | Brandwatch |

---

## Sentiment (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `n_positive` | Posts with positive sentiment | Brandwatch | ML classifier |
| `n_negative` | Posts with negative sentiment | Brandwatch | ML classifier |
| `n_neutral` | Posts with neutral sentiment | Brandwatch | ML classifier |
| `total_sentiment` | `n_positive + n_negative + n_neutral` | Constructed | Should equal unique_posts |
| `pos_share` | `n_positive / total_sentiment` | Constructed | Range: 0-1 |
| `neg_share` | `n_negative / total_sentiment` | Constructed | Range: 0-1 |
| `neutral_share` | `n_neutral / total_sentiment` | Constructed | Range: 0-1 |

---

## Geographic (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `geo_hhi` | Herfindahl-Hirschman Index of country concentration | Constructed | 1.0 = all posts from one country |
| `top_country` | Most frequent country of origin | Brandwatch | ISO 3166-1 alpha-3 code |

---

## Boycott Classification (Constructed)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `boycott_mentions` | Posts classified as boycott-related | Brandwatch + Classifier | V2 classifier, 86% precision |
| `boycott_unique_posts` | Unique boycott posts | Constructed | |
| `boycott_echo` | Echo count on boycott posts | Constructed | |
| `boycott_share` | `boycott_mentions / total_mentions` | Constructed | Range: 0-1 |
| `is_boycott_day` | `boycott_mentions > 0` | Constructed | Binary |
| `is_boycott_event` | Top 10% of boycott_mentions by brand | Constructed | Event study threshold |
| `is_first_event` | First day of consecutive boycott events | Constructed | Clustering control |

---

## News Coverage (RavenPack)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `ravenpack_event_count` | Count of RavenPack events on this date | RavenPack | Entity-filtered |
| `ravenpack_titles` | First 3 news headlines | RavenPack | Concatenated |
| `news_backed` | `boycott_mentions > 0 AND ravenpack_event_count > 0` | Constructed | Only 2 days = True |

---

## Stock Returns (Refinitiv/Yahoo Finance)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `ric` | Reuters Instrument Code | Refinitiv | e.g., SBUX.OQ |
| `close` | Closing stock price | Refinitiv | Adjusted for splits |
| `stock_return` | Daily log return | Refinitiv | ln(P_t / P_{t-1}) |
| `stock_return_simple` | Daily simple return | Refinitiv | (P_t - P_{t-1}) / P_{t-1} |
| `market_return` | S&P 500 daily return | Yahoo Finance | ^GSPC / SPY |
| `abnormal_return` | `stock_return - market_return` | Constructed | Market-adjusted model |

---

## Event Study Variables (Constructed)

| Variable | Definition | Notes |
|----------|------------|-------|
| `car` | Cumulative Abnormal Return | Sum of AR over event window |
| `window` | Event window specification | e.g., "[-1,+1]" |
| `complete_window` | All trading days in window have returns | Boolean |

---

## Notes on Construction

### Deduplication
- Raw Brandwatch data had 800,686 posts
- After deduplication: 262,089 unique posts (67% reduction)
- Deduplication used: URL, full_text hash, author_id

### Boycott Classifier V2
- Pattern matching: "boycott" within 100 characters of brand name
- Match types: direct, hashtag, context, call_to_action
- Validated precision: 86%, recall: 92%

### Event Definition
- Threshold: Top 10% of boycott_mentions per brand
- Clustering: First day of consecutive events only
- Resulted in 61 first-in-cluster events

### Market Model
- Simple market-adjusted model: AR = Stock Return - Market Return
- No CAPM beta adjustment (restaurants have beta ≈ 1)
- S&P 500 from Yahoo Finance (^GSPC)

---

## Missing Data

| Variable | Missing | Notes |
|----------|---------|-------|
| `stock_return` | ~50% | Non-trading days (weekends, holidays) |
| `abnormal_return` | ~50% | Same as stock_return |
| `ravenpack_event_count` | 0% | Filled with 0 if no events |
| `geo_hhi` | <1% | Posts without geo data |
"""

    # Save
    with open(OUTPUT_DIR / 'VARIABLE_DEFINITIONS.md', 'w') as f:
        f.write(definitions)

    print(f"Saved: {OUTPUT_DIR / 'VARIABLE_DEFINITIONS.md'}")
    print()


# =============================================================================
# TASK 16: FILE INVENTORY
# =============================================================================

def task16_file_inventory():
    """Create complete file inventory."""
    print("=" * 70)
    print("TASK 16: FINAL FILE INVENTORY")
    print("=" * 70)
    print()

    # Get all files in processed directory
    files = []
    for f in OUTPUT_DIR.iterdir():
        if f.is_file() and not f.name.startswith('.'):
            # Get file info
            stat = f.stat()
            size = stat.st_size
            mtime = datetime.fromtimestamp(stat.st_mtime)

            # Get row count for data files
            rows = None
            if f.suffix == '.csv':
                try:
                    df = pd.read_csv(f, nrows=0)
                    rows = sum(1 for _ in open(f)) - 1  # Exclude header
                except:
                    pass
            elif f.suffix == '.parquet':
                try:
                    df = pd.read_parquet(f)
                    rows = len(df)
                except:
                    pass

            files.append({
                'filename': f.name,
                'size_kb': size / 1024,
                'rows': rows,
                'modified': mtime.strftime('%Y-%m-%d %H:%M'),
                'type': f.suffix[1:] if f.suffix else 'other'
            })

    files_df = pd.DataFrame(files)
    files_df = files_df.sort_values('filename')

    # Create markdown
    inventory = """# File Inventory

**Directory:** `data/processed/`
**Generated:** {date}
**Total Files:** {n_files}

---

## Data Files

| Filename | Type | Size (KB) | Rows | Modified |
|----------|------|-----------|------|----------|
""".format(date=datetime.now().strftime('%Y-%m-%d'), n_files=len(files_df))

    for _, row in files_df.iterrows():
        rows_str = f"{row['rows']:,}" if pd.notna(row['rows']) else "-"
        inventory += f"| {row['filename']} | {row['type']} | {row['size_kb']:.1f} | {rows_str} | {row['modified']} |\n"

    inventory += """
---

## File Descriptions

### Core Data Layers

| File | Description | Created By |
|------|-------------|------------|
| `layer1_clean_posts.parquet` | Deduplicated posts (262k) | `deduplicate.py` |
| `layer2_brand_day_panel.parquet` | Brand-day panel with all features | `aggregate_brand_day.py` + enrichments |
| `returns_brand_day.parquet` | Stock returns by brand-day | `link_returns.py` |

### Event Study

| File | Description | Created By |
|------|-------------|------------|
| `event_study_cars.csv/parquet` | CAR calculations for all events | `build_event_study.py` |
| `sp500_daily_returns.csv` | S&P 500 market returns | `build_event_study.py` |
| `spy_refinitiv.csv` | SPY ETF from Refinitiv | `refinitiv_utils.py` |

### Robustness Analysis

| File | Description | Created By |
|------|-------------|------------|
| `event_study_diagnostics.csv` | 5-day window diagnostics | `robustness_analysis.py` |
| `subsample_analysis.csv` | CAR by subsamples | `robustness_analysis.py` |
| `threshold_robustness.csv` | Different threshold specs | `robustness_analysis.py` |
| `ROBUSTNESS_SUMMARY.md` | Robustness findings | `robustness_analysis.py` |

### Extended Analysis

| File | Description | Created By |
|------|-------------|------------|
| `starbucks_deep_dive.csv` | All Starbucks events | `extended_analysis.py` |
| `starbucks_timeline.png` | Visualization | `extended_analysis.py` |
| `panel_regression_results.csv` | Continuous regression | `extended_analysis.py` |
| `sustained_vs_spike.csv` | Duration analysis | `extended_analysis.py` |
| `alternative_outcomes.csv` | Volatility analysis | `extended_analysis.py` |
| `platform_effects.csv` | Platform breakdown | `extended_analysis.py` |
| `sentiment_interaction.csv` | Sentiment tests | `extended_analysis.py` |
| `geographic_effects.csv` | Geographic tests | `extended_analysis.py` |
| `EXTENDED_ANALYSIS.md` | Extended findings | `extended_analysis.py` |

### Documentation

| File | Description |
|------|-------------|
| `LAYER1_CLEAN_POSTS.md` | Layer 1 documentation |
| `LAYER2_BRAND_DAY_PANEL.md` | Layer 2 documentation |
| `LAYER3_EVENT_FLAGS.md` | Layer 3 documentation |
| `LAYER4_RETURNS.md` | Returns documentation |
| `NEWS_COVERAGE_FINDING.md` | Key finding: news ignores boycotts |
| `EVENT_STUDY_RESULTS.md` | Event study findings |
| `VARIABLE_DEFINITIONS.md` | Variable dictionary |

### Quality Assurance

| File | Description |
|------|-------------|
| `summary_statistics.csv` | Summary stats for paper |
| `correlation_matrix.csv` | Variable correlations |
| `starbucks_confound_check.csv` | Confound analysis |
| `deduplication_stats.csv` | Deduplication metrics |
| `classifier_validation_sample.csv` | Classifier validation |

---

## Archive (Do Not Use)

| Directory | Notes |
|-----------|-------|
| `ARCHIVE_INVALID/` | Deprecated files from earlier pipeline versions |

---

## Reproduction

To reproduce all processed files from raw data:

```bash
cd /Volumes/Jules\\ Hardrive/active_projects/boycott-risk-attention
source .venv/bin/activate

# Core pipeline
python src/etl/deduplicate.py
python src/etl/aggregate_brand_day.py
python src/etl/classify_boycott.py
python src/etl/link_ravenpack.py
python src/etl/link_returns.py

# Event study
python src/etl/build_event_study.py

# Analysis
python scripts/robustness_analysis.py
python scripts/extended_analysis.py
python scripts/final_cleanup.py
```
"""

    # Save
    with open(OUTPUT_DIR / 'FILE_INVENTORY.md', 'w') as f:
        f.write(inventory)

    print(f"Files in data/processed/: {len(files_df)}")
    print()
    print(files_df[['filename', 'type', 'size_kb', 'rows']].to_string(index=False))
    print()
    print(f"Saved: {OUTPUT_DIR / 'FILE_INVENTORY.md'}")
    print()


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Run all cleanup tasks."""
    print()
    print("=" * 70)
    print("FINAL CLEANUP TASKS")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Task 13: Starbucks confound check
    task13_starbucks_confounds()

    # Task 14: Summary statistics
    task14_summary_statistics()

    # Task 15: Variable definitions
    task15_variable_definitions()

    # Task 16: File inventory
    task16_file_inventory()

    print("=" * 70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()


if __name__ == '__main__':
    main()
