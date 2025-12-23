# RavenPack Data Quality Audit Summary

**Date:** 2025-01-XX  
**Status:** ⚠️ Issues Found - Requires Resolution Before Use

---

## CRITICAL FINDINGS

### 1. Duplicate Document IDs
- **48,124 duplicate document IDs** across files
- This means the same event appears in multiple files
- **Impact:** Our "185 boycott-related events" count may be inflated by duplicates

### 2. Multiple Overlapping Files
- `events_5brands_2019_2024.csv` (16,456 rows)
- `events_all_brands_2019_2024.csv` (32,293 rows) - includes Microsoft
- `events_all_brands_2019_2025.csv` (45,041 rows) - includes Tesla, extends to 2025
- **Issue:** Which file should we use? They overlap significantly.

### 3. Combined Total (Before Deduplication)
- **Total events:** 93,893 rows
- **Our brands:** 76,317 events (but includes duplicates)
  - Starbucks: 21,140
  - Chipotle: 16,697
  - Wendy's: 8,055
  - Krispy Kreme: 4,811
  - Tesla: 25,614

---

## DATA QUALITY

### ✅ Good News
- **Key fields:** 0% nulls in TIMESTAMP_UTC, ENTITY_NAME, TITLE, EVENT_TEXT
- **Entity relevance:** Mean 98.92, all events ≥90 (high quality)
- **Date range:** 2019-01-02 to 2025-11-24 (covers our study period)

### ⚠️ Concerns
- **Duplicate document IDs:** 48,124 duplicates (51% of total)
- **File overlap:** Multiple files with same events
- **Column naming inconsistency:** Tesla file has lowercase column names

---

## EVENT TYPES

**Top event types (not boycott-related):**
1. stock-price: 12,744 events
2. earnings: 3,278 events
3. price-target: 2,458 events
4. analyst-ratings-change: 2,167 events
5. revenue: 2,006 events

**Boycott-related events:** Need to verify our keyword filtering is working correctly.

---

## RECOMMENDATIONS

### 1. **Deduplicate Before Use**
- Use `RP_DOCUMENT_ID` to remove duplicates
- Decide which file to use as canonical source
- **Recommendation:** Use `events_all_brands_2019_2025.csv` (most recent, complete)

### 2. **Verify Boycott Filtering**
- Our "185 boycott-related events" needs verification
- Check if duplicates are inflating the count
- Manually review sample of "boycott-related" events

### 3. **Re-run Linkage After Deduplication**
- Re-run `link_ravenpack.py` after deduplication
- Verify "19 news-backed days" count is accurate
- Check if news-backed events are actually boycott-related

---

## NEXT STEPS

1. **Deduplicate RavenPack data** using `RP_DOCUMENT_ID`
2. **Verify boycott keyword filtering** on deduplicated data
3. **Re-run RavenPack linkage** with clean data
4. **Validate "news-backed" flag** by manually reviewing sample events

---

## FILES TO CHECK

- `data/raw/ravenpack/events_all_brands_2019_2025.csv` - Recommended canonical source
- `src/etl/link_ravenpack.py` - Needs update to handle deduplication
- `data/processed/layer2_brand_day_panel.parquet` - May need re-linking after deduplication

---

**END OF RAVENPACK AUDIT SUMMARY**

