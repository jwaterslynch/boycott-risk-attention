# Tesla Integration Guide

This guide documents how to add Tesla as a "stress-test case" to the boycott-risk-attention project, following the rigorous approach outlined in the research plan.

## Overview

Tesla serves as a complementary case study that tests the robustness of our main findings:
- **High-visibility CEO** (Elon Musk) with personal brand politics
- **Heavy social media drama** and explicit boycott rhetoric
- **Concurrent fundamental changes** (sales, margins, competition)

If boycotts are ever going to matter for stock prices, this is where we'd expect to see it.

---

## Step 1: Brand Mapping ✅

**Status: COMPLETE**

Tesla has been added to `config/dim_brand_company.csv`:

```csv
tesla,Tesla Inc,TSLA,TSLA.O,US88160R1014, ,TBD
```

**Next Step:** Run the entity ID lookup script:

```bash
cd /Volumes/Jules\ Hardrive/active_projects/boycott-risk-attention
python scripts/lookup_tesla_entity_id.py
```

This will:
1. Query RavenPack Edge API for Tesla's `rp_entity_id`
2. Optionally update `dim_brand_company.csv` automatically

**Manual Alternative:** If the script doesn't work, you can:
- Look up Tesla in RavenPack Edge's entity search
- Or use the entity-mapping endpoint directly with ticker "TSLA"

---

## Step 2: Brandwatch Query Setup

### Brand Filters

Create a new Brandwatch query with:

**Brand terms:**
- `"Tesla"`, `"TSLA"`
- Optionally: `"Elon Musk"` co-occurring with Tesla/EV terms

### Boycott Lexicon

Add these boycott-related search terms:

**Direct boycott calls:**
- `"boycott tesla"`, `"#BoycottTesla"`, `"boycotting Tesla"`
- `"boycott Elon"`, `"#BoycottElonMusk"`
- `"never buying a Tesla"`, `"will not buy Tesla"`, `"refuse to buy Tesla"`
- `"stop buying Tesla"`, `"cancel Tesla order"`, `"cancel my Tesla"`

**Purchase refusal:**
- `"not buying Tesla"`, `"won't buy Tesla"`, `"refusing to buy Tesla"`
- `"switching from Tesla"`, `"ditching Tesla"`, `"leaving Tesla"`

**Negative sentiment + purchase intent:**
- `"done with Tesla"`, `"fed up with Tesla"`, `"tired of Tesla"`
- `"Elon Musk" + "not buying"`, `"Elon Musk" + "boycott"`

### Export Settings

- **Time period:** Match your existing brands (likely 2019-2024 or similar)
- **Export format:** CSV
- **Save location:** `data/raw/brandwatch/tesla_*.csv`

**Note:** You may want separate exports for:
- `tesla_brandwatch_mentions.csv` (all mentions)
- `tesla_boycott_mentions.csv` (filtered to boycott lexicon only)

Or export everything and let the ETL pipeline filter using the boycott classifier.

---

## Step 3: Extend Brandwatch ETL

The existing Brandwatch pipeline should automatically pick up Tesla once:
1. ✅ Tesla is in `dim_brand_company.csv` (DONE)
2. Brandwatch CSV files are placed in `data/raw/brandwatch/`
3. The ETL scripts recognize the brand name "tesla"

**Verify the pipeline:**
```bash
python scripts/run_boycott_eda.py
```

This should now include Tesla in the weekly panel.

---

## Step 4: RavenPack Integration

### Verify Entity Mapping

Once Tesla's `rp_entity_id` is set in `dim_brand_company.csv`, the existing RavenPack pipeline should automatically:
- Load Tesla events from your RavenPack exports
- Map them via `rp_entity_id`
- Aggregate to weekly level

**Check RavenPack data:**
- Ensure your RavenPack exports include Tesla (via entity filter or query)
- File location: `data/raw/ravenpack/events_5brands_2019_2024.csv` (or similar)

**Rebuild RavenPack weekly events:**
```bash
python scripts/build_ravenpack_weekly_events.py
```

This should now include Tesla in `ravenpack_weekly_events.parquet`.

---

## Step 5: Refinitiv Price Data

### Verify Ticker Mapping

Tesla's RIC is set as `TSLA.O` (NASDAQ). The existing Refinitiv pipeline should automatically:
- Fetch TSLA prices
- Map to brand "tesla" via `dim_brand_company.csv`

**Rebuild price panel:**
```bash
python scripts/fetch_refinitiv_prices.py
# Or the equivalent script that builds returns_brand_day.parquet
```

---

## Step 6: Rebuild Combined Panel

Once all data sources are updated:

```bash
# 1. Build boycott events (now includes Tesla)
python scripts/build_boycott_events_all_brands.py

# 2. Build combined panel (Brandwatch + RavenPack + Refinitiv)
python scripts/build_combined_boycott_news_panel.py

# 3. Build event study data
python scripts/build_event_study_data.py
```

**Verify Tesla appears:**
```python
import pandas as pd
df = pd.read_parquet("data/processed/combined_boycott_news_panel.parquet")
print(df[df["brand"] == "tesla"].head())
```

---

## Step 7: Tesla-Specific Analysis

### Event Classification

Tesla boycott events should be classified as:
- **Social-only:** High Brandwatch boycott mentions, no RavenPack controversy news
- **News-backed:** High Brandwatch + RavenPack shows boycott/controversy coverage

### Fundamental Controls

**Critical for Tesla:** You must control for fundamentals because:
- Delivery numbers move TSLA significantly
- Earnings surprises are major drivers
- Price cuts and margin guidance announcements matter

**Data needed:**
1. **Earnings announcement dates** (Refinitiv or company IR)
2. **Delivery announcement dates** (Tesla IR or scraping)
3. **Major product announcements** (Model launches, etc.)

**Create flags:**
- `earnings_window` (±3 trading days around earnings)
- `deliveries_window` (±3 trading days around delivery announcements)
- `major_announcement_window` (optional)

**Later:** In your CAR regressions, include these as controls or drop contaminated events.

---

## Step 8: Empirical Questions

### For Tesla Alone

1. **Do boycott weeks have significantly different CARs?**
   - Compare Tesla boycott events vs matched non-boycott weeks
   - Run t-tests and event-study regressions

2. **Social-only vs News-backed:**
   - Are news-backed events more negative (as with main sample)?
   - Or still mostly noise relative to fundamentals?

3. **Boycott events + fundamentals:**
   - Regression: `CAR ~ boycott_event + news_backed + earnings_surprise + delivery_surprise + ...`
   - If boycott coefficients are small/insignificant once fundamentals are in, that reinforces your main thesis.

### Across All Brands (Tesla + Original 5)

4. **Is Tesla an outlier or confirmation?**
   - Augment combined panel with Tesla as 6th brand
   - Compare distribution of CAR across all boycott events vs Tesla-only
   - If Tesla looks similar (most boycotts don't move prices much), you've shown robustness even in a highly politicised case.

---

## Step 9: Writing for SMJ

### Boundary Condition Argument

> "Even in a high salience, high controversy, founder-centric firm where social media outrage is large and explicitly boycott-framed, and there are real shifts in sales and market share over time, the incremental stock-price impact of boycott discourse itself, controlling for fundamentals, is modest at best."

### Signal-vs-Noise Refinement

> "Tesla provides a case where 'noise' is maximal. If boycott discourse still only matters when it is framed by credible news and aligned with real fundamental concerns, that's strong evidence for our 'media-mediated, fundamentals-anchored' theory of when boycotts move markets."

### CEO Identity & Attention

Add a paragraph on:
- Founder/CEO identity
- Celebrity-driven attention
- Why even then investors distinguish theatre from threat

---

## Next Steps Checklist

- [x] Add Tesla to `dim_brand_company.csv`
- [ ] Look up Tesla's RavenPack `rp_entity_id` (run `lookup_tesla_entity_id.py`)
- [ ] Create Brandwatch query with Tesla + boycott lexicon
- [ ] Export Brandwatch data to `data/raw/brandwatch/tesla_*.csv`
- [ ] Verify Brandwatch ETL picks up Tesla
- [ ] Verify RavenPack pipeline includes Tesla
- [ ] Verify Refinitiv prices for TSLA
- [ ] Rebuild combined panel with Tesla
- [ ] Collect Tesla fundamentals data (earnings, deliveries)
- [ ] Run Tesla-specific event study analysis
- [ ] Compare Tesla results to main sample

---

## Files Modified/Created

1. ✅ `config/dim_brand_company.csv` - Added Tesla row
2. ✅ `scripts/lookup_tesla_entity_id.py` - Helper script for entity ID lookup
3. ✅ `TESLA_INTEGRATION_GUIDE.md` - This document

---

## Questions or Issues?

If you encounter problems:
1. Check that Tesla appears in `dim_brand_company.csv` with correct ticker/RIC
2. Verify Brandwatch CSV files are in the expected location
3. Check that RavenPack exports include Tesla's `rp_entity_id`
4. Verify Refinitiv can fetch TSLA prices (RIC: `TSLA.O`)

