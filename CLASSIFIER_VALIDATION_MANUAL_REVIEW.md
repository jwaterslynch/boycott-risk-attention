# Classifier Validation: Manual Review Guide

**Date:** 2025-01-XX  
**Purpose:** Manual review of 50 posts to validate boycott classifier accuracy

---

## CRITICAL DECISION POINT

**Before fixing calculations, we need to verify the classifier is actually working.**

This manual review will determine:
- ✅ **If classifier is good:** Proceed with 3-day fix plan, write paper with ~40 clean events
- ❌ **If classifier is garbage:** Rebuild classifier, re-run event detection (2 weeks, not 3 days)

---

## REVIEW DATASET

**File:** `data/processed/posts_for_manual_review.csv`

**Contents:**
- **25 boycott-flagged posts** (stratified by brand and period)
  - 5 Starbucks (Gaza period, Oct-Nov 2023)
  - 5 Starbucks (other periods)
  - 5 Chipotle
  - 5 Wendy's (June 2021 meme period)
  - 5 Wendy's (other periods)

- **25 non-boycott posts** (from high-boycott weeks)
  - These mention the brand but were NOT flagged by classifier
  - Tests classifier recall (false negatives)

**Status:** 49/50 posts have full text extracted from raw CSVs

---

## REVIEW QUESTIONS

### For Boycott-Flagged Posts (25 posts)

**Question:** Are these actually boycott discourse?

**What to look for:**
- ✅ Explicit calls to boycott ("boycott Starbucks", "don't buy from X")
- ✅ Endorsements of boycott campaigns ("the boycott is working")
- ✅ Mobilization attempts ("join the boycott", "spread the word")
- ✅ Arguments about boycotting ("should we boycott?", "why boycott X")

**Red flags (misclassification):**
- ❌ General criticism without boycott call
- ❌ News articles about boycotts (not actual boycott discourse)
- ❌ Spam/bot content
- ❌ Unrelated mentions of "boycott" word in different context

**Scoring:**
- **True Positive (TP):** Actually boycott discourse
- **False Positive (FP):** Not boycott discourse (misclassified)

**Target:** ≥90% should be True Positives (high precision)

---

### For Non-Boycott Posts (25 posts)

**Question:** Are these false negatives? (Should they have been flagged?)

**What to look for:**
- ✅ Contains boycott-related language but NOT flagged
- ✅ Mentions "boycott", "don't buy", "withhold purchases" but classifier missed it
- ✅ Subtle boycott discourse (e.g., "stop supporting X")

**Scoring:**
- **True Negative (TN):** Correctly not flagged (not boycott discourse)
- **False Negative (FN):** Should have been flagged (missed boycott discourse)

**Target:** ≤20% should be False Negatives (good recall)

---

## REVIEW PROCESS

1. **Open CSV file:** `data/processed/posts_for_manual_review.csv`

2. **For each post, read the `full_text` column**

3. **Classify:**
   - Boycott-flagged posts: TP or FP?
   - Non-boycott posts: TN or FN?

4. **Record findings:**
   - Add a column: `manual_review` with values: TP, FP, TN, FN
   - Add notes column: `review_notes` for edge cases

5. **Calculate metrics:**
   - **Precision:** TP / (TP + FP) - Should be ≥90%
   - **Recall:** TP / (TP + FN) - Should be ≥80%
   - **Accuracy:** (TP + TN) / Total - Should be ≥85%

---

## DECISION CRITERIA

### ✅ Proceed with Fixes (Classifier is Good)

**If:**
- Precision ≥ 90% (most flagged posts are actually boycott discourse)
- Recall ≥ 80% (classifier catches most boycott posts)
- False positives are edge cases, not systematic errors

**Then:**
- Proceed with 3-day fix plan
- Fix CAR calculation
- Fix news-backed definition
- Exclude confounds
- Write paper with ~40 clean events

---

### ❌ Rebuild Classifier (Classifier is Garbage)

**If:**
- Precision < 80% (too many false positives)
- Recall < 70% (missing too many boycott posts)
- Systematic errors (e.g., catching news articles, missing actual boycotts)

**Then:**
- Rebuild classifier with better patterns
- Re-run event detection
- Re-run all analysis
- This is 2 weeks, not 3 days

---

## SAMPLE POSTS TO REVIEW

### Example 1: Starbucks Gaza Period (Boycott-Flagged)
- **Date:** 2023-10-30
- **Platform:** Twitter
- **Full Text:** Check CSV file
- **Question:** Is this actually calling for boycott or just discussing the situation?

### Example 2: Wendy's June 2021 (Boycott-Flagged)
- **Date:** 2021-06-XX
- **Platform:** Twitter/Reddit
- **Full Text:** Check CSV file
- **Question:** Is this boycott discourse or meme-stock discussion?

### Example 3: Non-Boycott from Boycott Week
- **Date:** From high-boycott week
- **Platform:** Various
- **Full Text:** Check CSV file
- **Question:** Should this have been flagged? Is it subtle boycott discourse?

---

## NEXT STEPS

1. **Review the CSV file** (`data/processed/posts_for_manual_review.csv`)
2. **Read all 50 posts** (focus on `full_text` column)
3. **Classify each post** (TP, FP, TN, FN)
4. **Calculate metrics** (precision, recall, accuracy)
5. **Make decision:** Proceed with fixes OR rebuild classifier

---

## TIMELINE

- **Review time:** 1-2 hours (read 50 posts, classify, calculate)
- **Decision point:** After review
- **If proceed:** 3 days to fix calculations
- **If rebuild:** 2 weeks to rebuild classifier and re-run analysis

---

**END OF MANUAL REVIEW GUIDE**

