# CRITICAL: Classifier Validation Results - REBUILD REQUIRED

**Date:** 2025-01-XX  
**Status:** 🔴 **CRITICAL - CLASSIFIER IS BROKEN  
**Action Required:** Rebuild classifier before any further analysis

---

## EXECUTIVE SUMMARY

**Manual review of 25 boycott-flagged posts reveals precision ≈ 48-56%**

This is **catastrophic**. The classifier is capturing roughly 50% noise, invalidating all downstream findings:
- Event counts
- CAR associations  
- News-backed comparisons
- All empirical results

**Verdict: REBUILD CLASSIFIER - This is not a "fix calculations" problem anymore.**

---

## MANUAL REVIEW RESULTS

### Sample: 25 Boycott-Flagged Posts

**True Positives (Genuine Boycott Discourse):** 12 posts (48%)
- Posts 1, 3, 4, 5: Gaza boycott discourse
- Posts 6, 7, 8: Sustained boycott discussions
- Post 13: Direct call "Time to boycott @ChipotleTweets"
- Posts 21, 23, 24, 25: Fair Food Program / #boycottwendys campaign

**False Positives (Not Boycott Discourse):** 10 posts (40%)
- Post 9: AO3/fandom post using "Starbucks" as culture war example
- Post 10: Unionization news roundup
- Post 12: **Reddit automod bot message** with "ban evasion"
- Post 14: PETA article - Chipotle mentioned as company that *improved* practices
- Post 15: Running shoe article - incidental mention "husband stopped at Chipotle"
- Posts 16, 19: **Hungary LGBT "ban" news** - nothing to do with Wendy's
- Posts 17, 20: **SPAM** selling stolen accounts - "Wendys - $4"
- Post 18: News article about person named "Wendy Briones"

**Borderline:** 2-3 posts (8-12%)
- Post 2: "this is not boycotting" - arguing against effectiveness
- Post 11: Meta-discussion defending against boycott criticism

**Precision: 48-56%** (Target: ≥90%)

---

## CRITICAL ISSUES IDENTIFIED

### 1. "Ban" Pattern Still Matching ❌

**Evidence:**
- Post 12: Reddit automod "ban evasion"
- Posts 16, 19: Hungary LGBT "ban" news
- Post 18: Person named "Wendy Briones"

**Problem:** The "ban" removal documented in `BOYCOTT_CLASSIFIER_V2.md` either:
- Wasn't applied to the data
- Wasn't applied correctly
- Was reverted

**Impact:** False positives from non-boycott contexts containing "ban"

---

### 2. No Spam/Bot Filtering ❌

**Evidence:**
- Posts 17, 20: Obvious spam selling stolen accounts ("Wendys - $4")

**Problem:** Classifier has no spam detection
- No domain filtering
- No pattern matching for spam indicators
- No bot detection

**Impact:** Garbage data contaminating event detection

---

### 3. Incidental Brand Mentions ❌

**Evidence:**
- Post 15: "husband stopped at Chipotle for a burrito" (running article)
- Post 18: Person named "Wendy Briones" (news article)

**Problem:** Classifier matches brand + boycott term even when:
- Brand is mentioned incidentally
- No actual boycott call
- Context is unrelated

**Impact:** False positives from coincidental co-occurrence

---

### 4. Meta-Discourse vs Actual Boycott Calls ❌

**Evidence:**
- Post 2: "this is not boycotting" (arguing against boycott)
- Post 9: Using "Starbucks" as culture war example
- Post 11: Defending against boycott criticism

**Problem:** Classifier matches:
- Discussions about boycotts (meta-discourse)
- Examples using brand names
- Arguments against boycotts

**Impact:** False positives from discourse about boycotts, not actual boycott calls

---

## IMPACT ON DOWNSTREAM ANALYSIS

### All Findings Are Contaminated

1. **Event Counts:**
   - ~107 events detected
   - If 50% are false positives → ~54 real events
   - But we can't identify which are real without manual review

2. **CAR Analysis:**
   - Built on contaminated event set
   - Cannot interpret results
   - "Null findings" may be due to noise, not actual null effect

3. **News-Backed Comparison:**
   - Already invalid (temporal co-occurrence, not boycott news)
   - Made worse by contaminated event set

4. **All Empirical Results:**
   - Built on broken foundation
   - Cannot be published
   - Must be redone after classifier rebuild

---

## REBUILD REQUIREMENTS

### 1. Remove "Ban" Pattern (Actually This Time)

**Action:**
- Verify "ban" is NOT in classifier patterns
- Check ETL code to ensure removal
- Re-run ETL on all data
- Validate removal worked

---

### 2. Add Spam/Bot Filtering

**Requirements:**
- Filter known spam domains
- Detect spam patterns (e.g., "selling accounts", "$X")
- Filter bot accounts (if metadata available)
- Filter automod messages

**Implementation:**
```sql
-- Example spam detection
WHERE NOT (
    url LIKE '%spam%'
    OR text LIKE '%selling accounts%'
    OR text LIKE '%$%' AND text LIKE '%account%'
    OR page_type = 'automod'
)
```

---

### 3. Require Contextual Linkage

**Problem:** Brand + boycott term co-occurring ≠ boycott call

**Solution:** Require proximity or contextual indicators:
- Boycott term within N words of brand name
- Explicit call structure ("boycott X", "don't buy from X")
- Exclude meta-discourse patterns

**Implementation:**
```sql
-- Require brand and boycott term in same sentence/phrase
WHERE (
    (text LIKE '%boycott%' AND text LIKE '%{brand}%')
    AND (
        -- Explicit call patterns
        text LIKE '%boycott {brand}%'
        OR text LIKE '%don''t buy%{brand}%'
        OR text LIKE '%withhold%{brand}%'
        OR text LIKE '%#boycott{brand}%'
    )
)
```

---

### 4. Exclude Meta-Discourse

**Patterns to exclude:**
- "this is not boycotting"
- "boycott doesn't work"
- "people are boycotting" (news reporting, not call)
- Brand used as example in unrelated context

**Implementation:**
```sql
-- Exclude meta-discourse
WHERE NOT (
    text LIKE '%this is not boycotting%'
    OR text LIKE '%boycott doesn''t work%'
    OR text LIKE '%people are boycotting%' AND text LIKE '%news%'
)
```

---

### 5. Re-Validation

**Process:**
1. Rebuild classifier with fixes
2. Re-run ETL on all data
3. Sample 50 new posts (25 flagged, 25 not flagged)
4. Manual review
5. Target: Precision ≥90%, Recall ≥80%
6. If not met, iterate

---

## TIMELINE ESTIMATE

### Original Plan (Fix Calculations): 3 days
- ❌ **No longer valid** - foundation is broken

### New Plan (Rebuild Classifier): 2 weeks

**Week 1:**
- Day 1-2: Fix classifier patterns (remove ban, add spam filter, contextual linkage)
- Day 3-4: Re-run ETL on all Brandwatch data
- Day 5: Sample and manual review (50 posts)

**Week 2:**
- Day 1-2: Iterate on classifier based on review
- Day 3-4: Re-run event detection with new classifier
- Day 5: Re-run all analysis (CAR, news-backed, etc.)

**Then:**
- Fix CAR calculation (market-adjusted)
- Fix news-backed definition (text-filtered)
- Exclude confounds
- Recalculate all statistics

**Total:** 2-3 weeks for rebuild + fixes

---

## DECISION POINT

**Current Status:** 🔴 **STOP - DO NOT PROCEED WITH CALCULATION FIXES**

**Why:**
- Fixing calculations on contaminated data is polishing a turd
- All findings are invalid until classifier is fixed
- Must rebuild foundation before fixing downstream issues

**Next Steps:**
1. ✅ Acknowledge classifier is broken (this document)
2. ⏳ Rebuild classifier (Week 1)
3. ⏳ Re-validate (manual review)
4. ⏳ Re-run event detection (Week 2)
5. ⏳ Then fix calculations (after clean data)

---

## LESSONS LEARNED

1. **Validate early:** Should have validated classifier before building analysis
2. **Test on real data:** 100% accuracy on 86-post sample was suspicious
3. **Check edge cases:** "ban" removal should have been verified
4. **Spam filtering:** Essential for social media data
5. **Context matters:** Co-occurrence ≠ causation (or even relevance)

---

**END OF CRITICAL ISSUE DOCUMENT**

