# RavenPack Loading Guide

## Overview

This guide walks through loading RavenPack events into the boycott-risk-attention pipeline.

## Step 1: Fill in rp_entity_id

Edit `config/dim_brand_company.csv` and add RavenPack entity IDs for each brand:

- Chipotle Mexican Grill
- Starbucks
- Wendy's
- Krispy Kreme
- Deliveroo

Look up entity IDs via RavenPack UI or API, then update the `rp_entity_id` column.

## Step 2: Export RavenPack Events

**Important:** You need an **events** CSV, not a source metadata CSV.

- ✅ **Events CSV**: Contains news/event items with TIMESTAMP_UTC, RP_ENTITY_ID, ENTITY_RELEVANCE, etc.
- ❌ **Source metadata CSV**: Contains source properties (COUNTRY_CODE, LANGUAGE, SOURCE_RANK, etc.) - this is NOT what you need

Export **events** from RavenPack Edge for your 5 entities (2019-2024) with these fields:

### Required Fields:
- **TIMESTAMP_UTC** → timestamp (UTC)
- **RP_ENTITY_ID** → entity identifier
- **ENTITY_RELEVANCE** → relevance score (0-100)
- **EVENT_SIMILARITY_DAYS** → used to derive novelty
- **EVENT_SENTIMENT** → sentiment score

### Recommended Additional Fields:
- **EVENT_RELEVANCE** → event-level relevance (0-100) for future filtering
- **CATEGORY** → event category for analysis

### Quality Filters (apply during export if possible):
- **ENTITY_RELEVANCE ≥ 90**
- **EVENT_RELEVANCE ≥ 70**
- **Premium providers**: RP_PROVIDER_ID IN ("AN","BZG","DJ","DJTP","EDGAR","FLY","FXS","FSTR","MT","RP")
- **Source rank**: SOURCE_RANK ≤ 3 (if using source list)

Save the CSV as:
```
data/raw/ravenpack/events_5brands_2019_2024.csv
```

## Step 3: Load Events into DuckDB

Run the loader script:

```bash
cd /Users/julianwaterslynch/Code/boycott-risk-attention
source .venv/bin/activate
python scripts/load_ravenpack_events_from_csv.py
```

This will:
- Create `silver.rp_events` table in `brandwatch.duckdb`
- Map RavenPack Edge fields to our schema
- Convert `EVENT_SIMILARITY_DAYS` to novelty score (100 - days, capped at 100)
- Print statistics (row count, date range, etc.)

## Step 4: Build Weekly RavenPack Panel

```bash
python scripts/build_ravenpack_weekly_events.py
```

This creates:
- `data/processed/ravenpack_weekly_events.parquet`
- `data/processed/ravenpack_weekly_events.csv`

With columns:
- `brand`, `week_start`, `rp_events`, `avg_rp_sentiment`

**Default filters**: ENTITY_RELEVANCE ≥ 80, novelty ≥ 80

To use stricter filters (e.g., ENTITY_RELEVANCE ≥ 90, EVENT_RELEVANCE ≥ 70), edit the script or add CLI arguments.

## Step 5: Build Combined Panel

```bash
python scripts/build_combined_boycott_news_panel.py
```

This creates:
- `data/processed/combined_boycott_news_panel.parquet`
- `data/processed/combined_boycott_news_panel.csv`

The combined panel includes:
- All columns from `boycott_events_all_brands`
- `rp_events` (count of RP events that week)
- `avg_rp_sentiment` (average sentiment of RP events)

## Panel Structure

The combined panel enables:

1. **News-backed vs Social-only Events**:
   - `is_boycott_event = TRUE` AND `rp_events > 0` → news-backed
   - `is_boycott_event = TRUE` AND `rp_events = 0` → social-only

2. **Event Classification**:
   ```python
   import pandas as pd
   df = pd.read_parquet('data/processed/combined_boycott_news_panel.parquet')
   
   events = df[df['is_boycott_event']]
   news_backed = events[events['rp_events'] > 0]
   social_only = events[events['rp_events'] == 0]
   ```

3. **Ready for Analysis**:
   - Event study windows
   - Regression models
   - Comparison of news-backed vs social-only boycott impacts

## Notes

- **Timezones**: All timestamps treated as UTC
- **Aggregation**: Events aggregated at `rp_entity_id × week_start` level to handle duplicates
- **Missing Data**: Weeks without RP events have `rp_events = 0` and `avg_rp_sentiment = NaN`
- **Future Filters**: The loader and weekly builder are designed to easily add provider/source rank filters later

## Troubleshooting

### "RP_ENTITY_ID not found in CSV"
- Check that your CSV has the correct column names (case-sensitive)
- The loader tries multiple variations: `RP_ENTITY_ID`, `rp_entity_id`, `entity_id`

### "No brands with rp_entity_id found"
- Make sure `config/dim_brand_company.csv` has `rp_entity_id` values filled in
- Check that the entity IDs match what's in your RavenPack export

### "silver.rp_events table not found"
- Run `scripts/load_ravenpack_events_from_csv.py` first
- Check that the CSV file exists at `data/raw/ravenpack/events_5brands_2019_2024.csv`

