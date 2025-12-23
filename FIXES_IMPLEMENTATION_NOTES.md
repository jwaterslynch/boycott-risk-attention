# Fixes Implementation Notes

**Date:** 2025-01-XX  
**Purpose:** Quick reference for implementing critical fixes

---

## KEY CORRECTIONS FROM REVIEW

### 1. SQL Syntax Fix (DuckDB)

**Issue:** `LIKE ANY` is PostgreSQL syntax, not DuckDB

**Corrected SQL (DuckDB-compatible):**
```sql
WHERE lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycott%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotting%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotted%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%protest%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%backlash%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%consumer action%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%calls to boycott%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%withhold%'
   OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%refrain from buying%'
```

**Alternative:** Use `regexp_matches()` with a single pattern if preferred.

---

## BRAND SCOPE DECISION

### Deliveroo (ROO.L - UK-listed)
- **Status:** ❌ **EXCLUDED**
- **Reason:** No returns data in `returns_brand_day.parquet`
- **Evidence:** 3 Deliveroo events in cleaned CAR all have `<NA>` CAR values
- **Decision:** Drop Deliveroo explicitly (would need FTSE index anyway)

### Tesla (TSLA.OQ - US-listed)
- **Status:** ✅ **Already excluded**
- **Reason:** 0 boycott events (news-only boundary condition)
- **Action:** No action needed

### Final Sample (US-listed, S&P 500 market index)
- Chipotle (CMG.N)
- Starbucks (SBUX.OQ)
- Wendy's (WEN.OQ)
- Krispy Kreme (DNUT.OQ)

**Total:** ~45 events after excluding Deliveroo (currently 48 - 3 Deliveroo = 45)

## MARKET INDEX DATA STATUS

### Current Status
✅ **Verified:** Market index returns are NOT in the repository
- `data/processed/returns_brand_day.parquet` contains only individual stock returns
- RICs present: `['CMG.N', 'DNUT.OQ', 'SBUX.OQ', 'TSLA.OQ', 'WEN.OQ']`
- No market index (e.g., `.SPX` for S&P 500)
- **Decision:** Use S&P 500 only (all remaining brands are US-listed)

### Action Required
**Fetch S&P 500 returns:**
- **RIC:** `.SPX` (S&P 500)
- **Source Options:**
  1. **Refinitiv API** (preferred if available)
     - Use existing `RefinitivClient` in `src/boycott_risk/refinitiv/api_client.py`
     - Similar to how individual stocks are fetched in `prices.py`
  2. **Yahoo Finance** (alternative)
     - Use `yfinance` library or similar
     - Symbol: `^GSPC` or `SPY`
  3. **FRED** (Federal Reserve Economic Data)
     - Alternative source for economic data

### Implementation
Create function in `src/boycott_risk/refinitiv/prices.py`:
```python
def fetch_market_index_returns(
    ric: str = ".SPX",  # S&P 500
    start_date: str | datetime = "2019-01-01",
    end_date: str | datetime | None = None,
    app_key: str | None = None,
) -> pd.DataFrame:
    """Fetch market index returns (e.g., S&P 500)."""
    # Similar to build_daily_returns_panel but for single index
    # Returns DataFrame with: date, close, ret, ret_simple
```

---

## FILE VERSIONING STRATEGY

**Critical:** Don't overwrite original files - preserve evidence of bugs

### Naming Convention
- Original: `car.parquet`, `car_cleaned.parquet`
- New (market-adjusted): `car_market_adjusted.parquet`
- Versioned: `car_v2.parquet`
- If applicable: `events_with_car_v2.parquet`

### Why This Matters
1. **Comparison:** Can compare before/after to document the fix
2. **Reproducibility:** Original data preserved for audit trail
3. **Evidence:** Shows the bug existed and was fixed

---

## EXECUTION ORDER (REVISED)

### Day 1 (4-5 hours): Market-Adjusted CAR
1. ✅ **Exclude Deliveroo and Tesla:**
   - Filter event list to remove Deliveroo (no returns data, CARs are `<NA>`)
   - Tesla already excluded (no events)
   - Final sample: US-listed stocks only
2. ✅ Obtain market index returns (S&P 500 only)
   - Check Refinitiv API for `.SPX`
   - Or use Yahoo Finance as fallback
   - Save to `data/processed/market_returns.parquet`
3. ✅ Modify `compute_car()` in `src/boycott_risk/models/event_study.py`
   - Add `market_returns: pd.DataFrame` parameter
   - Merge market returns with event windows
   - Compute: `ar = ret - market_ret`
   - Sum `ar` over window to get CAR
3. ✅ Run unit test with toy example
   - Verify CAR = 0 when stock moves perfectly with market
4. ✅ Verify unit test passes

### Day 2 (3-4 hours): Text-Filtered News-Backed
1. ✅ Fix SQL in `src/boycott_risk/features/event_definitions.py`
   - Use DuckDB OR syntax (not LIKE ANY)
   - Update `build_boycott_events_all_brands()` function
2. ✅ Run query to count boycott-related RavenPack events
3. ✅ Regenerate `news_backed` flag for all events
4. ✅ Document: "Original 64 news-backed → X text-filtered news-backed"

### Day 3 (3-4 hours): Recalculation & Verification
1. ✅ Recalculate all CARs with market-adjusted method
2. ✅ Save to new filenames (don't overwrite)
3. ✅ Regenerate all summary statistics
4. ✅ Spot-check 5 events against Yahoo Finance
5. ✅ Document new findings

---

## KEY FILES TO MODIFY

### Priority 1: CAR Calculation
- `src/boycott_risk/models/event_study.py`
  - Function: `compute_car()`
  - Add market returns parameter
  - Implement market-adjusted calculation

- `src/boycott_risk/refinitiv/prices.py`
  - Add function: `fetch_market_index_returns()`
  - Or extend `build_daily_returns_panel()` to include market index

- `scripts/fix_and_recalculate_car.py`
  - Update to use market-adjusted method
  - Or create: `scripts/recalculate_car_market_adjusted.py`

### Priority 2: News-Backed Definition
- `src/boycott_risk/features/event_definitions.py`
  - Function: `build_boycott_events_all_brands()`
  - Update SQL query (DuckDB OR syntax)
  - Add text filtering for boycott terms

- `scripts/fix_and_recalculate_car.py`
  - Update to use new news-backed definition
  - Or create: `scripts/recalculate_news_backed.py`

---

## VALIDATION CHECKLIST

### Market-Adjusted CAR
- [ ] Unit test passes (CAR = 0 when stock moves with market)
- [ ] Market returns data covers full date range
- [ ] All events recalculated
- [ ] New files saved (not overwriting originals)
- [ ] Comparison document created (before/after)

### Text-Filtered News-Backed
- [ ] SQL query runs without errors (DuckDB syntax)
- [ ] Boycott-related events identified correctly
- [ ] Starbucks Gaza NOT flagged as news-backed (earnings only)
- [ ] Sample size documented (original vs. new)
- [ ] Manual validation on 5-10 events

### Overall
- [ ] All statistics recalculated
- [ ] Spot-checks completed (5 random events)
- [ ] Documentation updated
- [ ] Findings documents revised

---

## QUESTIONS TO RESOLVE

### Before Starting Implementation

1. **Market Index Data:**
   - ✅ Does Refinitiv API support fetching `.SPX`?
   - ✅ If not, should we use Yahoo Finance?
   - ✅ What date range is needed? (Check existing returns data)

2. **Earnings Calendar:**
   - ⚠️ Do we have earnings announcement dates?
   - ⚠️ If not, where to source them?
   - ⚠️ Is this in Refinitiv data but not processed?

3. **Database Confirmation:**
   - ✅ Confirmed: Using DuckDB (not PostgreSQL)
   - ✅ SQL syntax corrected in documentation

---

## UNIT TEST EXAMPLE

**Toy Example (from CALCULATION_VERIFICATION.md):**
- Stock prices: [100, 102, 100, 103, 101] (days -2 to +2)
- Market prices: [1000, 1010, 1005, 1015, 1010]

**Expected Results:**
- Current (flawed): CAR = sum(R_it) = 1.00% ❌
- Correct (market-adjusted): CAR = sum(R_it - R_mt) = 0.00% ✅

**When stock moves perfectly with market, abnormal return should be zero.**

---

**END OF IMPLEMENTATION NOTES**

