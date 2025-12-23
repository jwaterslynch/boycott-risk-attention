# Refinitiv Integration Guide

## Overview

This guide explains how to integrate Refinitiv/Eikon price data into the boycott-risk-attention project for event studies.

## Setup

### 1. Install Dependencies

```bash
pip install eikon
```

**Note:** Refinitiv Workspace desktop app must be open and authenticated.

### 2. API Key

The Refinitiv app key is stored in `.env`:
```
REFINITIV_APP_KEY=703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff
```

## Pipeline

### Step 1: Fetch Prices

```bash
cd /Volumes/Jules\ Hardrive/active_projects/boycott-risk-attention
source .venv/bin/activate
python scripts/fetch_refinitiv_prices.py
```

This will:
- Load RICs from `config/dim_brand_company.csv`
- Fetch daily prices for each brand (2019-01-01 to today)
- Compute daily returns (log and simple)
- Save to `data/processed/returns_brand_day.parquet`

**Expected RICs:**
- Chipotle: `CMG.N`
- Starbucks: `SBUX.OQ`
- Wendy's: `WEN.OQ`
- Krispy Kreme: `DNUT.OQ`
- Deliveroo: `ROO.L`

### Step 2: Build Event Study Data

```bash
python scripts/build_event_study_data.py
```

This will:
- Load the combined boycott + news panel
- Define event dates for each boycott event (first trading day of event week)
- Build event windows ([-5, +5] trading days around each event)
- Compute Cumulative Abnormal Returns (CAR)
- Save to:
  - `data/processed/event_list.parquet` - Event dates and metadata
  - `data/processed/event_windows.parquet` - Daily returns in event windows
  - `data/processed/car.parquet` - CAR per event

## Output Files

### `returns_brand_day.parquet`
- **Columns:** `brand`, `date`, `ric`, `close`, `ret`, `ret_simple`
- **Frequency:** Daily (trading days only)
- **Coverage:** 2019-01-01 to today

### `event_list.parquet`
- **Columns:** `brand`, `week_start`, `event_date`, `boycott_mentions`, `boycott_share`, `neg_share`, `news_backed`, `rp_events`
- **Rows:** One per boycott event (107 events)

### `event_windows.parquet`
- **Columns:** All from `event_list` plus `window_date`, `days_from_event`, `ret`, `ret_simple`, `close`
- **Rows:** Multiple per event (11 days × 107 events = ~1,177 rows)

### `car.parquet`
- **Columns:** Event metadata plus `car` (log return CAR), `car_simple` (simple return CAR)
- **Rows:** One per event (107 events)

## Usage Example

```python
import pandas as pd
from pathlib import Path

# Load CAR data
car = pd.read_parquet("data/processed/car.parquet")

# Compare news-backed vs social-only
print(car.groupby("news_backed")["car"].describe())

# Starbucks events
starbucks = car[car["brand"] == "starbucks"]
print(starbucks.sort_values("car"))
```

## Troubleshooting

### "eikon package not installed"
```bash
pip install eikon
```

### "Refinitiv Workspace not authenticated"
- Open Refinitiv Workspace desktop app
- Ensure you're logged in
- The API uses your desktop session

### "Empty response for RIC"
- Check that the RIC is correct in `dim_brand_company.csv`
- Verify the RIC format (e.g., `.N` for NYSE, `.OQ` for NASDAQ, `.L` for LSE)
- Some RICs may not have data for the requested date range

### Rate Limiting
The script includes a 0.2 second sleep between API calls. If you hit rate limits, increase the `sleep` parameter in `build_daily_returns_panel()`.

## Next Steps

After fetching prices and building event windows:

1. **Analyze CAR patterns:**
   - Compare news-backed vs social-only events
   - Brand-specific patterns
   - Time-series trends

2. **Run regressions:**
   - CAR on boycott intensity (mentions, share)
   - CAR on news-backed indicator
   - Brand fixed effects
   - Market controls

3. **Volatility analysis:**
   - Compute realized volatility in event windows
   - Compare pre-event vs post-event volatility
   - News-backed vs social-only volatility changes

