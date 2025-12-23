# RavenPack Integration

## Overview

RavenPack integration is now set up in the repo. The system is designed to:
1. Fetch events from RavenPack API (via `api_client.py`)
2. Build weekly event panels per brand (via `events.py`)
3. Join with Brandwatch boycott events for "news-backed vs social-only" analysis

## Current Status

### ✅ Implemented

1. **RavenPack API Client** (`src/boycott_risk/ravenpack/api_client.py`)
   - `RavenPackClient` class with authentication
   - `fetch_events()` method (placeholder - adjust to your actual RP API)
   - Loads API key from `.env` via `get_secrets()`

2. **Dim Brand Company Loader** (`src/boycott_risk/features/merge_panels.py`)
   - `load_dim_brand_company()` function
   - Looks for `config/dim_brand_company.csv` (copied from Brandwatch folder)
   - Supports `rp_entity_id` column for joining to RavenPack entities

3. **Weekly Events Builder** (`src/boycott_risk/ravenpack/events.py`)
   - `build_rp_weekly_events()` - Builds brand-week panel from `silver.rp_events`
   - `save_rp_weekly_events()` - Convenience wrapper to save outputs
   - Filters by `min_relevance` and `min_novelty` (default: 80)

4. **CLI Script** (`scripts/build_ravenpack_weekly_events.py`)
   - Executable script to generate weekly events panel

### ⚠️ Next Steps Required

1. **Populate `rp_entity_id` in `config/dim_brand_company.csv`**
   - Currently all `rp_entity_id` values are empty
   - You need to add RavenPack entity IDs for each brand:
     - chipotle
     - starbucks
     - wendy
     - krispy kreme
     - deliveroo

2. **Create `silver.rp_events` table in DuckDB**
   - The events builder expects a table with schema:
     ```sql
     CREATE TABLE silver.rp_events (
       ts TIMESTAMP,
       rp_entity_id TEXT,
       relevance INTEGER,
       novelty INTEGER,
       sentiment DOUBLE,
       topic TEXT,  -- optional
       event_type TEXT  -- optional
     );
     ```
   - You can either:
     - Load from existing RavenPack exports/JSON
     - Use the API client to fetch and write events
     - Reuse your existing event-study pipeline

3. **Adjust API Client to Match Your RavenPack Endpoint**
   - The `fetch_events()` method in `api_client.py` is a placeholder
   - Update the endpoint path (`/events`) and response structure to match your actual RP API

## Usage

### Once `silver.rp_events` exists:

```bash
cd /Users/julianwaterslynch/Code/boycott-risk-attention
source .venv/bin/activate
python scripts/build_ravenpack_weekly_events.py
```

This will create:
- `data/processed/ravenpack_weekly_events.parquet`
- `data/processed/ravenpack_weekly_events.csv`

### Join with Boycott Events:

```python
import pandas as pd

# Load both panels
boycott_events = pd.read_parquet('data/processed/boycott_events_all_brands.parquet')
rp_events = pd.read_parquet('data/processed/ravenpack_weekly_events.parquet')

# Merge on brand and week_start
merged = boycott_events.merge(
    rp_events,
    on=['brand', 'week_start'],
    how='left'
)

# Now you can compare:
# - is_boycott_event = TRUE with rp_events > 0 (news-backed)
# - is_boycott_event = TRUE with rp_events = 0 (social-only)
```

## Files

- `src/boycott_risk/ravenpack/api_client.py` - API client
- `src/boycott_risk/ravenpack/events.py` - Events processing
- `src/boycott_risk/features/merge_panels.py` - Dim mapping loader
- `scripts/build_ravenpack_weekly_events.py` - CLI script
- `config/dim_brand_company.csv` - Brand mapping (needs rp_entity_id values)

## API Key

The RavenPack API key is stored in `.env`:
```
RP_API_KEY="zfXa131A1bRJpL62syEQHv"
```

Loaded automatically via `boycott_risk.config.get_secrets()`.

