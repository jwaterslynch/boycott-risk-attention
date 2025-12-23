# Boycott-Risk-Attention Project Status

**Last Updated:** 2025-01-XX  
**Repository:** `/Volumes/Jules Hardrive/active_projects/boycott-risk-attention`

---

## ✅ Completed Components

### 1. Data Infrastructure

**Brandwatch Database:**
- ✅ DuckDB at `/Volumes/Jules Hardrive/data/brandwatch/brandwatch.duckdb`
- ✅ `silver.brandwatch_mentions` - Row-level mentions with boycott flags
- ✅ `gold.weekly_panel` - Brand-week aggregates (931 weeks)
- ✅ `silver.rp_events` - RavenPack events (16,456 events)

**Dimension Tables:**
- ✅ `config/dim_brand_company.csv` - Brand → Company mapping with RICs and RP entity IDs

### 2. Brandwatch Integration

**Modules:**
- ✅ `src/boycott_risk/brandwatch/connect.py` - Database connection
- ✅ `src/boycott_risk/brandwatch/boycott_panel.py` - Panel builders

**Scripts:**
- ✅ `scripts/test_brandwatch_connection.py` - Connection test
- ✅ `scripts/run_boycott_eda.py` - Boycott summaries
- ✅ `scripts/plot_boycott_timeseries.py` - Time series plots
- ✅ `scripts/starbucks_mena_report.py` - Starbucks MENA analysis

**Outputs:**
- ✅ `data/processed/boycott_events_all_brands.parquet` - 107 boycott events
- ✅ `data/processed/starbucks_boycott_global_vs_mena.parquet` - Starbucks regional analysis

### 3. RavenPack Integration

**Modules:**
- ✅ `src/boycott_risk/ravenpack/api_client.py` - API wrapper
- ✅ `src/boycott_risk/ravenpack/events.py` - Weekly event aggregator

**Scripts:**
- ✅ `scripts/load_ravenpack_events_from_csv.py` - CSV loader
- ✅ `scripts/build_ravenpack_weekly_events.py` - Weekly panel builder
- ✅ `scripts/export_ravenpack_events_api.py` - API export helper

**Outputs:**
- ✅ `data/processed/ravenpack_weekly_events.parquet` - 728 brand-weeks with RP events
- ✅ 7,564 RP events aggregated (Starbucks: 3,546, Chipotle: 2,437, Wendy's: 1,022)

### 4. Combined Panel

**Modules:**
- ✅ `src/boycott_risk/features/combined_panel.py` - Panel merger
- ✅ `src/boycott_risk/features/event_definitions.py` - Boycott event detection

**Scripts:**
- ✅ `scripts/build_combined_boycott_news_panel.py` - Combined panel builder
- ✅ `scripts/analyze_combined_panel.py` - Descriptive analysis

**Outputs:**
- ✅ `data/processed/combined_boycott_news_panel.parquet` - 707 brand-weeks
- ✅ 107 boycott events: 62 news-backed (58%), 45 social-only (42%)

### 5. Refinitiv Integration (Ready, Not Yet Executed)

**Modules:**
- ✅ `src/boycott_risk/refinitiv/api_client.py` - Eikon API wrapper
- ✅ `src/boycott_risk/refinitiv/prices.py` - Returns panel builder
- ✅ `src/boycott_risk/models/event_study.py` - Event window and CAR builders

**Scripts:**
- ✅ `scripts/fetch_refinitiv_prices.py` - Price fetcher (ready to run)
- ✅ `scripts/build_event_study_data.py` - Event study builder (ready to run)

**Prerequisites:**
- ⏳ Refinitiv Workspace desktop app must be open
- ⏳ `eikon` package installed: `pip install eikon`
- ⏳ API key in `.env`: `REFINITIV_APP_KEY=703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff`

---

## 📊 Key Findings

### Boycott Events by Brand

| Brand | Total Events | News-Backed | Social-Only | News-Backed % |
|-------|--------------|-------------|-------------|---------------|
| Starbucks | 24 | 19 | 5 | 79.2% |
| Chipotle | 38 | 32 | 6 | 84.2% |
| Wendy's | 26 | 11 | 15 | 42.3% |
| Deliveroo | 17 | 0 | 17 | 0% |
| Krispy Kreme | 2 | 0 | 2 | 0% |
| **Total** | **107** | **62** | **45** | **57.9%** |

### Intensity Differences

**News-Backed Events:**
- Mean boycott_mentions: **260.9**
- Mean boycott_share: **10.7%**
- Mean neg_share: **37.7%**

**Social-Only Events:**
- Mean boycott_mentions: **116.8**
- Mean boycott_share: **16.0%** (higher!)
- Mean neg_share: **28.9%**

### Top Events

1. **Starbucks (2023-10-30):** 5,787 mentions, 83% share, news-backed (Gaza boycott)
2. **Starbucks (2023-12-04):** 1,588 mentions, 47.8% share, news-backed
3. **Starbucks (2020-06-08):** 1,390 mentions, 24.1% share, news-backed (unionization)
4. **Wendy's (2020-10-05):** 1,022 mentions, 54.3% share, social-only

---

## 🚀 Next Steps

### Immediate (Before Meeting with Jan)

1. ✅ **Run descriptive analysis** - DONE
   ```bash
   python scripts/analyze_combined_panel.py
   ```

2. ⏳ **Review top events** - Check if they align with known boycott campaigns

3. ⏳ **Prepare talking points** - See `COMBINED_PANEL_ANALYSIS.md`

### Short-Term (After Meeting)

1. **Fetch Refinitiv prices:**
   ```bash
   python scripts/fetch_refinitiv_prices.py
   ```

2. **Build event study data:**
   ```bash
   python scripts/build_event_study_data.py
   ```

3. **Analyze CAR patterns:**
   - Create `scripts/analyze_car.py`
   - Compare news-backed vs social-only
   - Brand-specific patterns

### Medium-Term (Paper Development)

1. **Regression analysis:**
   - CAR on boycott intensity
   - CAR on news-backed indicator
   - Brand and year fixed effects

2. **Volatility analysis:**
   - Pre-event vs post-event volatility
   - News-backed vs social-only volatility changes

3. **Robustness checks:**
   - Alternative event date definitions
   - Different event window lengths
   - Excluding outliers

---

## 📁 File Structure

```
boycott-risk-attention/
├── config/
│   ├── dim_brand_company.csv          # Brand → RIC → RP entity mapping
│   └── paths.yaml                     # Data paths
├── data/
│   ├── raw/
│   │   └── ravenpack/
│   │       └── events_5brands_2019_2024.csv
│   └── processed/
│       ├── boycott_events_all_brands.parquet
│       ├── ravenpack_weekly_events.parquet
│       ├── combined_boycott_news_panel.parquet
│       └── [returns_brand_day.parquet]      # After Refinitiv fetch
│       └── [event_list.parquet]              # After event study build
│       └── [event_windows.parquet]           # After event study build
│       └── [car.parquet]                      # After event study build
├── src/
│   └── boycott_risk/
│       ├── brandwatch/                # ✅ Complete
│       ├── ravenpack/                 # ✅ Complete
│       ├── refinitiv/                 # ✅ Ready (not executed)
│       ├── features/                  # ✅ Complete
│       └── models/                    # ✅ Ready (not executed)
└── scripts/
    ├── analyze_combined_panel.py      # ✅ Descriptive stats
    ├── fetch_refinitiv_prices.py     # ✅ Ready to run
    └── build_event_study_data.py      # ✅ Ready to run
```

---

## 🔧 Configuration

### Environment Variables (`.env`)

```bash
RP_API_KEY=zfXa131A1bRJpL62syEQHv
REFINITIV_APP_KEY=703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff
```

### Data Paths (`config/paths.yaml`)

```yaml
brandwatch:
  duckdb_path: "/Volumes/Jules Hardrive/data/brandwatch/brandwatch.duckdb"
ravenpack:
  raw_dir: "/Volumes/Jules Hardrive/data/ravenpack"
refinitiv:
  raw_dir: "/Volumes/Jules Hardrive/data/refinitiv"
```

---

## 📚 Documentation

- `COMBINED_PANEL_ANALYSIS.md` - Analysis summary and meeting talking points
- `REFINITIV_INTEGRATION.md` - Refinitiv setup and usage guide
- `NEXT_STEPS.md` - Detailed next steps and analysis ideas
- `RAVENPACK_INTEGRATION.md` - RavenPack integration details
- `BOYCOTT_EVENTS_README.md` - Boycott event detection logic

---

## ✅ Checklist for Meeting with Jan

- [x] Combined panel built and analyzed
- [x] Top boycott events identified
- [x] News-backed vs social-only breakdown
- [x] Brand-specific patterns documented
- [ ] Review sample boycott posts for quality check
- [ ] Prepare questions about specific episodes
- [ ] Discuss additional brands/queries

---

## 🎯 Project Goals

1. ✅ **Build integrated panel** - Brandwatch + RavenPack + (Refinitiv ready)
2. ⏳ **Event study** - CAR and volatility around boycott events
3. ⏳ **Regression analysis** - News-backed vs social-only effects
4. ⏳ **Paper draft** - Methodology and results

**Status:** Core infrastructure complete. Ready for price data and event studies.

