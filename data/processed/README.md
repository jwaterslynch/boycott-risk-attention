# Processed Data Directory

**Status:** Cleaned and ready for rebuild

---

## CURRENT STATUS

**⚠️ IMPORTANT:** All files based on the broken classifier have been archived.

**See:** `ARCHIVE_INVALID/README.md` for details on why files were archived.

---

## VALID FILES (Keep Using)

### Stock Returns
- `returns_brand_day.parquet` / `.csv` - Daily stock returns (not affected by classifier)
- **Status:** ✅ Valid - Use for CAR calculations

### Validation Data
- `posts_for_manual_review.csv` - 50 posts used to validate classifier
- **Status:** ✅ Valid - Reference data

### Raw Data
- Raw RavenPack CSVs (in `data/raw/ravenpack/`)
- Raw Brandwatch data (in DuckDB database)
- **Status:** ✅ Valid - Source data

---

## ARCHIVED FILES (DO NOT USE)

**Location:** `ARCHIVE_INVALID/`

**Reason:** Based on broken classifier (48-56% precision)

**Files:**
- Event lists and definitions
- CAR results
- Combined panels
- Analysis figures

**See:** `ARCHIVE_INVALID/README.md` for full list

---

## NEXT STEPS

After classifier rebuild:
1. New event files will be created here (same names, new data)
2. New CAR results will be created here
3. New analysis outputs will be created here

**Naming:** New files will use same names (replacing archived versions)

---

## FILE NAMING CONVENTION

**Current (After Rebuild):**
- `boycott_events_all_brands.parquet` - New, valid events
- `car.parquet` - New, valid CAR results
- `event_list.parquet` - New, valid event list

**Archived (For Reference):**
- `ARCHIVE_INVALID/boycott_events_all_brands.parquet` - Old, invalid
- `ARCHIVE_INVALID/car.parquet` - Old, invalid

---

**Last Updated:** 2025-01-XX (After classifier validation revealed critical issues)

