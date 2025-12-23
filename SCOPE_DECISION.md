# Scope Decision: Deliveroo and Tesla

**Date:** 2025-01-XX  
**Purpose:** Document decision on brand inclusion for market-adjusted CAR analysis

---

## CURRENT STATUS

### Deliveroo (ROO.L - UK-listed)
- **Boycott events:** 17 events detected
- **Returns data:** ❌ **NOT in `returns_brand_day.parquet`**
- **Cleaned CAR:** 3 events with **`<NA>` CAR values** (calculation failed - no returns data)
- **Market index needed:** FTSE 100 or FTSE 250 (UK index)
- **Status:** Already effectively excluded (CARs cannot be computed)

### Tesla (TSLA.OQ - US-listed)
- **Boycott events:** 0 events (news-only boundary condition)
- **Returns data:** ✅ Present in `returns_brand_day.parquet`
- **Cleaned CAR:** Not applicable (no events to compute CARs for)
- **Market index needed:** S&P 500 (US index)

---

## DECISION

### Recommendation: **Drop Deliveroo from CAR Analysis**

**Rationale:**
1. **No returns data:** Deliveroo (ROO.L) is not in the returns file, so CARs cannot be computed properly anyway
2. **Market index complexity:** Would require FTSE 100/250 for UK-listed stock, adding complexity
3. **Small sample:** Only 3 events in cleaned CAR (out of 17 total)
4. **All social-only:** 0% news-backed events (17/17 are social-only)
5. **Simplification:** Keeps analysis in single market environment (US-listed stocks only)

### Tesla: **Already Excluded**

**Status:** Tesla has 0 boycott events, so it's already excluded from CAR analysis. No action needed.

---

## FINAL SAMPLE

### Brands Included (US-listed, S&P 500 market index)
1. **Chipotle** (CMG.N) - 38 events → ~X in cleaned sample
2. **Starbucks** (SBUX.OQ) - 24 events → 24 in cleaned sample
3. **Wendy's** (WEN.OQ) - 26 events → 21 in cleaned sample
4. **Krispy Kreme** (DNUT.OQ) - 2 events → ~X in cleaned sample

**Total:** ~48 events (after cleaning) from 4 US-listed brands

### Brands Excluded
1. **Deliveroo** (ROO.L) - UK-listed, no returns data, dropped
2. **Tesla** (TSLA.OQ) - No boycott events, boundary condition only

---

## IMPLEMENTATION

### Market Index
- **Use S&P 500 only** (`.SPX` RIC)
- **Date range:** Match existing returns data (2019-01-01 to 2024-12-31)
- **Source:** Refinitiv API (preferred) or Yahoo Finance (fallback)

### Code Changes
1. **Explicitly filter Deliveroo** from event list before computing CARs
   - Currently: 3 Deliveroo events have `<NA>` CARs (no returns data)
   - Action: Drop these events explicitly
2. Filter event list to exclude Tesla (already excluded - no events)
3. Use S&P 500 for all market-adjusted calculations
4. Document exclusion in methods section

### Current Cleaned CAR Status
- **Deliveroo:** 3 events with `<NA>` CARs (no returns data) → **Drop these**
- **Starbucks:** 24 events with valid CARs
- **Wendy's:** 21 events with valid CARs
- **Total after Deliveroo exclusion:** 45 events (from 2 brands)

### Files to Update
- `src/boycott_risk/models/event_study.py` - Add brand filter
- `scripts/fix_and_recalculate_car.py` - Exclude Deliveroo
- Documentation - Note Deliveroo exclusion

---

## ROBUSTNESS CHECK (Future)

If needed later, Deliveroo can be added back with:
1. Fetch Deliveroo returns (ROO.L) from Refinitiv
2. Fetch FTSE 100 or FTSE 250 returns
3. Compute market-adjusted CARs using UK index
4. Compare results to US-only sample

**For now:** Keep it simple - US-listed stocks only, S&P 500 market index.

---

## VERIFICATION

Before proceeding with Day 1 implementation:

- [x] Confirm Deliveroo has no returns data
- [x] Confirm Tesla has no boycott events
- [x] Document exclusion decision
- [ ] Update code to explicitly filter Deliveroo
- [ ] Update documentation to note exclusion

---

**END OF SCOPE DECISION DOCUMENT**

