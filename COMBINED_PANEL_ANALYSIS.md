# Combined Panel Analysis Summary

**Generated:** 2025-01-XX  
**Panel:** `data/processed/combined_boycott_news_panel.parquet`  
**Total brand-weeks:** 707  
**Boycott events:** 107

---

## Key Findings

### 1. News-Backed vs Social-Only Events

**Overall:**
- **62 news-backed events** (58.0%) - boycott spike + RP news in same week
- **45 social-only events** (42.0%) - boycott spike with no RP news

**By Brand:**
- **Starbucks:** 19/24 news-backed (79.2%) - highest news-backing rate
- **Chipotle:** 32/38 news-backed (84.2%) - highest news-backing rate
- **Wendy's:** 11/26 news-backed (42.3%) - mostly social-only
- **Deliveroo:** 0/17 news-backed (0%) - all social-only (no RP events in export)
- **Krispy Kreme:** 0/2 news-backed (0%) - all social-only

### 2. Intensity Differences

**News-Backed Events:**
- Mean boycott_mentions: **260.9** (higher absolute volume)
- Mean boycott_share: **0.107** (10.7% of mentions)
- Mean neg_share: **0.377** (37.7% negative sentiment)

**Social-Only Events:**
- Mean boycott_mentions: **116.8** (lower absolute volume)
- Mean boycott_share: **0.16** (16.0% of mentions - higher!)
- Mean neg_share: **0.289** (28.9% negative sentiment)

**Interpretation:** News-backed events have higher absolute boycott volume but lower share (because total mentions are also higher). Social-only events are more concentrated (higher boycott share of total mentions).

### 3. Brand-Specific Patterns

#### Starbucks (24 events)
- **Largest event:** 2023-10-30 week
  - 5,787 boycott mentions
  - 83.0% boycott share
  - 52 RP events (news-backed)
  - 88.0% negative sentiment
  - **This is the Gaza/IDF boycott spike**

- **Other major events:**
  - 2023-12-04: 1,588 mentions, 47.8% share, news-backed
  - 2020-06-08: 1,390 mentions, 24.1% share, news-backed (likely unionization)

#### Wendy's (26 events)
- **Largest event:** 2020-10-05 week
  - 1,022 boycott mentions
  - 54.3% boycott share
  - **Social-only** (no RP news)
  - 11.3% negative sentiment (unusually low)

- **Pattern:** Mostly social-only (15/26), suggesting meme-driven or viral boycotts without traditional news coverage

#### Chipotle (38 events)
- **Largest event:** 2021-05-10 week
  - 49 boycott mentions (small absolute number)
  - 0.6% boycott share
  - News-backed (9 RP events)

- **Pattern:** Very small absolute boycott volumes, but 84% are news-backed, suggesting news coverage even for minor events

### 4. Non-Event Weeks with News Coverage

Many weeks have RP news coverage without boycott spikes:
- **Starbucks:** 136/180 non-event weeks have RP news (75.6%)
- **Chipotle:** 111/159 non-event weeks have RP news (69.8%)
- **Wendy's:** 91/177 non-event weeks have RP news (51.4%)

**Interpretation:** News coverage is common even without boycott spikes, suggesting news-backed boycotts are a subset of all news coverage.

---

## Meeting Talking Points

1. **"We've wired RavenPack into the same weekly panel as Brandwatch."**
   - 16,456 RP events loaded (2019-2024)
   - 7,564 events aggregated into 728 brand-weeks

2. **"107 boycott episodes detected; 58% coincide with RavenPack news that week."**
   - News-backed: 62 events
   - Social-only: 45 events

3. **"Starbucks Gaza boycott (Oct 2023) is the largest event: 5,787 mentions, 83% boycott share, news-backed."**

4. **"Wendy's shows a different pattern: mostly social-only boycotts (58%), suggesting meme-driven campaigns."**

5. **"Chipotle has many small boycott events, but 84% are news-backed, suggesting news coverage even for minor episodes."**

---

## Questions for Jan

1. Does the 58% news-backed ratio match your intuition?
2. Are there specific boycott episodes you're aware of (e.g., Starbucks unionization, Deliveroo labor issues) that we can cross-check?
3. Are there additional brands/queries you'd recommend to make the boycott panel less idiosyncratic?
4. The Deliveroo export has 0 RP events - should we re-export with a different entity ID or date range?

---

## Next Steps

1. ✅ Combined panel built
2. ✅ Descriptive analysis complete
3. ⏳ **Next:** Integrate Refinitiv prices for event studies
   - Build brand-day returns panel
   - Define event dates for each boycott event
   - Construct event windows (e.g., [-5,+5] trading days)
   - Compute CAR and volatility changes


