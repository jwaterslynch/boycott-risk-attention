# Classifier Rebuild Plan

**Date:** 2025-01-XX  
**Status:** 🔴 **CRITICAL - REBUILD REQUIRED**  
**Timeline:** 2 weeks

---

## CURRENT SITUATION

**Classifier Precision: 48-56%** (Target: ≥90%)

**Impact:** All downstream analysis is contaminated and invalid.

**Decision:** Rebuild classifier before proceeding with any fixes.

---

## REBUILD PHASES

### PHASE 1: Fix Classifier Patterns (Days 1-2)

#### 1.1 Remove "Ban" Pattern (Verify Removal)

**Current Issue:** "ban" pattern still matching despite documentation saying it was removed.

**Action:**
1. Check `BOYCOTT_CLASSIFIER_V2.md` - verify "ban" is documented as removed
2. Check ETL code - verify "ban" is NOT in SQL patterns
3. If still present, remove it
4. Document removal with evidence

**Files to Check:**
- `BOYCOTT_CLASSIFIER_V2.md`
- ETL scripts (likely in `sql/brandwatch/` or similar)
- Database schema/views

---

#### 1.2 Add Spam/Bot Filtering

**Current Issue:** Spam posts (e.g., "selling accounts") are being flagged as boycott discourse.

**Requirements:**
- Filter known spam patterns
- Filter bot accounts (if metadata available)
- Filter automod messages
- Filter suspicious domains

**Implementation:**
```sql
-- Spam detection patterns
WHERE NOT (
    -- Spam selling accounts
    lower(text) LIKE '%selling%account%'
    OR lower(text) LIKE '%buy%account%'
    OR (lower(text) LIKE '%$%' AND lower(text) LIKE '%account%')
    
    -- Automod messages
    OR page_type = 'automod'
    OR lower(text) LIKE '%automod%'
    OR lower(text) LIKE '%ban evasion%'
    
    -- Suspicious domains (if available)
    OR domain IN ('spam-domain.com', ...)
)
```

**Files to Modify:**
- Classifier SQL (in ETL or `src/boycott_risk/brandwatch/`)
- Add spam filter before boycott pattern matching

---

#### 1.3 Require Contextual Linkage

**Current Issue:** Brand + boycott term co-occurring ≠ boycott call (e.g., "husband stopped at Chipotle" in running article).

**Solution:** Require brand and boycott term to be contextually linked.

**Implementation:**
```sql
-- Require proximity or explicit call structure
WHERE (
    -- Pattern 1: Explicit call ("boycott X", "don't buy X")
    (
        lower(text) LIKE '%boycott%{brand}%'
        OR lower(text) LIKE '%boycott {brand}%'
        OR lower(text) LIKE '%don''t buy%{brand}%'
        OR lower(text) LIKE '%do not buy%{brand}%'
        OR lower(text) LIKE '%withhold%{brand}%'
        OR lower(text) LIKE '%#boycott{brand}%'
    )
    
    -- Pattern 2: Brand and boycott term in same sentence (within 20 words)
    OR (
        lower(text) LIKE '%{brand}%'
        AND lower(text) LIKE '%boycott%'
        AND (
            -- Check proximity (simplified - would need regex for proper sentence detection)
            position(lower('{brand}') in lower(text)) - position(lower('boycott') in lower(text)) BETWEEN -100 AND 100
        )
    )
)
```

**Files to Modify:**
- Classifier SQL
- May need to use regex or text processing for proper sentence detection

---

#### 1.4 Exclude Meta-Discourse

**Current Issue:** Posts discussing boycotts (meta-discourse) are being flagged, not just actual boycott calls.

**Patterns to Exclude:**
- "this is not boycotting"
- "boycott doesn't work"
- "people are boycotting" (news reporting)
- Brand used as example in unrelated context

**Implementation:**
```sql
-- Exclude meta-discourse patterns
WHERE NOT (
    lower(text) LIKE '%this is not boycotting%'
    OR lower(text) LIKE '%this isn''t boycotting%'
    OR lower(text) LIKE '%boycott doesn''t work%'
    OR lower(text) LIKE '%boycott won''t work%'
    OR lower(text) LIKE '%people are boycotting%' AND lower(text) LIKE '%news%'
    OR lower(text) LIKE '%discussing boycott%'
    OR lower(text) LIKE '%talking about boycott%'
)
```

**Files to Modify:**
- Classifier SQL

---

### PHASE 2: Re-Run ETL (Days 3-4)

#### 2.1 Update ETL Code

**Action:**
1. Apply all classifier fixes from Phase 1
2. Update ETL scripts
3. Test on small sample (1 month of data)
4. Verify fixes work

**Files to Modify:**
- ETL scripts (likely `sql/brandwatch/` or similar)
- Or Python ETL code if classifier is applied in Python

---

#### 2.2 Re-Run Full ETL

**Action:**
1. Re-run ETL on all Brandwatch data (2019-2023)
2. Recompute `is_boycott` flag for all 800k+ mentions
3. Regenerate weekly panel
4. Verify data quality

**Time Estimate:** 4-8 hours (depending on data size and processing speed)

---

### PHASE 3: Re-Validation (Day 5)

#### 3.1 Sample New Posts

**Action:**
1. Run `scripts/extract_posts_for_manual_review.py` again
2. Get 50 new posts (25 flagged, 25 not flagged)
3. Extract full text from CSVs

**Expected:** Different posts than before (classifier changed)

---

#### 3.2 Manual Review

**Action:**
1. Review all 50 posts
2. Classify: TP, FP, TN, FN
3. Calculate metrics:
   - Precision = TP / (TP + FP) - Target: ≥90%
   - Recall = TP / (TP + FN) - Target: ≥80%
   - Accuracy = (TP + TN) / Total - Target: ≥85%

**Decision:**
- ✅ If metrics met → Proceed to Phase 4
- ❌ If metrics not met → Iterate on classifier, repeat Phase 1-3

---

### PHASE 4: Re-Run Event Detection (Week 2, Days 1-2)

#### 4.1 Rebuild Event List

**Action:**
1. Run `build_boycott_events_all_brands()` with new classifier
2. Compare event counts (old vs new)
3. Document changes

**Expected:** Fewer events (removed false positives)

---

#### 4.2 Validate Events

**Action:**
1. Sample 10-20 events from new list
2. Manual review: Are these real boycott events?
3. Document validation results

---

### PHASE 5: Re-Run Analysis (Week 2, Days 3-4)

#### 5.1 Rebuild All Datasets

**Action:**
1. Rebuild combined panel
2. Rebuild event windows
3. Rebuild CAR results (with old calculation for now)
4. Document sample sizes

---

#### 5.2 Compare Old vs New

**Action:**
1. Compare event counts
2. Compare CAR distributions
3. Document what changed
4. Identify which events were false positives

---

### PHASE 6: Then Fix Calculations (Week 2, Day 5+)

**After classifier is fixed and validated:**

1. Fix CAR calculation (market-adjusted)
2. Fix news-backed definition (text-filtered)
3. Exclude confounds
4. Recalculate all statistics

**This is the original 3-day fix plan, but now on clean data.**

---

## SUCCESS CRITERIA

### Classifier Validation
- ✅ Precision ≥ 90%
- ✅ Recall ≥ 80%
- ✅ Accuracy ≥ 85%
- ✅ No spam in flagged posts
- ✅ No "ban" false positives
- ✅ No incidental brand mentions

### Event Detection
- ✅ Event count reduced (removed false positives)
- ✅ All sampled events are real boycotts
- ✅ No obvious spam events

### Analysis
- ✅ Clean sample of ~30-40 events (after exclusions)
- ✅ All events validated as real boycotts
- ✅ Ready for calculation fixes

---

## RISKS AND MITIGATION

### Risk 1: Classifier Still Not Good Enough
**Mitigation:** Iterate on patterns, test on larger samples, consider ML approach if rule-based fails

### Risk 2: Sample Size Too Small After Cleanup
**Mitigation:** May need to relax thresholds or expand date range

### Risk 3: ETL Takes Longer Than Expected
**Mitigation:** Test on sample first, optimize queries, run in parallel if possible

---

## TIMELINE SUMMARY

| Phase | Days | Tasks |
|-------|------|-------|
| 1. Fix Patterns | 1-2 | Remove ban, add spam filter, contextual linkage, exclude meta-discourse |
| 2. Re-Run ETL | 3-4 | Update code, test, re-run full ETL |
| 3. Re-Validate | 5 | Sample, manual review, calculate metrics |
| 4. Event Detection | 6-7 | Rebuild events, validate |
| 5. Re-Analysis | 8-9 | Rebuild datasets, compare old vs new |
| 6. Fix Calculations | 10+ | Market-adjusted CAR, text-filtered news-backed, confounds |

**Total: 2 weeks minimum, possibly 3 if iterations needed**

---

## FILES TO MODIFY

### Classifier Code
- ETL SQL scripts (likely `sql/brandwatch/` or similar)
- Or Python classifier code
- `BOYCOTT_CLASSIFIER_V2.md` (update documentation)

### Analysis Code
- `src/boycott_risk/features/event_definitions.py` (may need updates)
- Event detection scripts
- All analysis scripts (will need re-run)

### Documentation
- `CLASSIFIER_CRITICAL_ISSUE.md` (this document)
- `CLASSIFIER_VALIDATION_MANUAL_REVIEW.md` (update with new results)
- `AUDIT_FINDINGS.md` (add classifier issue)

---

**END OF REBUILD PLAN**

