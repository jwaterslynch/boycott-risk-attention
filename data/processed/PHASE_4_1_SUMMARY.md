# Phase 4.1 Summary: Boycott Classifier

**Date:** 2025-01-XX  
**Status:** ✅ Complete - Ready for Manual Validation

---

## CLASSIFIER STRATEGY

**Approach:** HIGH PRECISION, lower recall
- Direct boycott language only (word boundaries)
- Explicit call-to-action patterns
- Brand-specific hashtags
- Context terms (already brand-filtered)
- Exclude spam/bot/incidental mentions

**Goal:** Precision ≥ 85%, accept lower recall if needed

---

## RESULTS

### Layer 1 (Posts)
- **Total posts:** 261,780
- **Boycott-flagged:** 3,294 (1.26%)
- **Breakdown by match type:**
  - Direct: 2,669 (81.0%)
  - Context: 294 (8.9%)
  - Hashtag: 273 (8.3%)
  - Call to action: 58 (1.8%)

### Layer 2 (Brand-Days)
- **Total brand-days:** 5,682
- **Brand-days with boycott activity:** 1,302 (22.9%)
- **Total boycott mentions:** 3,294

---

## TOP BOYCOTT DAYS

| Brand | Date | Boycott Mentions | Share | Total Mentions |
|-------|------|------------------|-------|----------------|
| starbucks | 2023-10-30 | 101 | 27.8% | 363 |
| starbucks | 2020-06-12 | 74 | 8.3% | 896 |
| starbucks | 2021-12-03 | 45 | 36.3% | 124 |
| starbucks | 2020-06-11 | 42 | 8.3% | 506 |
| starbucks | 2023-10-29 | 39 | 24.1% | 162 |
| starbucks | 2023-10-31 | 28 | 17.4% | 161 |
| starbucks | 2023-11-03 | 27 | 19.1% | 141 |
| starbucks | 2023-11-20 | 27 | 16.1% | 168 |
| wendy | 2020-06-02 | 24 | 16.0% | 150 |
| starbucks | 2023-12-24 | 23 | 22.5% | 102 |

**Notable:**
- **Starbucks 2023-10-30:** 101 mentions (27.8% share) - Likely Gaza boycott
- **Starbucks 2021-12-03:** 45 mentions (36.3% share) - High share, likely union-related
- **Wendy's 2020-06-02:** 24 mentions (16.0% share) - Fair Food campaign

---

## MAX MENTIONS DAY

**Chipotle 2021-05-13:**
- Total mentions: 3,422
- Unique posts: 3,422
- Echo ratio: 1.08
- **Note:** This is the highest single-day mention count in the dataset

---

## VALIDATION SAMPLE

**File:** `data/processed/classifier_validation_sample.csv`

**Sample size:** 50 posts
- 25 boycott-flagged (stratified by match_type)
- 25 non-boycott (from high-activity days)

**Next step:** Manual review to calculate precision and recall

---

## FILES UPDATED

1. ✅ `layer1_clean_posts.parquet` - Added `is_boycott`, `boycott_match_type`
2. ✅ `layer2_brand_day_panel.parquet` - Added `boycott_mentions`, `boycott_share`, etc.
3. ✅ `classifier_validation_sample.csv` - 50 posts for manual review

---

## NEXT STEPS

1. **Step 4.2:** Manual validation of 50-sample posts
2. **Step 4.3:** Link RavenPack events (if precision is acceptable)
3. **Step 4.4:** Create Layer 3 documentation

---

**END OF PHASE 4.1 SUMMARY**

