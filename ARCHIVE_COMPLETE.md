# Archive Complete: Ready for Rebuild

**Date:** 2025-01-XX  
**Status:** ✅ Archive created, ready to start fresh

---

## WHAT WAS ARCHIVED

### Files Moved to `data/processed/ARCHIVE_INVALID/`

**Event Data (14 files total):**
- `boycott_events_all_brands.parquet` / `.csv`
- `event_list.parquet` / `.csv`
- `event_windows.parquet` / `.csv`
- `car.parquet` / `.csv`
- `car_cleaned.parquet` / `.csv`
- `combined_boycott_news_panel.parquet` / `.csv`
- `ravenpack_weekly_events.parquet` / `.csv`
- `figures/` directory (9 PNG files)

**Total:** 14 data files + 9 figures = 23 files archived

---

## WHAT WAS KEPT (Valid Files)

### Stock Returns
- `returns_brand_day.parquet` / `.csv` - ✅ Valid, not affected by classifier

### Validation Data
- `posts_for_manual_review.csv` - ✅ Valid, used to discover the issue

### Classifier Samples (Reference)
- Various classifier sample files - ✅ Keep for reference

### Tesla Files (Separate Analysis)
- Tesla-specific files - ✅ Not affected (separate analysis)

### Raw Data
- All raw data files remain untouched

---

## ARCHIVE STRUCTURE

```
data/processed/
├── ARCHIVE_INVALID/
│   ├── README.md (explains why invalid)
│   ├── boycott_events_all_brands.*
│   ├── car.*
│   ├── car_cleaned.*
│   ├── event_list.*
│   ├── event_windows.*
│   ├── combined_boycott_news_panel.*
│   ├── ravenpack_weekly_events.*
│   └── figures/
│       └── (9 PNG files)
│
├── README.md (explains current status)
├── returns_brand_day.* (VALID - keep using)
├── posts_for_manual_review.csv (VALID - reference)
└── ... (other valid files)
```

---

## NEXT STEPS

**Ready to start classifier rebuild:**

1. ✅ Archive complete
2. ⏳ Fix classifier patterns (see `REBUILD_PLAN.md`)
3. ⏳ Re-run ETL on all Brandwatch data
4. ⏳ Re-validate with new classifier
5. ⏳ Re-run event detection
6. ⏳ Create new files in `data/processed/` (same names, new data)

**New files will replace archived versions:**
- `boycott_events_all_brands.parquet` (new, valid)
- `car.parquet` (new, valid)
- etc.

---

## IMPORTANT NOTES

- **No files were deleted** - everything is archived for reference
- **Old files can still be accessed** - in `ARCHIVE_INVALID/` for comparison
- **New files will use same names** - clean replacement after rebuild
- **Archive serves as "before"** - for documenting what changed

---

**Archive complete. Ready to rebuild!**

