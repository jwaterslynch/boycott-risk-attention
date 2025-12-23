# Questions Before Starting Phase 2

**Date:** 2025-01-XX  
**Purpose:** Confirm data locations and preferences before building ETL pipeline

---

## QUESTIONS

### 1. RavenPack Data Location

**For Phase 4 (Layer 3 - Event Flags):**

Where are the RavenPack exports stored?

**Options:**
- A) `/Volumes/Jules Hardrive/data/ravenpack/` (from config)
- B) Different location?
- C) Need to pull via API?

**Current config shows:** `raw_dir: "/Volumes/Jules Hardrive/data/ravenpack"`

**Files needed:**
- Events for brands: Starbucks (3CBA2A), Chipotle (A63820), Wendy (71E2EF), Krispy Kreme (88B4EB), Deliveroo (0CEEE2)
- Date range: 2020-2024
- Format: CSV or Parquet?

---

### 2. Refinitiv Data Location

**For Phase 5 (Layer 4 - Returns):**

Where are the daily returns stored?

**Options:**
- A) Already in `data/processed/returns_brand_day.parquet` (use existing)
- B) Need to pull via Refinitiv API?
- C) Different location?

**Current status:** `returns_brand_day.parquet` exists with:
- Brands: Chipotle (CMG.N), Starbucks (SBUX.OQ), Wendy (WEN.OQ), Krispy Kreme (DNUT.OQ), Tesla (TSLA.OQ)
- Date range: 2019-01-02 to 2025-11-24
- Missing: Market index (S&P 500 - .SPX)

**Questions:**
- Use existing returns file?
- Need to fetch market index (S&P 500)?
- Need to add Deliveroo returns (ROO.L)?

---

### 3. Deliveroo Inclusion Decision

**Current decision:** Exclude Deliveroo (UK-listed, no returns data, would need FTSE index)

**Confirm:**
- A) Exclude Deliveroo (US-only analysis, S&P 500 market index)
- B) Include Deliveroo (need FTSE 100/250 index, more complex)

**Recommendation:** Exclude for now (simpler, cleaner analysis)

---

### 4. Output Format Preference

**For Layer 1 and Layer 2 files:**

- A) Parquet only (efficient, smaller files)
- B) Parquet + CSV (CSV for inspection, Parquet for analysis)
- C) CSV only (not recommended - large files)

**Recommendation:** Parquet + CSV (best of both worlds)

---

## CURRENT STATUS

**Phase 1:** ✅ Complete
- Data inventory done
- 2021 duplicates resolved
- Data quality checked (excellent - 0% missing on critical fields)

**Ready for Phase 2:** ✅ Yes (pending your answers above)

---

## RECOMMENDED ANSWERS

Based on current setup:
1. **RavenPack:** Use `/Volumes/Jules Hardrive/data/ravenpack/` (from config)
2. **Refinitiv:** Use existing `returns_brand_day.parquet`, fetch S&P 500 separately
3. **Deliveroo:** Exclude (US-only, simpler)
4. **Output:** Parquet + CSV (both formats)

**If you agree with these, I can proceed immediately.**

---

**Please confirm answers to proceed with Phase 2.**

