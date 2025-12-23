# Data Cleanup Strategy: Old vs New Files

**Date:** 2025-01-XX  
**Status:** Recommendation (NO DELETIONS WITHOUT APPROVAL)

---

## CURRENT SITUATION

**Problem:** All processed data files are based on broken classifier (48-56% precision).

**Files Affected:**
- Event lists (`boycott_events_all_brands.*`)
- CAR results (`car.*`, `car_cleaned.*`)
- Event windows (`event_windows.*`)
- Combined panels (`combined_boycott_news_panel.*`)
- All downstream analysis files

**Question:** Should we delete these or keep them for comparison?

---

## RECOMMENDATION: **KEEP BUT ARCHIVE**

### Rationale

**Reasons to Keep:**
1. **Comparison:** Need to compare old vs new to document what changed
2. **Audit Trail:** Shows what was wrong and why
3. **Documentation:** Evidence for paper (can show "we fixed this issue")
4. **Debugging:** May need to reference old data to understand issues

**Reasons NOT to Delete:**
1. **Irreversible:** Once deleted, can't recover
2. **Comparison Value:** Old data is useful for "before/after" analysis
3. **Documentation:** Part of the audit story

---

## PROPOSED STRATEGY

### Option 1: Archive Folder (RECOMMENDED)

**Action:**
1. Create `data/processed/ARCHIVE_INVALID/` folder
2. Move all files based on broken classifier to archive
3. Add README explaining why they're invalid
4. Keep structure for easy comparison

**Structure:**
```
data/processed/
├── ARCHIVE_INVALID/
│   ├── README.md (explains why invalid)
│   ├── boycott_events_all_brands.parquet
│   ├── car.parquet
│   ├── car_cleaned.parquet
│   ├── event_windows.parquet
│   ├── combined_boycott_news_panel.parquet
│   └── ... (all old files)
│
├── (new files will go here after rebuild)
└── ...
```

**Pros:**
- ✅ Clear separation
- ✅ Easy to find old files
- ✅ Can still access for comparison
- ✅ Documents the issue

**Cons:**
- ⚠️ Takes up disk space (but files aren't huge)

---

### Option 2: Version Suffixes

**Action:**
1. Rename files with `_v1_invalid` suffix
2. Keep in same location
3. New files will be `_v2` or no suffix

**Example:**
- `car.parquet` → `car_v1_invalid.parquet`
- `boycott_events_all_brands.parquet` → `boycott_events_all_brands_v1_invalid.parquet`

**Pros:**
- ✅ Simple renaming
- ✅ Clear versioning
- ✅ Easy to compare

**Cons:**
- ⚠️ Clutters main directory
- ⚠️ Less organized

---

### Option 3: Keep As-Is, Add README

**Action:**
1. Keep all files where they are
2. Add `data/processed/README_INVALID_DATA.md`
3. List all invalid files and why
4. New files will have different names (e.g., `_v2`)

**Pros:**
- ✅ No file movement
- ✅ Minimal disruption

**Cons:**
- ⚠️ Risk of accidentally using old data
- ⚠️ Less clear separation

---

## MY RECOMMENDATION: **Option 1 (Archive Folder)**

**Why:**
1. **Clear separation** - No risk of accidentally using old data
2. **Easy comparison** - Can still access old files when needed
3. **Documentation** - Archive folder itself documents the issue
4. **Professional** - Shows systematic approach to fixing problems

**Implementation:**
1. Create archive folder
2. Move files (not delete - just move)
3. Add README explaining
4. Update `.gitignore` if needed (probably don't commit archive)

---

## FILES TO ARCHIVE

### Core Event Data
- `boycott_events_all_brands.parquet`
- `boycott_events_all_brands.csv`
- `event_list.parquet`
- `event_list.csv`

### CAR Results
- `car.parquet`
- `car.csv`
- `car_cleaned.parquet`
- `car_cleaned.csv`
- `event_windows.parquet`
- `event_windows.csv`

### Combined Panels
- `combined_boycott_news_panel.parquet`
- `combined_boycott_news_panel.csv`
- `ravenpack_weekly_events.parquet`
- `ravenpack_weekly_events.csv`

### Analysis Outputs
- Any figures based on old data
- Any summary CSVs based on old data

### Keep (Not Based on Classifier)
- `returns_brand_day.parquet` - Raw returns, not affected
- `posts_for_manual_review.csv` - Validation data, keep for reference
- Raw data files (RavenPack CSVs, etc.)

---

## IMPLEMENTATION CHECKLIST

**Before Moving Files:**
- [ ] List all files to be archived
- [ ] Get user approval
- [ ] Create archive folder structure
- [ ] Create README explaining why invalid

**Moving Files:**
- [ ] Move files (not delete)
- [ ] Verify files moved successfully
- [ ] Update any scripts that reference old paths
- [ ] Test that nothing breaks

**After Moving:**
- [ ] Document in project status
- [ ] Update README files
- [ ] Clear that new analysis will create new files

---

## RISK ASSESSMENT

### Risk: Accidentally Using Old Data
**Mitigation:** Archive folder makes it clear these are invalid

### Risk: Breaking Scripts
**Mitigation:** Check scripts for hardcoded paths, update if needed

### Risk: Disk Space
**Mitigation:** Files aren't huge, archive is temporary (can delete later if needed)

---

## ALTERNATIVE: Just Work Around

**If you prefer not to move files:**

1. **Use version suffixes for NEW files:**
   - New files: `car_v2.parquet`, `events_v2.parquet`
   - Old files: Keep as-is, clearly documented as invalid

2. **Update scripts:**
   - All new scripts use `_v2` files
   - Old scripts still work (but produce invalid results)

3. **Documentation:**
   - Clear README in `data/processed/` explaining which files are valid
   - Update all analysis scripts to use new files

**Pros:**
- ✅ No file movement
- ✅ Less disruptive

**Cons:**
- ⚠️ Risk of confusion
- ⚠️ Old files still in main directory

---

## MY FINAL RECOMMENDATION

**Option 1: Archive Folder** is best, but **Option: Work Around** is also fine if you prefer less disruption.

**Key Point:** Don't delete anything - either archive or work around. The old data has value for comparison and documentation.

---

## ACTION REQUIRED

**Please decide:**
1. Archive folder (move old files)?
2. Work around (keep files, use version suffixes for new)?
3. Something else?

**Once you decide, I'll implement without deleting anything.**

---

**END OF CLEANUP STRATEGY**

