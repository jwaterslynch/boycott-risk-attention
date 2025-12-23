# Classifier V2: Brand Proximity Implementation

**Date:** 2025-01-XX  
**Status:** ✅ Implemented - Ready for Validation

---

## CHANGES FROM V1

**V1 Results:**
- Flagged: 3,294 posts (1.26%)
- Precision: ~78% (19-20/25 true positives)
- False positives: Meta-discussion about boycotts (Nike, cancel culture)

**V2 Strategy: Option A - Brand Proximity**
- Require boycott terms within ~50 characters of brand name
- More principled than exclusion patterns
- Should fix false positives while maintaining recall

---

## V2 RESULTS

### Overall Impact
- **Flagged:** 1,939 posts (0.74%) — **41% reduction** from V1
- **Direct matches:** 1,089 (down from 2,669) — proximity filtering working
- **Breakdown:**
  - Direct: 1,089 (56.2%)
  - Context: 491 (25.3%)
  - Hashtag: 277 (14.3%)
  - Call to action: 82 (4.2%)

### Test Results
✅ **False negative caught:** "I will never purchase another thing from y'all" → `call_to_action`  
✅ **Meta-discussion filtered:** "boycott of Nike" → Not flagged (no proximity to Starbucks)  
✅ **True positive preserved:** "I boycott Starbucks" → `direct` (proximity check passed)

---

## TOP BOYCOTT DAYS (V2)

| Brand | Date | Boycott Mentions | Share | Total Mentions |
|-------|------|------------------|-------|----------------|
| starbucks | 2023-10-30 | 71 | 19.6% | 363 |
| starbucks | 2020-06-12 | 65 | 7.3% | 896 |
| starbucks | 2021-12-03 | 45 | 36.3% | 124 |
| starbucks | 2020-06-11 | 38 | 7.5% | 506 |
| starbucks | 2023-10-29 | 22 | 13.6% | 162 |
| wendy | 2021-02-27 | 19 | 23.8% | 80 |
| starbucks | 2023-12-24 | 17 | 16.7% | 102 |
| starbucks | 2023-10-31 | 16 | 9.9% | 161 |
| wendy | 2020-06-02 | 16 | 10.7% | 150 |
| starbucks | 2023-12-04 | 14 | 11.4% | 123 |

**Notable:** Starbucks Gaza week (Oct 2023) still prominent, but counts reduced (more precise).

---

## TECHNICAL DETAILS

### Brand Proximity Logic
- For direct boycott patterns, require term within 50 characters of brand name
- Brand name variants checked: `starbucks`, `@starbucks`, `wendys`, `wendy's`, `@wendys`, etc.
- Distance calculated from center of boycott term to center of brand mention
- If brand not found, proximity check fails (conservative)

### Patterns Not Requiring Proximity
- **Hashtags:** Already brand-specific (`#boycottstarbucks`)
- **Call-to-action:** Already brand-specific by construction (`don't buy from`, `never purchase from`)
- **Context terms:** Already filtered by brand query (`free palestine`, `fair food`)

---

## VALIDATION SAMPLE

**File:** `data/processed/classifier_validation_sample.csv`

**Sample size:** 50 posts
- 25 boycott-flagged (stratified by match_type)
- 25 non-boycott (from high-activity days)

**Next step:** Manual review to calculate precision (target: ≥85%)

---

## EXPECTED IMPROVEMENTS

1. **Precision:** Should increase from ~78% to ≥85% by filtering meta-discussion
2. **Recall:** May decrease slightly, but false negative pattern now caught
3. **False positives:** Meta-discussion about other brands should be eliminated

---

## FILES UPDATED

1. ✅ `src/etl/classify_boycott.py` - Added brand proximity logic
2. ✅ `layer1_clean_posts.parquet` - Reclassified with V2
3. ✅ `layer2_brand_day_panel.parquet` - Updated boycott aggregates
4. ✅ `classifier_validation_sample.csv` - New sample for validation

---

**END OF CLASSIFIER V2 SUMMARY**

