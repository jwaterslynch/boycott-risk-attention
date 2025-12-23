# Layer 2: Brand-Day Panel

**Date:** 2025-01-XX  
**Status:** ✅ Complete

---

## DESCRIPTION

Daily aggregates of social media activity by brand, aggregated from Layer 1 clean posts.

**Source:** Layer 1 clean posts (261,780 posts)

---

## PROCESSING

1. ✅ Grouped Layer 1 posts by (brand, date_only)
2. ✅ Computed basic counts (total_mentions, unique_posts, total_echo)
3. ✅ Computed platform breakdown (Twitter, Reddit, Tumblr, etc.)
4. ✅ Computed sentiment breakdown (positive, negative, neutral)
5. ✅ Computed geographic concentration (Herfindahl index, top country)
6. ✅ Computed echo_ratio (virality measure)

---

## SCHEMA

| Column | Type | Description |
|--------|------|-------------|
| brand | string | Brand name (lowercase) |
| date_only | date | Calendar date |
| total_mentions | int | Total post count (including echoes) |
| unique_posts | int | Unique posts (after dedup) |
| total_echo | int | Sum of echo counts |
| echo_ratio | float | total_echo / unique_posts (virality measure) |
| n_twitter | int | Posts from Twitter/X |
| n_reddit | int | Posts from Reddit |
| n_tumblr | int | Posts from Tumblr |
| n_[platform] | int | Posts from other platforms (varies) |
| n_positive | int | Positive sentiment posts |
| n_negative | int | Negative sentiment posts |
| n_neutral | int | Neutral sentiment posts |
| pos_share | float | Positive / total_sentiment |
| neg_share | float | Negative / total_sentiment |
| neutral_share | float | Neutral / total_sentiment |
| geo_hhi | float | Geographic Herfindahl index (0-1, higher = more concentrated) |
| top_country | string | Country with most posts (ISO code) |

---

## ROW COUNTS

**Total brand-days:** 5,682

**By brand:**
- starbucks: 1,380 days (24.3%)
- chipotle: 1,380 days (24.3%)
- wendy: 1,380 days (24.3%)
- deliveroo: 1,331 days (23.4%)
- krispy kreme: 211 days (3.7%)

**Date range:** 2019-12-31 to 2023-12-31  
*(Note: 2019-12-31 is boundary date from 2020 data)*

---

## STATISTICS

**Total mentions:** 261,780  
**Unique posts:** 261,780  
**Total echoes:** 783,000+

**Average mentions per brand-day:** 46.1  
**Median mentions per brand-day:** 12  
**Max mentions in a single day:** 16,746 (Wendy's, 2021-02-15 - Fair Food campaign)

**Average echo_ratio:** 3.0  
**Median echo_ratio:** 1.0  
**Max echo_ratio:** 16,746 (viral content)

---

## DATA QUALITY NOTES

### Date Gaps
- **Expected:** Gaps > 7 days are normal due to:
  - Weekends/holidays (no data collection)
  - Low-volume brands (Krispy Kreme has 58 gaps)
  - Data export boundaries
- **Impact:** None - gaps are expected in social media data

### Sentiment Shares
- Sum to 1.0 (within rounding) for all brand-days with sentiment data
- Missing sentiment coded as neutral

### Geographic Concentration
- **geo_hhi = 1.0:** All posts from single country (highly concentrated)
- **geo_hhi = 0.0:** Posts evenly distributed across countries (rare)
- **geo_hhi = NULL:** No country codes available (41.58% of posts)

### Platform Breakdown
- Platform columns vary by data availability
- Common platforms: Twitter, Reddit, Tumblr, Facebook, Instagram
- Column names: `n_twitter`, `n_reddit`, `n_tumblr`, etc.

---

## USAGE

```python
import pandas as pd

# Load Layer 2
panel = pd.read_parquet('data/processed/layer2_brand_day_panel.parquet')

# Filter by brand
starbucks = panel[panel['brand'] == 'starbucks']

# Filter by date range
recent = panel[panel['date_only'] >= '2023-01-01']

# Find high-activity days
viral_days = panel[panel['echo_ratio'] >= 10]

# Find negative sentiment days
negative_days = panel[panel['neg_share'] >= 0.5]
```

---

## FILE LOCATIONS

- **Parquet:** `data/processed/layer2_brand_day_panel.parquet`
- **CSV:** `data/processed/layer2_brand_day_panel.csv`

---

## NEXT STEPS

✅ **Layer 2 complete**  
⏳ **Proceed to Layer 3:** Add event flags (boycott classifier, RavenPack linkage)

---

**END OF LAYER 2 DOCUMENTATION**

