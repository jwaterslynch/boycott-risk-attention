# Construct Validity: Classifier and News-Backed Definition Assessment

**Date:** 2025-01-XX  
**Purpose:** Assess validity of core measurement constructs

---

## CONSTRUCT 1: BOYCOTT CLASSIFIER

### Definition

**Location:** Applied during ETL (not in database)  
**Documentation:** `BOYCOTT_CLASSIFIER_V2.md`

**Patterns Matched:**
- `%boycott%`
- `%boycotting%`
- `%boycotted%`
- `%#boycott%`
- `%don't buy%`
- `%do not buy%`

**Fields Searched:**
- `Full Text` (post content)
- `Title` (post title)
- `Snippet` (post snippet)

**SQL Implementation:**
```sql
CASE
  WHEN lower(
    COALESCE("Full Text", '') || ' ' ||
    COALESCE(Title, '') || ' ' ||
    COALESCE(Snippet, '')
  ) LIKE '%boycott%'
     OR lower(...) LIKE '%boycotting%'
     OR lower(...) LIKE '%boycotted%'
     OR lower(...) LIKE '%#boycott%'
     OR lower(...) LIKE '%don''t buy%'
     OR lower(...) LIKE '%do not buy%'
  THEN TRUE
  ELSE FALSE
END AS is_boycott
```

### Validation Results

**Validation Sample:** 86 posts (from `CLASSIFIER_VALIDATION_RESULTS.md`)  
**Reported Accuracy:** 100% (86/86 correct)

**⚠️ CONCERN:** 100% accuracy is suspicious. Possible issues:
1. Validation sample too easy (cherry-picked)
2. Classifier too conservative (high precision, low recall)
3. Edge cases not included

### Edge Case Testing

**Tested Patterns:**
- ✅ "I'm boycotting Starbucks" → Matches
- ✅ "The boycott is working" → Matches
- ✅ "Don't buy from them" → Matches
- ✅ "I bought Starbucks today" → Does NOT match
- ✅ "The ban on plastic straws" → Does NOT match (correctly excluded)

**Status:** Edge cases behave correctly

### Recall Assessment

**Issue:** Cannot assess recall without false negative sampling

**Recommended Test:**
1. Select known boycott periods (e.g., Starbucks Gaza week)
2. Sample 20 posts mentioning brand but NOT flagged by classifier
3. Manually review: Are there obvious misses?
4. Compute recall: True positives / (True positives + False negatives)

**Status:** Not completed

### Construct Validity Assessment

**Strengths:**
- ✅ Clear, explicit patterns
- ✅ Edge cases handled correctly
- ✅ High precision (by design)

**Weaknesses:**
- ⚠️ Recall unknown (may miss subtle boycott discourse)
- ⚠️ 100% validation accuracy suspicious
- ⚠️ Cannot validate on database (full text not stored)

**Overall Assessment:** **MODERATE VALIDITY**
- Likely high precision (few false positives)
- Recall uncertain (may miss edge cases)
- Need false negative sampling to confirm

---

## CONSTRUCT 2: "NEWS-BACKED" VARIABLE

### Current Definition (FLAWED)

**Location:** `src/boycott_risk/features/event_definitions.py::build_boycott_events_all_brands()`

**SQL Implementation:**
```sql
LEFT JOIN (
    SELECT 
        brand,
        DATE_TRUNC('week', timestamp_utc) as week_start,
        COUNT(*) as rp_events
    FROM ravenpack_events
    GROUP BY brand, week_start
) rp ON events.brand = rp.brand 
    AND events.week_start = rp.week_start

news_backed = CASE WHEN rp.rp_events > 0 THEN TRUE ELSE FALSE END
```

### ⚠️ CRITICAL VALIDITY ISSUE

**What it measures:**
- Temporal co-occurrence: "Did ANY RavenPack event occur in the same week as the boycott spike?"

**What it should measure:**
- Boycott-related news coverage: "Did news specifically cover the boycott?"

**Impact:**
- **0% of "news-backed" events have actual boycott-related news** (from audit)
- Entire "news-backed vs social-only" comparison is meaningless
- Starbucks Gaza flagged as "news-backed" due to earnings announcements, not boycott coverage

### Evidence from Audit

**RavenPack Events:**
- Total events: 32,293
- Boycott-related: 10 (0.03%)

**Events Flagged as "News-Backed":**
- Total: 64 events
- With boycott-related news: **0 (0.0%)**

**Starbucks Gaza (Oct 29 - Nov 4, 2023):**
- Total RavenPack events: 100
- Boycott-related: **0 (0.0%)**
- Earnings-related: 59 (59.0%)
- Other: 41 (41.0%)

**Conclusion:** The "news-backed" variable does NOT measure what it claims to measure.

### Proposed Fix

**Text-Filtered Definition:**

```sql
-- First, identify boycott-related RavenPack events
WITH boycott_news AS (
    SELECT 
        brand,
        DATE_TRUNC('week', timestamp_utc) as week_start,
        COUNT(*) as boycott_rp_events
    FROM ravenpack_events
    WHERE lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycott%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotting%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%boycotted%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%protest%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%backlash%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%consumer action%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%calls to boycott%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%withhold%'
       OR lower(COALESCE(TITLE, '') || ' ' || COALESCE(EVENT_TEXT, '')) LIKE '%refrain from buying%'
    GROUP BY brand, week_start
)
-- Then join to events
LEFT JOIN boycott_news rp ON events.brand = rp.brand 
    AND events.week_start = rp.week_start

news_backed = CASE WHEN rp.boycott_rp_events > 0 THEN TRUE ELSE FALSE END
```

**Expected Impact:**
- Original "news-backed" events: 64
- Text-filtered "news-backed" events: ~0-5 (estimated)
- % retained: <10%

### Construct Validity Assessment

**Current Definition:** **INVALID**
- Does not measure what it claims to measure
- 0% of "news-backed" events have actual boycott-related news
- Entire comparison is meaningless

**Proposed Fix:** **MODERATE VALIDITY**
- Measures actual boycott-related news coverage
- May have low recall (misses subtle coverage)
- Need to verify text filtering captures all relevant news

**Overall Assessment:** **CURRENT DEFINITION IS INVALID**
- Must be fixed before any analysis
- Proposed text-filtered definition is necessary but may need refinement

---

## CONSTRUCT 3: EVENT DETECTION

### Definition

**Location:** `src/boycott_risk/features/event_definitions.py::build_boycott_events_all_brands()`

**Logic:**
1. Filter weeks with `mentions >= min_mentions` (default: 50)
2. Compute brand-specific quantiles:
   - `q_boycott_cnt` = 90th percentile of `boycott_mentions`
   - `q_boycott_share` = 90th percentile of `boycott_share`
3. Flag weeks as events if:
   - `boycott_mentions >= q_boycott_cnt` OR
   - `boycott_share >= q_boycott_share`

### Validity Assessment

**Strengths:**
- ✅ Brand-specific thresholds (accounts for brand size)
- ✅ Uses both absolute count and share (captures different patterns)
- ✅ Minimum mentions threshold (excludes noise)

**Weaknesses:**
- ⚠️ Quantile threshold (90th) is arbitrary
- ⚠️ May miss smaller but meaningful events
- ⚠️ May include spurious spikes (not actual boycotts)

**Overall Assessment:** **MODERATE VALIDITY**
- Reasonable approach but threshold sensitivity unknown
- Need sensitivity analysis (85th, 90th, 95th percentiles)

---

## SUMMARY

### Construct Validity Ratings

| Construct | Current Status | Validity Rating | Action Required |
|-----------|---------------|-----------------|-----------------|
| Boycott Classifier | Functional | Moderate | False negative sampling |
| News-Backed Variable | **INVALID** | **INVALID** | **MUST FIX** - Implement text filtering |
| Event Detection | Functional | Moderate | Sensitivity analysis |

### Critical Issues

1. **"News-Backed" Variable is Invalid**
   - Does not measure boycott-related news coverage
   - 0% of "news-backed" events have actual boycott-related news
   - **MUST FIX before any analysis**

2. **Classifier Recall Unknown**
   - Need false negative sampling
   - May miss subtle boycott discourse

3. **Event Detection Threshold Arbitrary**
   - Need sensitivity analysis
   - May miss smaller events or include spurious spikes

---

## RECOMMENDED ACTIONS

### Priority 1: Fix "News-Backed" Definition
- [ ] Implement text-filtered definition
- [ ] Recalculate "news-backed" flag for all events
- [ ] Verify against known boycott events
- [ ] Document new sample sizes

### Priority 2: Assess Classifier Recall
- [ ] Sample false negatives from known boycott periods
- [ ] Manually review for obvious misses
- [ ] Compute recall metric
- [ ] Refine classifier if needed

### Priority 3: Sensitivity Analysis
- [ ] Test event detection at 85th, 90th, 95th percentiles
- [ ] Compare event counts and characteristics
- [ ] Document threshold choice rationale

---

**END OF CONSTRUCT VALIDITY DOCUMENT**

