# Recommended Fixes: Prioritized List of Fixes Needed Before Analysis

**Date:** 2025-01-XX  
**Purpose:** Actionable list of fixes required to proceed with analysis

---

## PRIORITY 1: CRITICAL METHODOLOGICAL FIXES

### Fix 1.1: Implement Market-Adjusted CAR Calculation

**Issue:** CAR is computed as sum of raw returns, not abnormal returns.

**Impact:** All CAR values are contaminated by market movements. Cannot interpret as boycott effects.

**Steps:**
1. **Exclude Deliveroo and Tesla:**
   - Deliveroo: UK-listed (ROO.L), no returns data, CARs are `<NA>` → Drop
   - Tesla: No boycott events, boundary condition only → Already excluded
   - **Final sample:** US-listed stocks only (Chipotle, Starbucks, Wendy's, Krispy Kreme)

2. Obtain market index returns (S&P 500 only):
   - Source: Refinitiv (RIC: `.SPX`), Yahoo Finance, or FRED
   - Format: Daily returns, same date range as stock returns (2019-01-01 to 2024-12-31)
   - File: `data/processed/market_returns.parquet`
   - **Status:** Market index data NOT currently in repository - needs to be fetched
   - **Note:** Using S&P 500 only (all remaining brands are US-listed)

2. Modify `compute_car()` function:
   - Location: `src/boycott_risk/models/event_study.py`
   - Add parameter: `market_returns: pd.DataFrame`
   - Merge market returns with event windows
   - Compute: `ar = ret - market_ret`
   - Sum `ar` over window to get CAR

3. Recalculate all CARs:
   - Run on all events
   - Save to `data/processed/car_market_adjusted.parquet` (NEW filename - don't overwrite original)
   - Also save as `data/processed/car_v2.parquet` for versioning
   - Compare to original CARs to document the fix

4. Unit test:
   - Test with toy example (known values)
   - Verify market-adjusted CAR = 0 when stock moves with market

**Estimated Time:** 4-6 hours

**Files to Modify:**
- `src/boycott_risk/models/event_study.py` - Modify `compute_car()` function
- `src/boycott_risk/refinitiv/prices.py` - Add function to fetch market index
- `scripts/fix_and_recalculate_car.py` - Update to use market-adjusted method
- Or create new script: `scripts/recalculate_car_market_adjusted.py`

**Dependencies:**
- Market returns data (S&P 500) - **NOT CURRENTLY IN REPO - NEEDS TO BE FETCHED**
- Refinitiv API access (or Yahoo Finance as alternative)

---

### Fix 1.2: Implement Text-Filtered "News-Backed" Definition

**Issue:** "News-backed" measures temporal co-occurrence, not boycott-related news coverage.

**Impact:** Entire "news-backed vs social-only" comparison is meaningless. 0% of "news-backed" events have actual boycott-related news.

**Steps:**
1. Modify `build_boycott_events_all_brands()` function:
   - Location: `src/boycott_risk/features/event_definitions.py`
   - Add text filtering to RavenPack join
   - Filter for boycott-related terms in `TITLE` and `EVENT_TEXT`

2. Boycott-related terms to match:
   - `boycott`, `boycotting`, `boycotted`
   - `protest`, `backlash`
   - `consumer action`, `calls to boycott`
   - `withhold purchases`, `refrain from buying`
   - `#boycott` (hashtag)

3. Update SQL query (DuckDB syntax - use OR conditions, not LIKE ANY):
   ```sql
   WITH boycott_news AS (
       SELECT 
           brand,
           DATE_TRUNC('week', timestamp_utc) as week_start,
           COUNT(*) as boycott_rp_events
       FROM ravenpack_events
       WHERE lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycott%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotting%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotted%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%protest%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%backlash%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%consumer action%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%calls to boycott%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%withhold%'
          OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%refrain from buying%'
       GROUP BY brand, week_start
   )
   LEFT JOIN boycott_news rp ON events.brand = rp.brand 
       AND events.week_start = rp.week_start
   
   news_backed = CASE WHEN rp.boycott_rp_events > 0 THEN TRUE ELSE FALSE END
   ```
   
   **Note:** DuckDB doesn't support `LIKE ANY` (PostgreSQL syntax). Use OR conditions or `regexp_matches()` for a single pattern.

4. Recalculate "news-backed" flag:
   - Run on all events
   - Document new sample sizes
   - Compare to original counts

5. Validation:
   - Manually check 5-10 "news-backed" events
   - Verify headlines contain boycott-related terms
   - Check Starbucks Gaza (should NOT be news-backed if only earnings)

**Estimated Time:** 3-4 hours

**Files to Modify:**
- `src/boycott_risk/features/event_definitions.py` - Update SQL query in `build_boycott_events_all_brands()`
- `scripts/fix_and_recalculate_car.py` - Update to use new news-backed definition
- Or create new script: `scripts/recalculate_news_backed.py`

**Dependencies:**
- None (uses existing RavenPack data)
- **Note:** SQL syntax must be DuckDB-compatible (use OR, not LIKE ANY)

---

## PRIORITY 2: CONFOUND EXCLUSIONS

### Fix 2.1: Exclude Earnings Announcements

**Issue:** Earnings announcements contaminate event windows (e.g., Starbucks Gaza +8.1% was earnings beat).

**Impact:** Large CARs (positive and negative) may be driven by earnings, not boycotts.

**Steps:**
1. Obtain earnings calendar:
   - Source: Refinitiv, company investor relations, or external data provider
   - Format: `brand`, `earnings_date`
   - File: `data/processed/earnings_calendar.parquet`

2. Implement exclusion rule:
   - For each event, check if earnings falls within `[event_date - 5, event_date + 5]`
   - Flag events with earnings in window
   - Exclude from analysis (or create separate "confounded" category)

3. Recalculate statistics:
   - Count excluded events
   - Recompute mean/median CAR for clean sample
   - Document exclusion rate

**Estimated Time:** 2-3 hours (if earnings data available)

**Files to Create/Modify:**
- `data/processed/earnings_calendar.parquet` (new)
- `scripts/exclude_confounds.py` (new)
- `scripts/fix_and_recalculate_car.py` (update)

**Dependencies:**
- Earnings announcement dates

---

### Fix 2.2: Flag High-Volatility Events

**Issue:** Extreme price movements may be driven by non-boycott factors (meme stocks, macro shocks, etc.).

**Impact:** Outliers may drive mean CAR (e.g., Wendy's -22.3% was meme-stock crash).

**Steps:**
1. Compute volatility metrics:
   - For each event, compute `|CAR|` and `std(CAR)` across all events
   - Flag events with `|CAR| > 3 * std(CAR)` or `|CAR| > 10%`

2. Manual review:
   - For each flagged event, check news/context
   - Identify non-boycott causes (meme stocks, earnings, M&A, etc.)
   - Exclude or document as confounded

3. Recalculate statistics:
   - With and without high-volatility events
   - Document impact on results

**Estimated Time:** 2-3 hours

**Files to Create/Modify:**
- `scripts/flag_high_volatility_events.py` (new)
- `scripts/fix_and_recalculate_car.py` (update)

**Dependencies:**
- None (uses existing CAR data)

---

## PRIORITY 3: VALIDATION AND SENSITIVITY

### Fix 3.1: Classifier False Negative Sampling

**Issue:** Classifier recall is unknown. May miss subtle boycott discourse.

**Steps:**
1. Select known boycott periods:
   - Starbucks Gaza (Oct 2023)
   - Other high-boycott-mention weeks

2. Sample false negatives:
   - Query: Posts mentioning brand but NOT flagged by classifier
   - Sample 20-30 posts per period
   - Manually review: Are there obvious misses?

3. Compute recall:
   - True positives / (True positives + False negatives)
   - Document findings

4. Refine classifier if needed:
   - Add patterns for common misses
   - Re-run ETL if changes made

**Estimated Time:** 3-4 hours

**Files to Create:**
- `scripts/sample_false_negatives.py` (new)

**Dependencies:**
- Access to raw Brandwatch CSVs (full text)

---

### Fix 3.2: Event Detection Sensitivity Analysis

**Issue:** 90th percentile threshold is arbitrary. May miss smaller events or include spurious spikes.

**Steps:**
1. Test multiple thresholds:
   - 85th percentile
   - 90th percentile (current)
   - 95th percentile

2. Compare results:
   - Event counts by threshold
   - Event characteristics (mentions, share)
   - CAR distributions

3. Document threshold choice:
   - Rationale for selected threshold
   - Sensitivity of results to threshold

**Estimated Time:** 2-3 hours

**Files to Create/Modify:**
- `scripts/sensitivity_analysis_event_detection.py` (new)

**Dependencies:**
- None (uses existing data)

---

## PRIORITY 4: RECALCULATION AND VERIFICATION

### Fix 4.1: Recalculate All Statistics

**Issue:** After fixes, all statistics need recalculation.

**Steps:**
1. Run all fixes in sequence:
   - Market-adjusted CAR calculation
   - Text-filtered news-backed definition
   - Confound exclusions

2. Recompute statistics:
   - Mean/median CAR (all events)
   - Mean/median CAR (news-backed vs social-only)
   - Distribution statistics (quantiles, skewness, kurtosis)
   - Statistical tests (t-tests, confidence intervals)

3. Update all findings documents:
   - `CAR_ANALYSIS_SUMMARY.md`
   - `COMBINED_PANEL_ANALYSIS.md`
   - Any other summary documents

**Estimated Time:** 2-3 hours

**Files to Create/Modify:**
- `scripts/recalculate_all_statistics.py` (new)
- All summary documents

**Dependencies:**
- All Priority 1 and 2 fixes completed

---

### Fix 4.2: Five Random Event Spot-Checks

**Issue:** Need to verify CAR calculations against external sources.

**Steps:**
1. Select 5 random events:
   - 1 large positive CAR
   - 1 large negative CAR
   - 1 near-zero CAR
   - 2 medium events

2. For each event:
   - Verify stock prices against Yahoo Finance / Refinitiv
   - Verify market prices (S&P 500)
   - Hand-calculate CAR using market-adjusted method
   - Compare to stored CAR value
   - Document any discrepancies

3. Fix any calculation errors found

**Estimated Time:** 2-3 hours

**Files to Create:**
- `scripts/spot_check_car_calculations.py` (new)

**Dependencies:**
- Market-adjusted CAR calculation (Fix 1.1)

---

## IMPLEMENTATION ORDER

### Day 1 (4-5 hours): Market-Adjusted CAR
1. Obtain market index returns (S&P 500 from Refinitiv or Yahoo)
   - Use Refinitiv API to fetch `.SPX` (S&P 500 RIC)
   - Or use Yahoo Finance API/library
   - Save to `data/processed/market_returns.parquet`
2. Modify `compute_car()` to accept `market_returns` parameter
3. Implement: `ar = ret - market_ret`
4. Run unit test with toy example
5. Verify unit test passes (CAR = 0 when stock moves with market)

### Day 2 (3-4 hours): Text-Filtered News-Backed
1. Fix news-backed SQL (use DuckDB OR syntax, not LIKE ANY)
2. Run query to count boycott-related RavenPack events
3. Regenerate `news_backed` flag for all events
4. Document: "Original 64 news-backed → X text-filtered news-backed"

### Day 3 (3-4 hours): Recalculation & Verification
1. Recalculate all CARs with market-adjusted method
2. Save to new filenames (`car_market_adjusted.parquet`, `car_v2.parquet`)
3. Regenerate all summary statistics
4. Spot-check 5 events against Yahoo Finance
5. Document new findings

### Week 2: Additional Fixes & Validation
1. **Day 1:** Fix 2.1 (Earnings exclusions) - if data available
2. **Day 2:** Fix 2.2 (High-volatility flags)
3. **Day 3:** Fix 3.1 (False negative sampling)
4. **Day 4:** Fix 3.2 (Sensitivity analysis)
5. **Day 5:** Fix 4.1 (Final statistics) & Documentation

---

## ESTIMATED TOTAL TIME

**Critical Fixes (Priority 1-2):** 11-16 hours  
**Validation (Priority 3-4):** 9-13 hours  
**Total:** 20-29 hours (2.5-3.5 days of focused work)

---

## CHECKLIST

### Priority 1: Critical Methodological Fixes
- [ ] Fix 1.1: Market-adjusted CAR calculation
- [ ] Fix 1.2: Text-filtered news-backed definition

### Priority 2: Confound Exclusions
- [ ] Fix 2.1: Earnings exclusions (if data available)
- [ ] Fix 2.2: High-volatility flags

### Priority 3: Validation
- [ ] Fix 3.1: False negative sampling
- [ ] Fix 3.2: Sensitivity analysis

### Priority 4: Recalculation
- [ ] Fix 4.1: Recalculate all statistics
- [ ] Fix 4.2: Five random event spot-checks

### Documentation
- [ ] Update all findings documents
- [ ] Document new sample sizes
- [ ] Update methods section
- [ ] Create clean sample definition document

---

## IMPORTANT NOTES

### File Versioning
After fixes, save outputs with new filenames to preserve original data:
- `car_market_adjusted.parquet` (not `car.parquet`)
- `car_v2.parquet` (versioned)
- `events_with_car_v2.parquet` (if applicable)
- This allows comparison before/after and preserves evidence of the bug

### Market Index Data
**Current Status:** Market index returns are NOT in the repository.  
**Action Required:** Fetch S&P 500 returns (RIC: `.SPX`) using:
- Refinitiv API (preferred, if available)
- Yahoo Finance (alternative)
- FRED (Federal Reserve Economic Data)

**Check First:** Verify if Refinitiv data already includes market index by checking:
- `data/processed/returns_brand_day.parquet` - currently only has individual stocks
- Refinitiv API capabilities for index data

### SQL Syntax Note
**Database:** DuckDB (not PostgreSQL)  
**Issue:** `LIKE ANY` is PostgreSQL syntax, not supported in DuckDB  
**Solution:** Use OR conditions or `regexp_matches()` function

**Example (DuckDB-compatible):**
```sql
WHERE lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycott%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotting%'
   OR ...
```

---

**END OF RECOMMENDED FIXES DOCUMENT**

