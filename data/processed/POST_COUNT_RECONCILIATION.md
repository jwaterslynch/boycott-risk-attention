# Post Count Reconciliation Report

**Date:** 2025-01-XX  
**Purpose:** Reconcile difference between raw_data_inventory and data_quality_report

---

## SUMMARY

| Source | Total Posts | Status |
|--------|-------------|--------|
| Raw Data Inventory | 1,768,248 | Includes all directories |
| Data Quality Report | 800,686 | Canonical directories only |
| **Difference** | **967,562** | **54.7%** |

---

## EXPLANATION


**Excluded Directories Account For:** 967,562 posts

The following directories were excluded from the data quality check (as per 2021 duplicate resolution):
- `2021_py`: 707,910 posts
- `2021_ss`: 259,652 posts

**Remaining Difference:** 0 posts

This small difference is likely due to:
- Rounding in aggregation
- Different counting methods (chunked vs. full load)
- Minor data inconsistencies

**Conclusion:** The difference is fully explained by excluding duplicate directories.

---

## CANONICAL COUNT

**Use for Phase 2:** 800,686 posts

This represents:
- ✅ Canonical directories only (2020 (1), 2021, 2022, Brandwatch 2023)
- ✅ Excludes duplicate directories (2021_py, 2021_ss)
- ✅ Consistent counting method
- ✅ All critical fields present (0% missing)

---

## NEXT STEPS

✅ **Reconciliation complete**  
✅ **Proceed with Phase 2 (Deduplication)** using 800,686 posts as baseline

---

**END OF RECONCILIATION REPORT**
