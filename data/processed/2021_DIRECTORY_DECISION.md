# 2021 Directory Decision

**Date:** 2025-01-XX  
**Status:** ✅ RESOLVED

---

## FINAL DECISION

### ✅ USE: `2021` Directory

**This is the canonical source for 2021 data.**

**Rationale:**
- Most recent modification date
- Realistic brand-specific row counts
- No duplicates detected
- Standard date format
- Confirmed identical to `2021_ss` (validated duplicate)

---

### ❌ EXCLUDE: `2021_ss` Directory

**This is a duplicate of `2021`.**

**Rationale:**
- Identical file sizes for all brands
- Same URLs and content
- No additional value
- Likely a backup/working copy

---

### ❌ EXCLUDE: `2021_py` Directory

**This contains duplicated data and cannot be trusted.**

**Evidence:**
- All brands have exactly 141,582 rows (suspicious)
- Chipotle: 37,188 unique URLs but 141,582 total rows (3.8x duplication)
- 12,812 duplicate URLs found in first 50k rows
- Different date format suggests processing/export issues

**Conclusion:** `2021_py` appears to be a processed/exported version with data quality issues. Do not use.

---

## IMPLEMENTATION

**For ETL/Data Processing:**

1. **Load from these directories only:**
   - `2020 (1)`
   - `2021` ✅ (NOT 2021_py, NOT 2021_ss)
   - `2022`
   - `Brandwatch 2023`

2. **Exclude these directories:**
   - `2021_py` ❌
   - `2021_ss` ❌

3. **Deduplication:**
   - Will still need to deduplicate across year directories
   - But `2021_py` and `2021_ss` should not be included in deduplication process

---

## SUMMARY

| Directory | Status | Use? | Reason |
|-----------|--------|------|--------|
| `2021` | ✅ Canonical | YES | Original, clean data |
| `2021_ss` | ❌ Duplicate | NO | Identical to 2021 |
| `2021_py` | ❌ Corrupted | NO | Contains duplicates |

---

**Decision finalized. Ready to proceed with Step 1.3 (nulls check) using only `2021` directory.**

