# Next Round Complete: Analysis Infrastructure

## ✅ All Scripts Created

### A) Theme and Ideology Analysis

1. **`scripts/analyze_boycott_themes.py`**
   - Computes summaries by theme, ideology, and trigger type
   - Cross-tabs: theme × brand, ideology × brand
   - Outputs: `boycott_theme_summary.csv`, `boycott_ideology_summary.csv`, `boycott_trigger_summary.csv`

2. **`scripts/plot_boycott_themes.py`**
   - Barplots: Events by theme, Events by ideology
   - Stacked bars: Theme by brand, Ideology by brand
   - Outputs: PNG files in `data/processed/figures/`

### B) Top Boycotts Explorer

3. **`scripts/explore_top_boycotts.py`**
   - Ranks events by:
     - Boycott mentions
     - Boycott share
     - Negative sentiment
     - News coverage (RP events)
     - Highest CAR
     - Lowest CAR
   - Outputs: `top_boycotts_overview.csv`

### C) Event Vignettes

4. **`scripts/build_event_vignettes.py`**
   - For each coded event, extracts:
     - Top 5 text examples
     - Theme, ideology, trigger
     - Intensity metrics
     - Price impact (CAR)
   - Outputs: `EVENT_VIGNETTES.md` (readable casebook)

### D) Robustness Checks

5. **`scripts/robustness_checks.py`**
   - CAR with ±3 day window (vs ±5)
   - CAR with simple returns (vs log)
   - Exclude events with <10 boycott mentions
   - Comparison plots
   - Outputs: `robustness_results.csv`, `robustness_plots.png`

### E) Documentation

6. **`ANALYSIS_PLAN.md`**
   - Complete analysis plan
   - Research questions
   - Statistical tests planned
   - Timeline

7. **`EVENT_CASEBOOK.md`**
   - Guide to using event vignettes
   - Top events by category
   - Patterns to look for

## How to Use

### Step 1: Code Text Samples (Manual)

1. Open `data/processed/boycott_text_coding_template.csv` in Excel/Numbers
2. Fill in coding columns:
   - `theme_primary` (required)
   - `ideology` (required)
   - `trigger_type` (required)
   - `theme_secondary` (optional)
   - `notes` (optional)
3. Save the CSV

### Step 2: Aggregate Coding

```bash
python scripts/aggregate_boycott_coding.py
```

This creates `boycott_events_coded.parquet` with theme/ideology aggregates.

### Step 3: Run Analysis Scripts

```bash
# Theme/ideology summaries
python scripts/analyze_boycott_themes.py

# Visualizations
python scripts/plot_boycott_themes.py

# Top events explorer
python scripts/explore_top_boycotts.py

# Event vignettes
python scripts/build_event_vignettes.py

# Robustness checks
python scripts/robustness_checks.py
```

## Expected Outputs

### Data Files
- `boycott_theme_summary.csv` - Theme statistics
- `boycott_ideology_summary.csv` - Ideology statistics
- `boycott_trigger_summary.csv` - Trigger type statistics
- `boycott_theme_brand_crosstab.csv` - Theme × Brand cross-tab
- `boycott_ideology_brand_crosstab.csv` - Ideology × Brand cross-tab
- `top_boycotts_overview.csv` - Top events by various metrics
- `robustness_results.csv` - Robustness check results

### Visualizations
- `boycott_events_by_theme.png`
- `boycott_events_by_ideology.png`
- `boycott_theme_by_brand.png`
- `boycott_ideology_by_brand.png`
- `robustness_plots.png`

### Documentation
- `EVENT_VIGNETTES.md` - Qualitative casebook
- `ANALYSIS_PLAN.md` - Analysis plan
- `EVENT_CASEBOOK.md` - Casebook guide

## Current Status

✅ **Infrastructure Complete:**
- All scripts created and executable
- Documentation written
- Ready for coding phase

⏳ **Next: Manual Coding**
- Code text samples in `boycott_text_coding_template.csv`
- Then run aggregation and analysis scripts

## Research Questions Enabled

1. **Do different themes have different price impacts?**
   - Use `analyze_boycott_themes.py` to compare CAR by theme

2. **Do ideological boycotts behave differently?**
   - Use `analyze_boycott_themes.py` to compare CAR by ideology

3. **Are "non-political" boycotts more impactful?**
   - Use `explore_top_boycotts.py` to identify non-political events

4. **What are the top boycott cases?**
   - Use `explore_top_boycotts.py` and `EVENT_VIGNETTES.md`

5. **Are results robust?**
   - Use `robustness_checks.py` to verify findings

## Notes

- Scripts will work even if coding is incomplete (they filter to coded events only)
- Start with a subset of samples if 2,934 is too many to code
- Focus on high-intensity events first (top 20-30 events)
- Use `EVENT_VIGNETTES.md` to review cases qualitatively

