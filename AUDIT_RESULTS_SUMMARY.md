# Audit Results Summary: Critical Findings

## 🔴 CRITICAL FINDING #1: Wendy's -22.3% is a CAR Calculation Bug

### The Problem:
- **Manual calculation:** Sum of log returns = **+3.02%** (POSITIVE)
- **CAR from file:** **-22.30%** (NEGATIVE)
- **Mismatch:** 25.32 percentage points difference!

### What's Actually Happening:
- June 8: +22.99% (meme-stock spike)
- June 9: -13.56% (crash)
- June 14 (event date): +0.99% (actually positive, as ChatGPT verified)
- **The [-5,+5] window includes the June 8-9 meme-stock whipsaw**

### Root Cause:
The CAR calculation in the file is **wrong**. The manual sum shows positive CAR, but the file has -22.3%. This is a data QA bug, not a boycott effect.

### Action Required:
1. **Fix CAR calculation** - recalculate all events
2. **Exclude Wendy's from analysis** until fixed
3. **Recalculate news-backed mean/median** after fix

---

## 🔴 CRITICAL FINDING #2: Starbucks Gaza "News-Backed" Events Are ALL Earnings, Not Boycott

### The Problem:
- **52 RavenPack events** for Starbucks Gaza week (Oct 30 - Nov 5, 2023)
- **0 events mention boycott, Gaza, Palestine, or protest**
- **ALL 97 events are about Q4 earnings** (released Nov 2, 2023)

### Sample Headlines:
- "Starbucks Reports Q4 and Full Year Fiscal 2023 Results"
- "Starbucks Beats Earnings Estimates, Posts Record Revenue. The Stock Surges."
- "Starbucks' stock soars 7% after earnings crush estimates"
- "Starbucks 4Q EPS $1.06"
- "Starbucks 4Q Rev $9.4B"

### Implications:
1. **"News-backed" definition is broken** - it's picking up coincidental earnings news, not boycott coverage
2. **Starbucks Gaza +8.1% CAR is confounded** - driven by earnings beat, not boycott
3. **The positive CAR makes sense** - earnings beat → positive returns (not boycott-related)

### Action Required:
1. **Refine "news-backed" definition** - only count events that explicitly mention boycott
2. **Exclude Starbucks Gaza from boycott analysis** (or acknowledge it's confounded)
3. **Recalculate all statistics** with corrected definition

---

## 🟡 FINDING #3: Top 10 Negatives - No Obvious Confounds in RavenPack

### Results:
- **0/10 events** flagged with earnings/guidance/M&A confounds in RavenPack
- However, this doesn't mean they're clean:
  - Wendy's is a data bug (see #1)
  - Chipotle events are very small (4-5 mentions)
  - May need to check earnings calendars directly

### Top 10 Most Negative:
1. Wendy's 2021-06-14: -22.3% (DATA BUG - see #1)
2. Chipotle 2022-10-31: -12.5% (4 mentions, 2 RP events)
3. Chipotle 2022-01-18: -12.0% (4 mentions, 1 RP event)
4. Chipotle 2022-04-25: -11.4% (4 mentions, 21 RP events)
5. Starbucks 2020-06-15: -8.8% (222 mentions, 2 RP events)
6. Chipotle 2021-11-22: -8.0% (4 mentions, social-only)
7. Chipotle 2021-11-29: -7.1% (5 mentions, social-only)
8. Starbucks 2021-12-13: -6.8% (790 mentions, 1 RP event)
9. Chipotle 2021-05-10: -6.7% (49 mentions, 9 RP events)
10. Wendy's 2022-03-07: -6.6% (219 mentions, social-only)

### Observation:
- Many Chipotle events are **very small** (4-5 mentions) but have large negative CAR
- This suggests either:
  - Confounds not captured in RavenPack (earnings calendars, other news)
  - Small events with large price moves (possibly spurious)
  - Need to check earnings calendars directly

---

## 🟡 FINDING #4: Distribution Analysis - Mean vs. Median Conflict

### News-Backed Events:
- **Mean CAR:** -0.19% (negative)
- **Median CAR:** +0.16% (positive!)
- **Std:** 5.96% (high variance)
- **Winsorized mean (trim 5%):** -0.13% (still negative, but less so)

### Social-Only Events:
- **Mean CAR:** +0.66% (positive)
- **Median CAR:** -1.38% (negative!)
- **Std:** 5.03% (high variance)
- **Winsorized mean (trim 5%):** +0.67% (positive)

### Interpretation:
- **Mean and median have opposite signs** for both groups
- **Highly skewed distributions** - mean is misleading
- **Wendy's -22.3% is dragging news-backed mean down** (data bug)
- **After fixing Wendy's, news-backed mean likely becomes positive**

---

## 🟡 FINDING #5: Geographic Coding - High % Unknown

### Starbucks Gaza Week:
- **4,884 posts (67%) have NULL country_code**
- **1,304 posts (18%) are USA**
- **Only 16 posts (0.2%) are Palestine (PSE)**
- **7 posts (0.1%) are Egypt (EGY)**

### Implications:
- **67% of posts can't be geocoded** - major limitation for Option C
- **MENA boycott is likely undercounted** (many NULL posts could be MENA)
- **Geographic analysis is unreliable** with this much missing data

### Action Required:
- Either fix geographic coding methodology
- Or acknowledge limitation and drop Option C geographic story

---

## 🟢 FINDING #6: Temporal Sequence - Social Spikes First

### Starbucks Gaza Week:
- **Oct 30:** 5,050 boycott mentions (MASSIVE spike)
- **Oct 31:** 425 mentions
- **Nov 1:** 121 mentions
- **Nov 2:** 56 mentions (earnings day)
- **Nov 3-5:** Declining mentions

### Pattern:
- **Social spikes FIRST** (Oct 30: 5,050 mentions)
- **Earnings happens LATER** (Nov 2: earnings release)
- **No boycott news coverage** in RavenPack (all earnings)

### Interpretation:
- Social boycott discourse happened independently of earnings
- Earnings news is coincidental, not related to boycott
- "News-backed" is picking up wrong news

---

## Decision Tree

### If Wendy's is Fixed:
1. Recalculate CAR for all events
2. News-backed mean likely becomes **positive or near-zero**
3. Story flips: "Markets dismiss boycott risk" instead of "news-backed is negative"

### If "News-Backed" Definition is Fixed:
1. Only count RavenPack events that mention boycott
2. Starbucks Gaza becomes **social-only** (0 boycott news events)
3. Need to find actual boycott news events (may be very few)

### If Geographic Coding is Fixed:
1. Can do Option C (MENA vs. global)
2. But 67% missing is a major limitation
3. May need to use language as proxy instead

### If Top Negatives are Clean:
1. Small Chipotle events with large negative CAR are interesting
2. But need to verify they're not confounded (earnings calendars)
3. May be genuine boycott effects, or spurious

---

## Immediate Actions Required

1. **Fix Wendy's CAR calculation bug** - recalculate all events
2. **Refine "news-backed" definition** - only boycott-related news
3. **Exclude Starbucks Gaza** from analysis (earnings confound)
4. **Recalculate all statistics** after fixes
5. **Check earnings calendars** for top negative events
6. **Decide on geographic coding** - fix or drop Option C

---

## Revised Story (After Fixes)

**If fixes confirm:**
- Wendy's was a data bug
- Starbucks Gaza was earnings confound
- "News-backed" definition was too loose

**Then:**
- News-backed mean likely becomes **positive or near-zero**
- Most boycott events show **no systematic negative effect**
- **"Markets are systematically skeptical"** story is much stronger
- But need clean, non-confounded events to test it

---

## Next Steps

1. **Fix data QA issues** (Wendy's CAR, news-backed definition)
2. **Recalculate all statistics**
3. **Find actual boycott news events** (may be very few)
4. **Check earnings calendars** for remaining negative events
5. **Decide on geographic story** (fix coding or drop Option C)
6. **Rebuild analysis** on solid foundation

