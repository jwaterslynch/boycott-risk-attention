# Boycott Events Definition

## Overview

The `boycott_events_all_brands` table formalizes boycott "events" (spikes) across all brands using a quantile-based detection method.

## Event Detection Logic

For each brand, we:

1. **Filter weeks**: Only consider weeks with `mentions >= 50` (configurable via `min_mentions`)

2. **Compute brand-specific thresholds**:
   - `q_boycott_cnt`: 90th percentile of `boycott_mentions` for that brand
   - `q_boycott_share`: 90th percentile of `boycott_share` (boycott_mentions / mentions) for that brand

3. **Label event weeks**: A week is flagged as a boycott event if **either**:
   - `boycott_mentions >= q_boycott_cnt` (high absolute count), OR
   - `boycott_share >= q_boycott_share` (high relative share)

## Output Schema

Each row represents a brand-week with:

### Core Metrics
- `year`, `brand`, `week_start`
- `mentions`: Total mentions that week
- `boycott_mentions`: Count of boycott-flagged mentions
- `boycott_share`: Ratio of boycott_mentions / mentions
- `pos_share`, `neg_share`: Sentiment shares

### Platform Mix
- `n_x`, `n_reddit`, `n_tumblr`, `n_news`, `n_youtube`, `n_tiktok`, `n_forum`, `n_blog`, `n_linkedin`

### Event Detection
- `q_boycott_cnt`: Brand-specific threshold for boycott count
- `q_boycott_share`: Brand-specific threshold for boycott share
- `high_boycott_count`: Boolean - exceeds count threshold
- `high_boycott_share`: Boolean - exceeds share threshold
- `is_boycott_event`: Boolean - flagged as event (high_count OR high_share)

## Current Results

From the latest run:
- **Total weeks analyzed**: 707
- **Boycott events detected**: 107 (15.1%)

**Events by brand:**
- Chipotle: 38 events
- Deliveroo: 17 events
- Krispy Kreme: 2 events
- Starbucks: 24 events
- Wendy's: 26 events

## Usage

### Generate the events table:

```bash
cd /Users/julianwaterslynch/Code/boycott-risk-attention
source .venv/bin/activate
python scripts/build_boycott_events_all_brands.py
```

### Filter to events only:

```python
import pandas as pd

df = pd.read_parquet('data/processed/boycott_events_all_brands.parquet')
events = df[df['is_boycott_event']]

# Get Starbucks events
starbucks_events = events[events['brand'] == 'starbucks']
```

### Customize thresholds:

Edit `scripts/build_boycott_events_all_brands.py`:
- `min_mentions`: Minimum mentions to consider (default: 50)
- `quantile`: Percentile threshold (default: 0.9 = 90th percentile)

## Next Steps

1. **Link to RavenPack**: Match event weeks to RavenPack boycott/activism news events
2. **Link to Refinitiv**: Pull price/volatility data for event windows
3. **Event study**: Use `is_boycott_event = TRUE` as treatment indicator
4. **Refine definition**: Adjust thresholds based on validation with known boycott campaigns

## Files

- `data/processed/boycott_events_all_brands.parquet` - Full panel (Parquet)
- `data/processed/boycott_events_all_brands.csv` - Full panel (CSV)
- `src/boycott_risk/features/event_definitions.py` - Source code
- `scripts/build_boycott_events_all_brands.py` - CLI script

