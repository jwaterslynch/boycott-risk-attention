# 2021 Directory Duplicate Resolution

**Date:** 2025-01-XX  
**Step:** 1.2a - Resolve 2021 directory duplicates

---

## FINDINGS

### File Size Comparison

**2021 vs 2021_ss:**
- ✅ **IDENTICAL** file sizes for all brands
- ✅ **SAME** URLs in sampled rows
- ✅ **SAME** content (just different date format: `2021/03/05` vs same)
- **Conclusion:** `2021_ss` is a duplicate of `2021`

**2021 vs 2021_py:**
- ⚠️ **DIFFERENT file sizes** for all brands
- ✅ **SAME** URLs in sampled rows
- ⚠️ **DIFFERENT date format:** `2021/03/05` (2021) vs `03-05-21` (2021_py)
- ⚠️ **SUSPICIOUS:** All brands have exactly 141,582 rows in 2021_py
- **Conclusion:** `2021_py` appears to be a processed/exported version, possibly consolidated

---

## KEY OBSERVATIONS

### 1. Date Format Differences

- **2021 / 2021_ss:** `2021/03/05` (YYYY/MM/DD)
- **2021_py:** `03-05-21` (MM-DD-YY)

This suggests `2021_py` was processed/exported with different date formatting.

### 2. Row Count Anomaly

**2021_py has 141,582 rows for ALL brands:**
- Starbucks: 141,582
- Chipotle: 141,582
- Wendy: 141,582
- Krispy Kreme: 141,582
- Deliveroo: 141,582

**This is suspicious** - why would all brands have identical row counts?

**Hypothesis:** `2021_py` might be:
- A consolidated file (all brands in one file, duplicated across brand CSVs)
- A processed export with different structure
- A working copy created during analysis

### 3. File Modification Dates

- **2021:** Modified 2025-10-11 (most recent)
- **2021_ss:** Modified 2025-10-11 (same as 2021)
- **2021_py:** Modified 2025-09-27 (earlier)

**2021** appears to be the most recent/canonical version.

---

## CRITICAL FINDING: 2021_py Data Issue

### Row Count Comparison

| Brand | 2021 Rows | 2021_py Rows | Difference |
|-------|-----------|--------------|------------|
| Starbucks | 141,582 | 141,582 | ✓ Match |
| Chipotle | 37,188 | 141,582 | ✗ +104,394 |
| Wendy | 67,477 | 141,582 | ✗ +74,105 |
| Krispy Kreme | 409 | 141,582 | ✗ +141,173 |
| Deliveroo | 12,996 | 141,582 | ✗ +128,586 |

**⚠️ CRITICAL:** All brands in `2021_py` have exactly 141,582 rows (Starbucks count).

**This suggests:**
- `2021_py` files may contain duplicates
- Or `2021_py` was created incorrectly (padded with Starbucks data?)
- Or `2021_py` is a processed/exported version with data quality issues

---

## RECOMMENDATION

### ✅ Use `2021` Directory (Original) - CONFIRMED

**Rationale:**
1. ✅ Most recent modification date
2. ✅ Brand-specific row counts (realistic)
3. ✅ Standard date format
4. ✅ Matches `2021_ss` (confirmed duplicate)
5. ✅ No data quality issues observed

### ✅ Ignore `2021_ss` (Duplicate) - CONFIRMED

**Rationale:**
1. ✅ Identical to `2021` in all respects
2. ✅ No additional value
3. ✅ Likely a backup/working copy

### ❌ DO NOT USE `2021_py` - CONFIRMED

**Rationale:**
1. ❌ Suspicious identical row counts (141,582 for ALL brands)
2. ❌ Contains significantly more rows than original (likely duplicates or data corruption)
3. ❌ Different date format suggests processing/export issues
4. ❌ Data quality cannot be trusted

**Action:** Exclude `2021_py` from ETL process entirely.

### Evidence of Duplication

**Chipotle Example:**
- `2021`: 37,188 unique URLs
- `2021_py`: 37,188 unique URLs (same URLs)
- `2021_py`: 141,582 total rows (3.8x more rows than unique URLs)
- **Duplicate URLs in first 50k rows:** 12,812

**Conclusion:** `2021_py` contains the same data as `2021` but with massive duplication. The files were likely padded/repeated to reach 141,582 rows (Starbucks count) for all brands.

---

## DECISION

**For ETL/Processing:**
- **Primary:** Use `2021` directory
- **Ignore:** `2021_ss` (duplicate)
- **Investigate:** `2021_py` before using (check if consolidated)

**For Deduplication:**
- When loading data, only load from `2021` (not `2021_ss`)
- Check `2021_py` structure before including

---

## NEXT STEPS

1. ✅ Resolved: Use `2021` as primary source
2. ⏳ Investigate `2021_py` structure (is it consolidated?)
3. ⏳ Proceed with Step 1.2 (identify text field) - already done
4. ⏳ Proceed with Step 1.3 (check for nulls)

---

**END OF DUPLICATE RESOLUTION**

