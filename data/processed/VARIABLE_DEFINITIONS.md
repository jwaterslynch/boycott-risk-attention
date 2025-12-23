# Variable Definitions

**Dataset:** `layer2_brand_day_panel.parquet`
**Unit of Analysis:** Brand-day
**Date Range:** 2019-12-31 to 2023-12-31
**Brands:** Starbucks, Chipotle, Wendy's, Krispy Kreme

---

## Identification Variables

| Variable | Definition | Source |
|----------|------------|--------|
| `brand` | Brand name (lowercase) | Brandwatch |
| `date_only` | Calendar date | Constructed |

---

## Social Media Activity (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `total_mentions` | Sum of all brand mentions (including echoes/reblogs) | Brandwatch | Weighted by virality |
| `unique_posts` | Count of unique posts | Brandwatch | Excludes duplicates |
| `total_echo` | Total reblog/retweet count | Brandwatch | Virality measure |
| `echo_ratio` | `total_mentions / unique_posts` | Constructed | >1 indicates viral content |

---

## Platform Breakdown (Brandwatch)

| Variable | Definition | Source |
|----------|------------|--------|
| `n_twitter` | Posts from Twitter | Brandwatch |
| `n_reddit` | Posts from Reddit | Brandwatch |
| `n_tumblr` | Posts from Tumblr | Brandwatch |
| `n_blog` | Posts from blogs | Brandwatch |
| `n_forum` | Posts from forums | Brandwatch |
| `n_facebook_public` | Posts from public Facebook | Brandwatch |
| `n_youtube` | Posts from YouTube | Brandwatch |
| `n_review` | Posts from review sites | Brandwatch |

---

## Sentiment (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `n_positive` | Posts with positive sentiment | Brandwatch | ML classifier |
| `n_negative` | Posts with negative sentiment | Brandwatch | ML classifier |
| `n_neutral` | Posts with neutral sentiment | Brandwatch | ML classifier |
| `total_sentiment` | `n_positive + n_negative + n_neutral` | Constructed | Should equal unique_posts |
| `pos_share` | `n_positive / total_sentiment` | Constructed | Range: 0-1 |
| `neg_share` | `n_negative / total_sentiment` | Constructed | Range: 0-1 |
| `neutral_share` | `n_neutral / total_sentiment` | Constructed | Range: 0-1 |

---

## Geographic (Brandwatch)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `geo_hhi` | Herfindahl-Hirschman Index of country concentration | Constructed | 1.0 = all posts from one country |
| `top_country` | Most frequent country of origin | Brandwatch | ISO 3166-1 alpha-3 code |

---

## Boycott Classification (Constructed)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `boycott_mentions` | Posts classified as boycott-related | Brandwatch + Classifier | V2 classifier, 86% precision |
| `boycott_unique_posts` | Unique boycott posts | Constructed | |
| `boycott_echo` | Echo count on boycott posts | Constructed | |
| `boycott_share` | `boycott_mentions / total_mentions` | Constructed | Range: 0-1 |
| `is_boycott_day` | `boycott_mentions > 0` | Constructed | Binary |
| `is_boycott_event` | Top 10% of boycott_mentions by brand | Constructed | Event study threshold |
| `is_first_event` | First day of consecutive boycott events | Constructed | Clustering control |

---

## News Coverage (RavenPack)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `ravenpack_event_count` | Count of RavenPack events on this date | RavenPack | Entity-filtered |
| `ravenpack_titles` | First 3 news headlines | RavenPack | Concatenated |
| `news_backed` | `boycott_mentions > 0 AND ravenpack_event_count > 0` | Constructed | Only 2 days = True |

---

## Stock Returns (Refinitiv/Yahoo Finance)

| Variable | Definition | Source | Notes |
|----------|------------|--------|-------|
| `ric` | Reuters Instrument Code | Refinitiv | e.g., SBUX.OQ |
| `close` | Closing stock price | Refinitiv | Adjusted for splits |
| `stock_return` | Daily log return | Refinitiv | ln(P_t / P_{t-1}) |
| `stock_return_simple` | Daily simple return | Refinitiv | (P_t - P_{t-1}) / P_{t-1} |
| `market_return` | S&P 500 daily return | Yahoo Finance | ^GSPC / SPY |
| `abnormal_return` | `stock_return - market_return` | Constructed | Market-adjusted model |

---

## Event Study Variables (Constructed)

| Variable | Definition | Notes |
|----------|------------|-------|
| `car` | Cumulative Abnormal Return | Sum of AR over event window |
| `window` | Event window specification | e.g., "[-1,+1]" |
| `complete_window` | All trading days in window have returns | Boolean |

---

## Notes on Construction

### Deduplication
- Raw Brandwatch data had 800,686 posts
- After deduplication: 262,089 unique posts (67% reduction)
- Deduplication used: URL, full_text hash, author_id

### Boycott Classifier V2
- Pattern matching: "boycott" within 100 characters of brand name
- Match types: direct, hashtag, context, call_to_action
- Validated precision: 86%, recall: 92%

### Event Definition
- Threshold: Top 10% of boycott_mentions per brand
- Clustering: First day of consecutive events only
- Resulted in 61 first-in-cluster events

### Market Model
- Simple market-adjusted model: AR = Stock Return - Market Return
- No CAPM beta adjustment (restaurants have beta ≈ 1)
- S&P 500 from Yahoo Finance (^GSPC)

---

## Missing Data

| Variable | Missing | Notes |
|----------|---------|-------|
| `stock_return` | ~50% | Non-trading days (weekends, holidays) |
| `abnormal_return` | ~50% | Same as stock_return |
| `ravenpack_event_count` | 0% | Filled with 0 if no events |
| `geo_hhi` | <1% | Posts without geo data |
