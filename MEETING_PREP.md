# Meeting Preparation: Boycott-Risk-Attention Project

**Date:** 2025-01-XX  
**Status:** ✅ Complete pipeline ready for discussion

---

## Executive Summary

We've built a complete integrated dataset combining:
1. **Brandwatch** - Social boycott mentions and sentiment
2. **RavenPack** - News coverage and events
3. **Refinitiv** - Stock prices and returns

**Key Finding:** 107 boycott events identified (2019-2024), with 58% news-backed and 42% social-only. Initial CAR analysis shows heterogeneous price impacts.

---

## What We Have

### 1. Integrated Panel

**Combined Boycott + News Panel:**
- 707 brand-weeks (5 brands: Starbucks, Chipotle, Wendy's, Krispy Kreme, Deliveroo)
- 107 boycott events detected using 90th percentile thresholds
- 62 news-backed events (58%) - boycott spike + RP news in same week
- 45 social-only events (42%) - boycott spike with no RP news

**Files:**
- `data/processed/combined_boycott_news_panel.parquet`
- `data/processed/boycott_events_all_brands.parquet`

### 2. Price Data

**Returns Panel:**
- Daily returns for 4 brands (Deliveroo excluded - RIC issue)
- 6,283 trading days (2019-2024)
- Log and simple returns computed

**Files:**
- `data/processed/returns_brand_day.parquet`

### 3. Event Study Data

**Event Windows:**
- 88 events with complete price data
- [-5, +5] trading day windows around each event
- CAR computed for each event

**Files:**
- `data/processed/event_list.parquet`
- `data/processed/event_windows.parquet`
- `data/processed/car.parquet`

---

## Key Findings

### 1. Boycott Events by Brand

| Brand | Total Events | News-Backed | Social-Only | News-Backed % |
|-------|--------------|-------------|-------------|---------------|
| Starbucks | 24 | 19 | 5 | 79% |
| Chipotle | 38 | 32 | 6 | 84% |
| Wendy's | 26 | 11 | 15 | 42% |
| Deliveroo | 17 | 0 | 17 | 0% |
| Krispy Kreme | 2 | 0 | 2 | 0% |

**Observations:**
- Starbucks and Chipotle have high news-backing rates (79-84%)
- Wendy's and Deliveroo are mostly social-only (58-100%)
- Deliveroo has no RP events in our export (may need to re-export)

### 2. Intensity Differences

**News-Backed Events:**
- Mean boycott_mentions: **260.9** (higher absolute volume)
- Mean boycott_share: **10.7%** (lower share)
- Mean neg_share: **37.7%**

**Social-Only Events:**
- Mean boycott_mentions: **116.8** (lower absolute volume)
- Mean boycott_share: **16.0%** (higher share - more concentrated)
- Mean neg_share: **28.9%**

**Interpretation:** News-backed events have higher absolute volume but lower share (because total mentions are also higher). Social-only events are more concentrated.

### 3. Price Impact (CAR Analysis)

**Overall:**
- Mean CAR: **0.0006** (0.06%) - near zero
- Median CAR: **-0.0015** (-0.15%) - slightly negative
- Std: **0.0569** (5.69%) - high variance

**News-Backed vs Social-Only:**
- News-backed (n=62): Mean CAR = **-0.0019** (-0.19%)
- Social-only (n=26): Mean CAR = **+0.0066** (+0.66%)
- Difference: **-0.0085** (-0.85 percentage points)

**Interpretation:**
- On average, boycott events have near-zero price impact
- High variance suggests heterogeneous effects
- News-backed events slightly more negative, but difference is small
- Need statistical tests to confirm significance

### 4. Notable Events

**Largest Boycott Event:**
- **Starbucks (2023-10-30):** 5,787 mentions, 83% share, news-backed (52 RP events)
- **CAR: +0.081 (+8.1%)** - Positive despite being largest boycott

**Most Negative CAR:**
- **Wendy's (2021-06-14):** CAR = -0.223 (-22.3%), news-backed, 70 mentions

**Most Positive CAR:**
- **Chipotle (2020-05-18):** CAR = +0.127 (+12.7%), news-backed, 2 mentions

**Pattern:** Largest boycott events do not necessarily have most negative CAR. Starbucks Gaza boycott had positive returns despite massive social media attention.

---

## Visualizations

**Generated plots:**
1. `car_by_type.png` - CAR distribution: news-backed vs social-only
2. `car_over_time.png` - CAR over time by brand
3. `car_vs_intensity.png` - CAR vs boycott mentions/share
4. `car_by_brand_type.png` - Mean CAR by brand and event type

**Location:** `data/processed/figures/`

---

## Questions for Jan

### 1. Data Quality
- Does the 58% news-backed ratio match your intuition?
- Are there specific boycott episodes you're aware of that we can cross-check?
- Should we re-export Deliveroo RP events with different entity ID or date range?

### 2. Boycott Detection
- Does the 90th percentile threshold seem reasonable?
- Are we missing any key boycott keywords/hashtags?
- Should we adjust thresholds by brand (some brands have more baseline boycott chatter)?

### 3. Coverage
- Are there additional brands/queries you'd recommend?
- Should we expand the date range?
- Any geographic filters we should consider (e.g., MENA vs global)?

### 4. Interpretation
- Why might the Starbucks Gaza boycott (largest event) have positive CAR?
- Are there known cases where boycotts had measurable price impacts?
- Should we focus on specific event types (e.g., labor disputes, political, product issues)?

---

## Next Steps (Post-Meeting)

### Immediate
1. **Statistical tests:**
   - t-test for difference in means (news-backed vs social-only)
   - Regression with controls (market returns, brand FE, time FE)

2. **Robustness checks:**
   - Alternative event date definitions
   - Different event window lengths
   - Exclude outliers

3. **Case studies:**
   - Deep dive into Starbucks Gaza boycott
   - Wendy's June 2021 event (-22.3% CAR)
   - Compare to known boycott outcomes

### Medium-Term
1. **Volatility analysis:**
   - Pre-event vs post-event volatility
   - News-backed vs social-only volatility changes

2. **Extended analysis:**
   - CAR at different horizons (+1, +3, +5, +10 days)
   - Pre-event returns (anticipation effects)
   - Market-adjusted returns

3. **Paper development:**
   - Methodology section
   - Results tables and figures
   - Discussion of findings

---

## Files to Show

### Data Files
- `data/processed/combined_boycott_news_panel.csv` - Main panel
- `data/processed/car.csv` - CAR results
- `data/processed/event_list.csv` - Event dates

### Analysis Scripts
- `scripts/analyze_combined_panel.py` - Descriptive stats
- `scripts/analyze_car.py` - CAR analysis

### Visualizations
- `data/processed/figures/car_by_type.png`
- `data/processed/figures/car_by_brand_type.png`
- `data/processed/figures/car_vs_intensity.png`

### Documentation
- `COMBINED_PANEL_ANALYSIS.md` - Detailed analysis
- `CAR_ANALYSIS_SUMMARY.md` - CAR findings
- `PROJECT_STATUS.md` - Complete project status

---

## Talking Points

1. **"We've built an integrated weekly dataset that combines social boycott chatter (Brandwatch) with news coverage (RavenPack) and stock prices (Refinitiv)."**

2. **"We identified 107 boycott events across 5 brands (2019-2024), with 58% news-backed and 42% social-only."**

3. **"Preliminary CAR analysis shows heterogeneous price impacts - some events have large negative returns, others positive, with high variance overall."**

4. **"The largest boycott event (Starbucks Gaza, Oct 2023: 5,787 mentions) had positive CAR (+8.1%), suggesting boycotts don't always translate to immediate negative returns."**

5. **"We're ready to run statistical tests and regressions to understand what drives these heterogeneous effects."**

---

## Technical Notes

- **Event definition:** 90th percentile of boycott_mentions OR boycott_share within brand
- **Event date:** First trading day of boycott event week
- **CAR window:** [-5, +5] trading days
- **Returns:** Log returns (additive)
- **Missing data:** Deliveroo excluded (RIC issue), 19 events total excluded

---

## Status: ✅ Ready for Meeting

All core analyses complete. Ready to discuss findings and get feedback on:
- Data quality and coverage
- Boycott detection logic
- Interpretation of results
- Next steps for paper development

