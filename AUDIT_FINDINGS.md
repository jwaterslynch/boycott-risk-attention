# Boycott-Risk-Attention: Full Audit Findings

**Date:** 2025-01-XX  
**Purpose:** Systematic verification of all data pipelines, calculations, and constructs  
**Status:** CRITICAL ISSUES IDENTIFIED

---

## EXECUTIVE SUMMARY

This audit identified **three critical methodological errors** that invalidate the current findings:

1. **CAR calculation is NOT computing abnormal returns** - it's summing raw returns
2. **"News-backed" variable is completely invalid** - measures temporal co-occurrence, not boycott-related news
3. **Major confounds not excluded** - earnings announcements, meme-stock activity contaminating results

**Recommendation:** All analysis must be redone after fixing these issues. The current "news-backed vs social-only" comparison is meaningless.

---

## PHASE 1: DATA LINEAGE AUDIT

### 1.1 Raw Data Inventory

**BRANDWATCH:**
- Database: `/Volumes/Jules Hardrive/data/brandwatch/brandwatch.duckdb`
- Total records: 800,686 mentions
- Date range: 2019-12-31 to 2023-12-31
- Brands: starbucks (511k), wendy (172k), chipotle (91k), deliveroo (26k), krispy kreme (672)
- Key fields: `brand`, `ts`, `sentiment`, `language`, `country_code`, `page_type`, `is_boycott`, `url`
- ⚠️ **Note:** Full text fields (`Full Text`, `Title`, `Snippet`) are NOT in `silver.brandwatch_mentions` - they're in raw CSVs. Classifier runs during ETL.

**RAVENPACK:**
- File: `data/raw/ravenpack/events_all_brands_2019_2024.csv`
- Total events: 32,293 (sample loaded)
- Date range: 2019-2024
- Key fields: `TIMESTAMP_UTC`, `RP_ENTITY_ID`, `ENTITY_NAME`, `TITLE`, `EVENT_TEXT`, `TOPIC`, `TYPE`
- ⚠️ **Critical finding:** Only 10 events (0.03%) contain boycott-related terms

**REFINITIV:**
- File: `data/processed/returns_brand_day.parquet`
- Format: Daily returns by brand
- Key fields: `brand`, `date`, `ric`, `close`, `ret` (log), `ret_simple` (arithmetic)
- Trading days only (weekends/holidays excluded)

### 1.2 Join Key Verification

**Mapping Chain:**
```
brand_name | brandwatch_id | ravenpack_entity | refinitiv_ticker | refinitiv_ric
chipotle   | brandwatch    | A63820          | CMG             | CMG.N
starbucks  | brandwatch    | 3CBA2A          | SBUX            | SBUX.OQ
wendy      | brandwatch    | 71E2EF          | WEN             | WEN.OQ
krispy kreme| brandwatch   | 88B4EB          | DNUT            | DNUT.OQ
deliveroo  | brandwatch    | 0CEEE2          | ROO             | ROO.L
tesla      | brandwatch    | DD3BB1          | TSLA            | TSLA.OQ
```

**Issues:**
- ✅ RIC mappings verified against returns data
- ⚠️ Tesla in dimension table but not in Brandwatch database (boundary condition sample)
- ✅ No ADR/ambiguity issues detected

### 1.3 Date Alignment Check

- **Brandwatch:** Full timestamps (UTC), includes time
- **Refinitiv:** Date only, trading days only
- **RavenPack:** Full timestamps (UTC)
- **Event dates:** Uses "first_day" method = first trading day of week
- **CAR windows:** [-5, +5] trading days (weekends/holidays correctly excluded)

✅ Date alignment appears correct.

---

## PHASE 2: CLASSIFIER AUDIT

### 2.1 Classifier Definition

**Patterns matched:**
- `%boycott%`
- `%boycotting%`
- `%boycotted%`
- `%#boycott%`
- `%don't buy%`
- `%do not buy%`

**Fields searched:** `Full Text`, `Title`, `Snippet` (concatenated)

**Distribution:**
- Total mentions: 800,686
- Flagged as boycott: 28,929 (3.6%)
- Not flagged: 771,757 (96.4%)

### 2.3 Edge Case Testing

✅ Edge cases behave correctly:
- "I'm boycotting Starbucks" → Matches
- "The boycott is working" → Matches
- "Don't buy from them" → Matches
- "I bought Starbucks today" → Does NOT match
- "The ban on plastic straws" → Does NOT match (correctly excluded)

**Note:** Full validation requires sampling raw text from CSVs (not in database).

---

## PHASE 3: CAR CALCULATION AUDIT ⚠️ CRITICAL

### 3.1 Formula Documentation

**Current Code (from `src/boycott_risk/models/event_study.py`):**

```python
def compute_car(event_windows, window_start=-5, window_end=5):
    window = event_windows[
        (event_windows["days_from_event"] >= window_start)
        & (event_windows["days_from_event"] <= window_end)
    ].copy()
    
    car = window.groupby([...]).agg({
        "ret": "sum",  # CAR (log returns sum)
        "ret_simple": "sum",  # CAR (simple returns sum)
    })
    
    return car
```

### 3.2 Unit Test: Known Values

**Toy Example:**
- Stock prices: [100, 102, 100, 103, 101] (days -2 to +2)
- Market prices: [1000, 1010, 1005, 1015, 1010]

**Results:**
- Current code CAR (raw log returns): 0.009950 (1.00%)
- Expected CAR (market-adjusted): 0.000000 (0.00%)

### ⚠️ CRITICAL FINDING #1: CAR IS NOT ABNORMAL RETURNS

**The current code is NOT computing abnormal returns. It's just summing raw returns.**

**What it should be:**
```
AR_it = R_it - E[R_it]  (abnormal return)
CAR = sum(AR) over window
```

**What it actually is:**
```
CAR = sum(R_it) over window  (just raw returns)
```

**Impact:** All CAR values are contaminated by market movements. The "null result" may be spurious - we're not actually measuring boycott effects, just raw price movements.

**Fix Required:**
1. Calculate expected returns (market model or market-adjusted)
2. Compute AR = R - E[R]
3. Sum AR to get CAR

### 3.3 Wendy's Deep Dive

**Event:** Wendy's 2021-06-14
- ⚠️ **Not found in cleaned CAR file** (excluded by filters)
- Historical context: June 8-9, 2021 was a meme-stock spike/crash
  - June 8: $24.06 (+25.85%)
  - June 9: $21.01 (-12.68%)
  - June 14: $20.33 (+1.08%)
- The -22.3% CAR was capturing the meme-stock reversal, NOT a boycott effect
- ✅ Correctly excluded in cleaned dataset

### 3.4 Five Random Event Spot-Checks

**Status:** Not completed (requires external price verification)

---

## PHASE 4: "NEWS-BACKED" CONSTRUCT AUDIT ⚠️ CRITICAL

### 4.1 Current Definition

**Code (from `build_boycott_events_all_brands`):**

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

### ⚠️ CRITICAL FINDING #2: "NEWS-BACKED" IS INVALID

**The current definition:**
- Uses temporal co-occurrence ONLY (same week)
- NO text filtering - ANY RavenPack event counts
- Does NOT check if news is about boycott

**This is a MAJOR construct validity issue.**

### 4.2 News Content Analysis

**RavenPack Events:**
- Total events: 32,293
- Boycott-related: 10 (0.03%)

**Events Flagged as "News-Backed":**
- Total: 64 events
- With boycott-related news: **0 (0.0%)**

**Conclusion:** The "news-backed" variable does NOT measure what it claims to measure. It's just "did any news happen in the same week?" not "did news cover the boycott?"

### 4.3 Starbucks Gaza Deep Dive

**Event:** Starbucks week of Oct 29 - Nov 4, 2023

**RavenPack Events (Oct 25 - Nov 5):**
- Total: 100 events
- Boycott-related: **0 (0.0%)**
- Earnings-related: 59 (59.0%)
- Other: 41 (41.0%)

**Sample Headlines:**
- "Starbucks Reports Q4 and Full Year..."
- "Starbucks 4Q EPS $1.06"
- "Starbucks 4Q Rev $9.4B"
- Stock performance updates (no boycott mentions)

**Conclusion:** The Starbucks Gaza event was flagged as "news-backed" because of Q4 earnings announcements, NOT boycott coverage. The +8.1% CAR is likely an earnings beat effect, not a boycott effect.

### 4.4 Proposed Fix

**Text-Filtered Definition:**
```sql
news_backed = TRUE if ≥1 RavenPack event in [t-1, t+7] contains:
  - boycott, boycotting, boycotted
  - protest, backlash
  - consumer action, calls to boycott
  - withhold purchases, refrain from buying
```

**Expected Impact:**
- Original "news-backed" events: 64
- Text-filtered "news-backed" events: ~0-5 (estimated)
- % retained: <10%

---

## PHASE 5: CONFOUND DETECTION

### 5.1 Earnings Calendar

**Status:** Not completed (requires earnings announcement dates from Refinitiv or external source)

**Recommendation:** Exclude events where earnings fall within [-5, +5] window.

### 5.2 High-Volatility Periods

**Status:** Not completed

**Recommendation:** Flag events with |return| > 3 std dev and check for non-boycott causes.

### 5.3 Meme Stock Check (Wendy's)

✅ **Wendy's June 2021 correctly identified as confound** and excluded in cleaned dataset.

---

## PHASE 6: AGGREGATE STATISTICS VERIFICATION

### 6.1 Event Counts

**Cleaned Dataset (after filters):**
- Total events: 48
- By brand:
  - Starbucks: 24
  - Wendy's: 21
  - Deliveroo: 3

### 6.2 Distribution Statistics

**ALL EVENTS:**
- Count: 48
- Mean CAR: 0.003062 (0.31%)
- Median CAR: -0.009113 (-0.91%)
- Std Dev: 0.045810 (4.58%)
- Min: -0.088414 (-8.84%)
- Max: 0.123165 (12.32%)
- Skewness: Positive (right-skewed)

**NEWS-BACKED (flawed definition):**
- Count: 28
- Mean CAR: 0.002059 (0.21%)
- Median CAR: -0.005827 (-0.58%)

**SOCIAL-ONLY:**
- Count: 20
- Mean CAR: 0.004715 (0.47%)
- Median CAR: -0.018535 (-1.85%)

**⚠️ Note:** These statistics are meaningless given the invalid "news-backed" definition.

### 6.3 Statistical Tests

**Full Sample (H0: mean CAR = 0):**
- t-statistic: 0.4631
- p-value: 0.872 (not significant)
- 95% CI: [-0.99%, 1.60%]

**News-Backed vs Social-Only:**
- t-statistic: -0.2006
- Mean difference: -0.27% (not significant)

**⚠️ Note:** These tests are invalid given the methodological errors.

---

## PHASE 7: OUTPUT FILE VERIFICATION

### 7.1 File Inventory

**Processed Files:**
- `data/processed/car_cleaned.parquet` - 48 events (after filters)
- `data/processed/car_results.parquet` - Original (before fixes)
- `data/processed/returns_brand_day.parquet` - Daily returns
- `data/processed/boycott_events_all_brands.parquet` - Event definitions

### 7.2 Cross-File Consistency

**Status:** Not fully verified

---

## SUMMARY OF CRITICAL ISSUES

### 🔴 CRITICAL #0: Classifier is Broken (NEW - HIGHEST PRIORITY)

**Issue:** Manual review of 25 boycott-flagged posts reveals precision ≈ 48-56% (target: ≥90%)

**Impact:** All downstream analysis is contaminated. Event counts, CAR analysis, and all findings are invalid.

**Evidence:**
- 10/25 flagged posts are false positives (spam, incidental mentions, meta-discourse)
- "Ban" pattern still matching despite documentation saying it was removed
- No spam filtering
- No contextual linkage requirement

**Fix Required:** Rebuild classifier (2 weeks) before any other fixes.

**See:** `CLASSIFIER_CRITICAL_ISSUE.md` and `REBUILD_PLAN.md`

---

### 🔴 CRITICAL #1: CAR Calculation Error

**Issue:** CAR is computed as sum of raw returns, not abnormal returns.

**Impact:** All CAR values are contaminated by market movements. Cannot interpret as boycott effects.

**Fix Required:**
1. Implement market model or market-adjusted returns
2. Compute AR = R - E[R]
3. Recalculate all CARs

### 🔴 CRITICAL #2: Invalid "News-Backed" Definition

**Issue:** "News-backed" measures temporal co-occurrence, not boycott-related news coverage.

**Impact:** The entire "news-backed vs social-only" comparison is meaningless. 0% of "news-backed" events have actual boycott-related news.

**Fix Required:**
1. Implement text-filtered definition
2. Recalculate "news-backed" flag
3. Expect dramatic reduction in "news-backed" sample size

### 🔴 CRITICAL #3: Confounds Not Excluded

**Issue:** Earnings announcements, meme-stock activity, and other corporate news contaminate event windows.

**Impact:** Large CARs (positive and negative) may be driven by non-boycott factors.

**Fix Required:**
1. Obtain earnings calendar
2. Exclude events with earnings in [-5, +5] window
3. Flag high-volatility events for manual review
4. Recalculate statistics

---

## RECOMMENDED FIXES (Prioritized)

### Priority 0: Rebuild Classifier (NEW - HIGHEST PRIORITY)

**Status:** 🔴 **STOP - DO NOT PROCEED WITH OTHER FIXES UNTIL THIS IS DONE**

**Why:** All downstream analysis is built on contaminated data. Fixing calculations on bad data is pointless.

**Timeline:** 2 weeks
- Days 1-2: Fix classifier patterns
- Days 3-4: Re-run ETL
- Day 5: Re-validate
- Week 2: Re-run event detection and analysis
- Then: Proceed with calculation fixes

**See:** `REBUILD_PLAN.md` for detailed steps

---

### Priority 1: Fix CAR Calculation
1. Implement market-adjusted returns
2. Recalculate all CARs
3. Verify with unit tests

### Priority 2: Fix "News-Backed" Definition
1. Implement text-filtered definition
2. Recalculate "news-backed" flag
3. Document new sample sizes

### Priority 3: Exclude Confounds
1. Obtain earnings calendar
2. Implement exclusion rules
3. Recalculate statistics

### Priority 4: Re-run All Analysis
1. Recompute all statistics
2. Re-run statistical tests
3. Update all findings documents

---

## CLEAN SAMPLE DEFINITION (Proposed)

**Inclusion Criteria:**
1. Minimum boycott mentions: 50 (already implemented)
2. Earnings exclusion: Drop events with earnings in [-5, +5] window
3. News-backed definition: Text-filtered (contains boycott terms)
4. High-volatility exclusion: Flag |CAR| > 10% for manual review

**Expected Sample Size:**
- Original events: ~107
- After min mentions: ~88
- After earnings exclusion: ~60-70 (estimated)
- After text-filtered news-backed: ~5-10 "news-backed" (estimated)
- Final sample: ~60-70 events total

---

## NEXT STEPS

1. **Immediate:** Fix CAR calculation (Priority 1)
2. **Immediate:** Fix "news-backed" definition (Priority 2)
3. **Short-term:** Obtain earnings calendar and exclude confounds (Priority 3)
4. **Short-term:** Re-run all analysis with fixed data (Priority 4)
5. **Medium-term:** Re-write paper with corrected findings

---

## APPENDIX: Code Locations

- CAR calculation: `src/boycott_risk/models/event_study.py::compute_car()`
- Event definitions: `src/boycott_risk/features/event_definitions.py::build_boycott_events_all_brands()`
- News-backed definition: Embedded in event definitions SQL query
- Classifier: Applied during ETL (not in database)

---

**END OF AUDIT REPORT**

