# Raw Data Inventory Summary

**Date:** 2025-01-XX  
**Step:** 1.1 - Count raw posts per brand-year

---

## OVERVIEW

**Total Files:** 30 brand-year CSV files  
**Total Rows:** 1,768,248 posts  
**Total File Size:** 4,974.84 MB (~5 GB)  
**Date Range:** 2019-12-31 to 2023-12-31  
**Full Text Available:** ✅ Yes (all 30 files)

---

## BY BRAND

| Brand | Total Rows | File Size (MB) | % of Total |
|-------|------------|----------------|------------|
| Starbucks | 794,509 | 3,148.78 | 45.0% |
| Wendy | 381,303 | 1,170.77 | 21.5% |
| Chipotle | 269,680 | 453.10 | 15.2% |
| Deliveroo | 180,093 | 166.77 | 10.2% |
| Krispy Kreme | 142,663 | 35.42 | 8.1% |

**Note:** Row counts include duplicates across year directories (see below).

---

## BY YEAR DIRECTORY

| Year Directory | Total Rows | File Size (MB) | Notes |
|----------------|------------|----------------|-------|
| 2021_py | 707,910 | 1,065.66 | ⚠️ Appears to be duplicate/consolidated |
| 2021 | 259,652 | 1,003.69 | Original 2021 data |
| 2021_ss | 259,652 | 1,003.69 | ⚠️ Duplicate of 2021? |
| 2022 | 187,110 | 699.57 | |
| 2020 (1) | 179,993 | 527.97 | |
| Brandwatch 2023 | 173,931 | 674.26 | |

**⚠️ ISSUE:** Multiple year directories for 2021:
- `2021` - Original data
- `2021_py` - Different row counts (likely consolidated/duplicate)
- `2021_ss` - Same row counts as `2021` (likely duplicate)

**Action Required:** Need to identify which 2021 directory to use, or deduplicate.

---

## DETAILED BREAKDOWN BY BRAND-YEAR

### Starbucks
| Year Dir | Rows | Size (MB) | Date Range |
|----------|------|-----------|------------|
| 2020 (1) | 133,367 | 374.37 | 2019-12-31 to 2020-12-31 |
| 2021 | 141,582 | 614.98 | 2020-12-31 to 2021-12-31 |
| 2021_py | 141,582 | 613.40 | 2020-12-31 to 2021-12-31 |
| 2021_ss | 141,582 | 614.98 | 2020-12-31 to 2021-12-31 |
| 2022 | 121,555 | 455.11 | 2021-12-31 to 2022-12-31 |
| Brandwatch 2023 | 114,841 | 475.94 | 2022-12-31 to 2023-12-31 |

### Wendy's
| Year Dir | Rows | Size (MB) | Date Range |
|----------|------|-----------|------------|
| 2020 (1) | 32,631 | 115.95 | 2019-12-31 to 2020-12-31 |
| 2021 | 67,477 | 251.13 | 2020-12-31 to 2021-12-31 |
| 2021_py | 141,582 | 261.08 | 2020-12-31 to 2021-12-31 |
| 2021_ss | 67,477 | 251.13 | 2020-12-31 to 2021-12-31 |
| 2022 | 38,144 | 162.45 | 2021-12-31 to 2022-12-31 |
| Brandwatch 2023 | 33,992 | 129.03 | 2022-12-31 to 2023-12-31 |

### Chipotle
| Year Dir | Rows | Size (MB) | Date Range |
|----------|------|-----------|------------|
| 2020 (1) | 10,384 | 27.59 | 2019-12-31 to 2020-12-31 |
| 2021 | 37,188 | 95.03 | 2021-01-01 to 2021-12-31 |
| 2021_py | 141,582 | 109.71 | 2021-01-01 to 2021-12-31 |
| 2021_ss | 37,188 | 95.03 | 2021-01-01 to 2021-12-31 |
| 2022 | 22,483 | 70.22 | 2021-12-31 to 2022-12-31 |
| Brandwatch 2023 | 20,855 | 55.52 | 2022-12-31 to 2023-12-31 |

### Deliveroo
| Year Dir | Rows | Size (MB) | Date Range |
|----------|------|-----------|------------|
| 2020 (1) | 3,525 | 9.71 | 2020-01-02 to 2020-12-31 |
| 2021 | 12,996 | 38.03 | 2021-01-01 to 2021-12-31 |
| 2021_py | 141,582 | 56.50 | 2021-01-01 to 2021-12-31 |
| 2021_ss | 12,996 | 38.03 | 2021-01-01 to 2021-12-31 |
| 2022 | 4,866 | 11.56 | 2022-01-02 to 2022-12-31 |
| Brandwatch 2023 | 4,128 | 12.94 | 2022-12-31 to 2023-12-31 |

### Krispy Kreme
| Year Dir | Rows | Size (MB) | Date Range |
|----------|------|-----------|------------|
| 2020 (1) | 86 | 0.35 | 2020-01-24 to 2020-12-27 |
| 2021 | 409 | 4.52 | 2021-01-19 to 2021-12-18 |
| 2021_py | 141,582 | 24.97 | 2021-01-19 to 2021-12-18 |
| 2021_ss | 409 | 4.52 | 2021-01-19 to 2021-12-18 |
| 2022 | 62 | 0.23 | 2022-01-07 to 2022-12-30 |
| Brandwatch 2023 | 115 | 0.83 | 2023-01-10 to 2023-12-27 |

---

## KEY FINDINGS

### ✅ What We Have
1. **Full Text Available:** All 30 files have "Full Text" column
2. **Date Column:** "Date" column in all files
3. **Date Range:** 2019-12-31 to 2023-12-31 (4 years)
4. **Complete Coverage:** All 5 brands across all years

### ⚠️ Issues Identified

1. **Duplicate Year Directories:**
   - `2021` vs `2021_py` vs `2021_ss`
   - `2021_py` has different row counts (likely consolidated)
   - `2021_ss` has same row counts as `2021` (likely duplicate)
   - **Action:** Need to identify which to use or deduplicate

2. **Row Count Discrepancies:**
   - `2021_py` has 141,582 rows for ALL brands (suspicious - likely consolidated/duplicate)
   - Other year directories have brand-specific row counts
   - **Action:** Investigate `2021_py` - may be a consolidated file

3. **Total Row Count:**
   - 1,768,248 rows includes duplicates across year directories
   - After deduplication, actual unique posts will be lower
   - **Action:** Deduplication needed (Step 2)

---

## DATA STRUCTURE

### Key Columns (Confirmed in All Files)
- ✅ **Full Text** - Complete post content
- ✅ **Date** - Post timestamp
- ✅ **Page Type** - Platform (Twitter, Reddit, etc.)
- ✅ **Url** - Source URL
- ✅ **Sentiment** - Brandwatch sentiment
- ✅ **Language** - Language code
- ✅ **Country Code** - Geographic location
- ✅ **Brand** - Brand name

### Additional Columns
- ~150 additional Brandwatch metadata columns
- Engagement metrics, author info, etc.

---

## NEXT STEPS

### Step 1.2: Identify Text Field and Key Columns
- ✅ Confirmed: "Full Text" is the text field
- ✅ Confirmed: "Date" is the date column
- ⏳ Need to: Check for nulls/missing data

### Step 2: Deduplicate
- ⚠️ **Critical:** Need to handle duplicate year directories first
- Then: Deduplicate posts across files

---

## FILES CREATED

- `data/processed/raw_data_inventory.csv` - Detailed inventory table
- `data/processed/RAW_DATA_INVENTORY_SUMMARY.md` - This summary

---

**END OF INVENTORY SUMMARY**

