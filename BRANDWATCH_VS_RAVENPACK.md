# Brandwatch vs RavenPack: What We Use Each For

## Quick Answer

**Brandwatch** = Social layer (when and how violently boycott talk spikes online)  
**RavenPack** = News layer (whether those spikes become "real news events")  
**Refinitiv** = Market layer (whether investors care)

---

## Detailed Breakdown

### 1. Brandwatch: The Social Layer

**What we have:**
- Raw CSV exports from Brandwatch (2020-2023) for 5 brands
- Each row = one mention (tweet, post, news article, blog, etc.)

**What we built:**
- **Mention-level table** (`silver.brandwatch_mentions`):
  - Brand, timestamp, platform (Twitter/X, Reddit, Tumblr, News, etc.)
  - Sentiment (positive, neutral, negative)
  - Country code, language
  - URL, engagement metrics
  - **Boycott flag** (`is_boycott`) - detects boycott-related keywords

- **Weekly panel** (`gold.weekly_panel`):
  - Brand-week aggregates:
    - Total mentions
    - Boycott mentions (count and share)
    - Sentiment shares (positive/negative)
    - Platform breakdown (X, Reddit, Tumblr, News, etc.)

**What Brandwatch tells us:**
- **When** boycott waves occur (which weeks)
- **How intense** they are (mentions, share of total)
- **How negative** the sentiment is
- **Where** they spread (which platforms)
- **Geographic patterns** (country codes, languages)

**Example:** "In October 2023, Starbucks had 5,787 boycott mentions (83% of all mentions), mostly on X and Reddit, with 88% negative sentiment, concentrated in MENA countries."

---

### 2. RavenPack: The News Layer

**What we have:**
- RavenPack Edge events for 5 brands (2019-2024)
- 16,456 events total, aggregated to 728 brand-weeks

**What we built:**
- **Event-level table** (`silver.rp_events`):
  - Timestamp, entity ID, relevance, novelty, sentiment
  - Event categories, headlines

- **Weekly panel** (`ravenpack_weekly_events`):
  - Brand-week aggregates:
    - Number of RP events
    - Average sentiment
    - Event relevance scores

**What RavenPack tells us:**
- **Whether** boycott waves have news coverage
- **How many** news events occurred
- **News sentiment** (positive/negative)
- **Event relevance** (how important the news is)

**Example:** "In the same week as the Starbucks boycott spike, RavenPack recorded 52 news events about Starbucks, with average sentiment of -0.15."

---

### 3. How We Combine Them

**Combined panel** (`combined_boycott_news_panel`):
- For each brand-week:
  - Brandwatch metrics (boycott mentions, share, sentiment)
  - RavenPack metrics (news events, sentiment)
  - **Classification:**
    - **News-backed:** Boycott spike + RP news in same week
    - **Social-only:** Boycott spike with no RP news

**Result:**
- 107 boycott events identified
- 62 news-backed (58%) - social + news
- 45 social-only (42%) - social only

---

### 4. Refinitiv: The Market Layer

**What we have:**
- Daily stock prices and returns for 4 brands (2019-2024)

**What we built:**
- **Returns panel** (`returns_brand_day`)
- **Event windows** ([-5, +5] trading days around each event)
- **CAR** (Cumulative Abnormal Returns)

**What Refinitiv tells us:**
- **Whether** boycott events move stock prices
- **How much** (CAR magnitude)
- **Direction** (positive or negative)
- **Volatility** changes

**Example:** "The Starbucks Gaza boycott (Oct 2023) had a CAR of +8.1% despite being the largest boycott event."

---

## Why We Need Both Brandwatch and RavenPack

### Brandwatch Alone:
- ✅ Detects social boycott waves
- ✅ Measures intensity and sentiment
- ✅ Shows platform and geographic spread
- ❌ Doesn't tell us if it's "real news"
- ❌ Doesn't distinguish viral memes from serious campaigns

### RavenPack Alone:
- ✅ Detects news coverage
- ✅ Measures news intensity and sentiment
- ✅ Provides structured event data
- ❌ Doesn't capture social-only boycotts
- ❌ Misses viral campaigns that don't make news

### Combined:
- ✅ Identifies **news-backed boycotts** (social + news) - likely more serious
- ✅ Identifies **social-only boycotts** (social only) - viral/meme-driven
- ✅ Enables comparison: Do news-backed boycotts have different price impacts?
- ✅ Enables analysis: What makes a boycott "newsworthy"?

---

## The Story in One Sentence

**Brandwatch tells us when and how violently boycott talk spikes in the social/online world. RavenPack tells us whether those spikes become "real news events." Refinitiv tells us whether investors care.**

---

## For the Paper

This three-layer approach lets us ask:
1. **Do news-backed boycotts have different price impacts than social-only?**
   - Finding: News-backed mean CAR = -0.19%, Social-only = +0.66% (small difference)

2. **Do different boycott themes (labour, geopolitics, culture war) behave differently?**
   - Requires coding (in progress)

3. **Are social-only boycotts market-irrelevant, or do some move prices?**
   - Finding: Some social-only boycotts have large CAR (e.g., Wendy's Oct 2020: +8.4%)

4. **What makes a boycott "newsworthy"?**
   - Requires analysis of news-backed vs social-only characteristics

---

## Technical Details

**Brandwatch data:**
- Source: CSV exports from Brandwatch platform
- Coverage: 5 brands, 2020-2023
- Structure: Mention-level → weekly aggregates
- Boycott detection: Keyword-based flag (`is_boycott`)

**RavenPack data:**
- Source: RavenPack Edge API
- Coverage: 5 brands, 2019-2024
- Structure: Event-level → weekly aggregates
- Filtering: Entity relevance ≥90, event relevance ≥70

**Combination:**
- Left join: Brandwatch events (all) + RavenPack (where available)
- Classification: `news_backed = (rp_events > 0)`
- Result: 707 brand-weeks with both social and news metrics

---

## Questions for Jan

1. **Does the 58% news-backed ratio match your intuition?**
   - Are there known boycott campaigns we should cross-check?

2. **Should we adjust the boycott detection logic?**
   - Are we missing key keywords/hashtags?
   - Should thresholds vary by brand?

3. **Are there additional brands/queries we should add?**
   - McDonald's, H&M, Nike, Target, Bud Light?

4. **Geographic coverage:**
   - Should we filter by region/language?
   - Are there region-specific boycott patterns we should explore?

