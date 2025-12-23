# Data Lineage: Verified Mappings from Raw → Processed → Output

**Date:** 2025-01-XX  
**Purpose:** Document the complete data transformation pipeline

---

## RAW DATA SOURCES

### 1. Brandwatch (Social Media Mentions)

**Source:** Brandwatch API / CSV exports  
**Location:** `/Volumes/Jules Hardrive/data/brandwatch/`  
**Format:** CSV files → DuckDB database  
**Database:** `/Volumes/Jules Hardrive/data/brandwatch/brandwatch.duckdb`

**Raw Fields (from CSVs):**
- `Full Text` - Post content
- `Title` - Post title
- `Snippet` - Post snippet
- `Date` - Timestamp
- `Sentiment` - Sentiment classification
- `Language` - Language code
- `Country Code` - Geographic location
- `Page Type` - Platform (Twitter, Reddit, etc.)
- `URL` - Source URL
- `Mention ID` - Unique identifier

**Processed Layer (`silver.brandwatch_mentions`):**
- `year` - Year extracted
- `brand` - Brand name (normalized)
- `ts` - Timestamp (UTC)
- `page_type` - Platform
- `sentiment` - Sentiment
- `language` - Language code
- `country_code` - Geographic location
- `domain` - Domain extracted from URL
- `url` - Source URL
- `mention_id` - Unique identifier
- `engagement_total` - Engagement metrics
- `is_boycott` - Classifier flag (computed during ETL)
- `is_neuro` - Neuro-related flag
- `is_launch` - Launch-related flag

**Aggregation Layer (`gold.weekly_panel`):**
- `year` - Year
- `brand` - Brand name
- `week_start` - Week start date (Sunday)
- `mentions` - Total mentions in week
- `boycott_mentions` - Boycott-flagged mentions
- `boycott_share` - boycott_mentions / mentions
- `pos_share` - Positive sentiment share
- `neg_share` - Negative sentiment share
- `n_x`, `n_reddit`, `n_tumblr`, `n_news`, `n_youtube`, `n_tiktok`, `n_forum`, `n_blog`, `n_linkedin` - Platform counts

**Key Transformations:**
1. **Classifier Application:** `is_boycott` computed from `Full Text`, `Title`, `Snippet` during ETL
2. **Temporal Aggregation:** Daily → Weekly (Sunday start)
3. **Brand Normalization:** Raw brand names → standardized brand names

---

### 2. RavenPack (News Events)

**Source:** RavenPack API / CSV exports  
**Location:** `data/raw/ravenpack/events_all_brands_2019_2024.csv`  
**Format:** CSV

**Raw Fields:**
- `TIMESTAMP_UTC` - Event timestamp (UTC)
- `RP_ENTITY_ID` - RavenPack entity identifier
- `ENTITY_NAME` - Entity name
- `TITLE` - Event headline
- `EVENT_TEXT` - Event description
- `TOPIC` - Event topic classification
- `TYPE` - Event type
- `RELEVANCE_SCORE` - Relevance score
- Additional metadata fields

**Processing:**
- Loaded directly from CSV (no intermediate database)
- Filtered by `RP_ENTITY_ID` matching brand entities
- Temporal aggregation: `DATE_TRUNC('week', TIMESTAMP_UTC)` for week matching

**Entity Mappings:**
```
brand      | RP_ENTITY_ID
chipotle   | A63820
starbucks  | 3CBA2A
wendy      | 71E2EF
krispy kreme| 88B4EB
deliveroo  | 0CEEE2
tesla      | DD3BB1
```

---

### 3. Refinitiv (Stock Returns)

**Source:** Refinitiv API / LSEG Data & Analytics  
**Location:** `data/processed/returns_brand_day.parquet`  
**Format:** Parquet (pre-processed)

**Fields:**
- `brand` - Brand name
- `date` - Trading date
- `ric` - Refinitiv Instrument Code
- `close` - Closing price
- `ret` - Log return (log(close[t] / close[t-1]))
- `ret_simple` - Simple return ((close[t] - close[t-1]) / close[t-1])

**RIC Mappings:**
```
brand      | RIC
chipotle   | CMG.N
starbucks  | SBUX.OQ
wendy      | WEN.OQ
krispy kreme| DNUT.OQ
deliveroo  | ROO.L
tesla      | TSLA.OQ
```

**Processing:**
- Returns computed from daily closing prices
- Trading days only (weekends/holidays excluded)
- No market adjustment applied (raw returns)

---

## JOIN KEYS AND MAPPINGS

### Brand Dimension Table

**Location:** `config/dim_brand_company.csv`

**Complete Mapping Chain:**
```
brand_name | brandwatch_brand | ravenpack_entity | refinitiv_ticker | refinitiv_ric
chipotle   | chipotle        | A63820          | CMG             | CMG.N
starbucks  | starbucks       | 3CBA2A          | SBUX            | SBUX.OQ
wendy      | wendy           | 71E2EF          | WEN             | WEN.OQ
krispy kreme| krispy kreme   | 88B4EB          | DNUT            | DNUT.OQ
deliveroo  | deliveroo       | 0CEEE2          | ROO             | ROO.L
tesla      | tesla           | DD3BB1          | TSLA            | TSLA.OQ
```

**Verification Status:**
- ✅ Brandwatch brand names match dimension table (except Tesla - boundary condition)
- ✅ Refinitiv RICs verified against returns data
- ✅ No ADR/ambiguity issues detected

---

## DATA FLOW: RAW → PROCESSED → OUTPUT

### Step 1: Event Detection

**Input:** `gold.weekly_panel` (Brandwatch aggregated data)  
**Process:** `build_boycott_events_all_brands()`

**Logic:**
1. Filter weeks with `mentions >= min_mentions` (default: 50)
2. Compute brand-specific quantiles:
   - `q_boycott_cnt` = 90th percentile of `boycott_mentions`
   - `q_boycott_share` = 90th percentile of `boycott_share`
3. Flag weeks as events if:
   - `boycott_mentions >= q_boycott_cnt` OR
   - `boycott_share >= q_boycott_share`

**Output:** `data/processed/boycott_events_all_brands.parquet`

**Fields:**
- `brand`, `week_start`, `mentions`, `boycott_mentions`, `boycott_share`
- `q_boycott_cnt`, `q_boycott_share` (thresholds)
- `high_boycott_count`, `high_boycott_share` (flags)
- `is_boycott_event` (final flag)

---

### Step 2: News-Backed Flag (CURRENT - FLAWED)

**Input:** 
- Event list from Step 1
- RavenPack events

**Process:** `build_boycott_events_all_brands()` (embedded SQL)

**Logic (CURRENT - INVALID):**
```sql
LEFT JOIN (
    SELECT 
        brand,
        DATE_TRUNC('week', timestamp_utc) as week_start,
        COUNT(*) as rp_events
    FROM ravenpack_events
    GROUP BY brand, week_start
) rp ON events.brand = rp.brand 
    AND events.week_start = rp.week_start

news_backed = CASE WHEN rp.rp_events > 0 THEN TRUE ELSE FALSE END
```

**⚠️ ISSUE:** No text filtering - ANY news in same week counts.

**Output:** Added `news_backed` and `rp_events` columns to event list

---

### Step 3: Event Date Assignment

**Input:** Event list with `week_start`  
**Process:** `define_event_dates(method="first_day")`

**Logic:**
- `event_date` = First trading day of week (Monday, or next trading day if Monday is holiday)
- Uses Refinitiv trading calendar

**Output:** Event list with `event_date` column

---

### Step 4: Event Windows

**Input:** 
- Event list with `event_date`
- Returns data (`returns_brand_day.parquet`)

**Process:** `build_event_windows()`

**Logic:**
1. For each event, extract returns for `[event_date - 5, event_date + 5]` trading days
2. Compute `days_from_event` for each return
3. Merge with event metadata

**Output:** `event_windows` DataFrame with one row per event-day

**Fields:**
- `brand`, `event_date`, `date`, `days_from_event`
- `close`, `ret`, `ret_simple`
- Event metadata (mentions, news_backed, etc.)

---

### Step 5: CAR Calculation (CURRENT - FLAWED)

**Input:** `event_windows`  
**Process:** `compute_car()`

**Logic (CURRENT - INVALID):**
```python
window = event_windows[
    (event_windows["days_from_event"] >= -5)
    & (event_windows["days_from_event"] <= 5)
]

car = window.groupby([...]).agg({
    "ret": "sum",  # Just summing raw returns!
    "ret_simple": "sum",
})
```

**⚠️ ISSUE:** Not computing abnormal returns - just summing raw returns.

**Output:** `data/processed/car_results.parquet` (or `car_cleaned.parquet`)

**Fields:**
- `brand`, `event_date`, `week_start`
- `boycott_mentions`, `boycott_share`, `neg_share`
- `news_backed`, `rp_events`
- `car` (log returns sum - WRONG)
- `car_simple` (simple returns sum - WRONG)

---

## DATA QUALITY ISSUES

### 1. Missing Full Text in Database

**Issue:** `Full Text`, `Title`, `Snippet` fields are NOT in `silver.brandwatch_mentions`  
**Impact:** Cannot validate classifier on database records  
**Workaround:** Must access raw CSV files for text validation

### 2. Classifier Applied During ETL

**Issue:** `is_boycott` flag computed during ETL, not stored as SQL view  
**Impact:** Cannot easily modify classifier without re-running ETL  
**Workaround:** Classifier logic documented in `BOYCOTT_CLASSIFIER_V2.md`

### 3. News-Backed Definition Invalid

**Issue:** Measures temporal co-occurrence, not boycott-related news  
**Impact:** Entire "news-backed vs social-only" comparison is meaningless  
**Fix Required:** Implement text-filtered definition

### 4. CAR Not Abnormal Returns

**Issue:** CAR computed as sum of raw returns, not abnormal returns  
**Impact:** All CAR values contaminated by market movements  
**Fix Required:** Implement market-adjusted returns

---

## VERIFIED MAPPINGS

### Brand → Entity → Ticker

✅ **All verified:**
- Brandwatch brand names → RavenPack entity IDs (via dimension table)
- RavenPack entity IDs → Refinitiv RICs (via dimension table)
- Refinitiv RICs → Returns data (verified against actual returns)

### Date Alignment

✅ **Verified:**
- Brandwatch timestamps: UTC, includes time
- RavenPack timestamps: UTC, includes time
- Refinitiv dates: Trading days only, date only
- Event dates: First trading day of week
- CAR windows: Trading days only (weekends/holidays excluded)

---

## DATA VOLUMES

**Brandwatch:**
- Total mentions: 800,686
- Date range: 2019-12-31 to 2023-12-31
- Brands: 5 (starbucks, wendy, chipotle, deliveroo, krispy kreme)
- Boycott-flagged: 28,929 (3.6%)

**RavenPack:**
- Total events: 32,293+ (sample loaded)
- Date range: 2019-2024
- Boycott-related: 10 (0.03%)

**Refinitiv:**
- Daily returns: ~1,000+ per brand
- Date range: Varies by brand
- Trading days only

**Events:**
- Original events: ~107 (before filters)
- Cleaned events: 48 (after min_mentions=50 and confound exclusions)

---

**END OF DATA LINEAGE DOCUMENT**
