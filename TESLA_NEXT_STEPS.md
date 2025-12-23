# Tesla Integration - Next Steps

## ✅ Completed

1. **Created `tesla_event_study.py`** - Tesla-specific event study script
2. **Created `check_tesla_setup.py`** - Verification script
3. **Updated `export_ravenpack_events_api.py`** - Now reads entity IDs dynamically from `dim_brand_company.csv`
4. **Created `update_tesla_entity_id.py`** - Helper script to update Tesla's entity ID once found
5. **Tesla added to `dim_brand_company.csv`** - Has RIC `TSLA.O`, entity ID is "TBD"

## 🔄 Next Steps (In Order)

### Step 1: Get Tesla's RavenPack Entity ID

**Option A: Manual Lookup (Recommended)**
1. Log into RavenPack Edge web interface
2. Search for "Tesla" or ticker "TSLA"
3. Copy the 6-character entity ID (format: `A1B2C3`)

**Option B: Use Helper Script**
```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python scripts/update_tesla_entity_id.py <entity_id>
```

Or run interactively:
```bash
python scripts/update_tesla_entity_id.py
```

### Step 2: Fetch Tesla Returns

**Prerequisites:**
- Install `eikon` package: `pip install eikon`
- Set `REFINITIV_APP_KEY` or `EIKON_APP_KEY` in `.env`

**Run:**
```bash
python scripts/fetch_refinitiv_prices.py
```

This will automatically include Tesla since it has RIC `TSLA.O` in the config.

### Step 3: Export RavenPack Events (Including Tesla)

Once Tesla has a valid `rp_entity_id` in `dim_brand_company.csv`:

```bash
python scripts/export_ravenpack_events_api.py
```

Tesla will be **automatically included** because the script now reads from the CSV dynamically.

### Step 4: Add Tesla Brandwatch Data

1. Create Brandwatch query for Tesla/Elon Musk with boycott lexicon
2. Export to: `data/raw/brandwatch/tesla_*.csv`
3. See `TESLA_INTEGRATION_GUIDE.md` for boycott lexicon details

### Step 5: Rebuild Pipeline

```bash
# Rebuild boycott events (includes Tesla if Brandwatch data exists)
python scripts/run_boycott_eda.py
python scripts/build_boycott_events_all_brands.py

# Rebuild combined panel
python scripts/build_combined_boycott_news_panel.py

# Rebuild event study data
python scripts/build_event_study_data.py
```

### Step 6: Run Tesla Event Study

```bash
python scripts/tesla_event_study.py
```

This will produce:
- `data/processed/tesla_ar_panel.parquet`
- `data/processed/tesla_car_by_event.csv`
- `data/processed/tesla_car_summary.csv`

## 📊 Current Status

Run `python check_tesla_setup.py` to see current status:

- ✅ Tesla in `dim_brand_company.csv` (RIC: `TSLA.O`, Entity ID: `TBD`)
- ✅ `tesla_event_study.py` script exists
- ❌ Tesla not in `returns_brand_day.csv` (needs eikon + app key)
- ❌ Tesla not in `event_list.csv` (needs entity ID + Brandwatch data + pipeline rebuild)

## 🎯 Quick Start

Once you have Tesla's RavenPack entity ID:

```bash
# 1. Update entity ID
python scripts/update_tesla_entity_id.py <entity_id>

# 2. Verify setup
python check_tesla_setup.py

# 3. Fetch returns (if eikon is set up)
python scripts/fetch_refinitiv_prices.py

# 4. Export RavenPack events (Tesla included automatically)
python scripts/export_ravenpack_events_api.py
```

Then proceed with Brandwatch data and pipeline rebuild.

