# Stress-Test Guide: Validating Key Findings

## Overview

Before building the paper on potentially shaky foundations, we need to stress-test 6 critical assumptions. This guide explains what each check does and what to look for.

## Check 1: Classifier Validation on Outlier Events

**Purpose:** Verify that the classifier is correctly identifying boycott discourse in the most important events.

**What it does:**
- Samples 15-20 raw post texts from:
  - Wendy's 2021-06-14 (CAR = -22.3%)
  - Starbucks Gaza 2023-10-30 (CAR = +8.1%, 5,787 mentions)
  - One social-only event with zero CAR (baseline)

**What to look for:**
- ✅ **Good:** Posts contain explicit boycott language ("boycott Starbucks", "don't buy", etc.)
- ⚠️ **Problem:** Posts are about something else (regulatory bans, product complaints, unrelated news)
- ⚠️ **Problem:** Classifier catching false positives (e.g., "government bans" being flagged)

**Red flags:**
- Wendy's posts are about earnings/guidance, not boycott
- Starbucks posts are about product launches, not boycott
- Baseline event shows similar content to outliers (suggests classifier isn't distinguishing)

## Check 2: Wendy's Confound Check

**Purpose:** Determine if the -22.3% CAR is actually boycott-driven or confounded with other news.

**What it does:**
- Pulls RavenPack event headlines for Wendy's in June 2021 (June 7-21 window)
- Checks for earnings, guidance, executive changes, M&A chatter

**What to look for:**
- ✅ **Good:** Events are about boycott/protest/activism
- ⚠️ **CONFOUND:** Events mention earnings, guidance, management changes, acquisitions
- ⚠️ **CONFOUND:** Events are about operational issues (supply chain, labor disputes)

**Red flags:**
- Earnings announcement in that week
- Guidance update or management change
- M&A activity or strategic announcement
- If confounded, the -22.3% is NOT a boycott effect

**Action if confounded:**
- Exclude from boycott analysis
- Recalculate news-backed mean CAR without this event
- This could flip the entire story (if Wendy's was driving the negative mean)

## Check 3: False Negative Sampling (Recall Test)

**Purpose:** Test if the classifier is missing obvious boycott posts (low recall).

**What it does:**
- Samples 20 posts from Starbucks Gaza week that mention "Starbucks" but were NOT flagged as boycott
- Manual review to see if any should have been flagged

**What to look for:**
- ✅ **Good:** Non-flagged posts are genuinely not about boycott (product news, earnings, etc.)
- ⚠️ **Problem:** Non-flagged posts contain boycott language ("stop supporting", "avoid Starbucks", etc.)
- ⚠️ **Problem:** Classifier missing obvious boycott calls

**Red flags:**
- Posts saying "stop buying Starbucks" but not flagged
- Posts with boycott hashtags but not flagged
- If many false negatives, classifier recall is low (underestimating boycott volume)

## Check 4: News-Social Temporal Sequence

**Purpose:** Understand the causal direction - does social spike first, then news covers it? Or vice versa?

**What it does:**
- For 5-10 most news-covered events, shows day-by-day:
  - Social media boycott mention counts
  - RavenPack event counts

**What to look for:**
- ✅ **Social → News:** Social spikes first (days 1-2), then news coverage follows (days 3-5)
- ⚠️ **News → Social:** News breaks first, then social media reacts
- ⚠️ **Simultaneous:** Both spike on same day (harder to establish causality)

**Implications:**
- **Social → News:** Supports "news amplifies social discourse" story
- **News → Social:** Suggests news is breaking new information, social is reacting
- **Simultaneous:** Could be both reacting to same underlying event

**For the reframing:**
- If news → social, then news is providing information that markets price
- If social → news, then news is amplifying existing discourse

## Check 5: Geographic Coding Reliability

**Purpose:** Verify that MENA-coded posts are actually from MENA, and US-coded posts are from US.

**What it does:**
- For Starbucks Gaza week:
  - Shows geographic distribution (% with country_code assigned)
  - Samples 10 MENA-coded posts
  - Samples 10 US-coded posts

**What to look for:**
- ✅ **Good:** MENA posts contain Arabic text, MENA context, MENA-specific references
- ✅ **Good:** US posts contain English, US context, US-specific references
- ⚠️ **Problem:** MENA posts are in English about US issues (mis-coded)
- ⚠️ **Problem:** US posts are about MENA issues (mis-coded)
- ⚠️ **Problem:** High % of posts have NULL country_code (can't do geographic analysis)

**Red flags:**
- >50% of posts have NULL country_code
- MENA-coded posts are clearly US-based (wrong language, wrong context)
- Geographic analysis is unreliable

**For Option C:**
- If geographic coding is unreliable, can't do MENA vs. global comparison
- Need to either fix coding or drop geographic story

## Check 6: "News-Backed" Definition

**Purpose:** Determine if the 52 RavenPack events for Starbucks Gaza are actually about the boycott.

**What it does:**
- Pulls all 52 RavenPack event headlines for Starbucks Gaza week
- Checks for boycott-related keywords
- Shows topics/categories

**What to look for:**
- ✅ **Good:** Most/all events mention boycott, Gaza, Palestine, protest
- ⚠️ **Problem:** Many events are about other Starbucks news (earnings, products, partnerships)
- ⚠️ **Problem:** "News-backed" definition is too loose (any news in same week = news-backed)

**Red flags:**
- <50% of events are actually about boycott
- Many events about earnings, product launches, partnerships
- "News-backed" is capturing coincidental news, not boycott coverage

**Implications:**
- If most events aren't about boycott, then "news-backed" doesn't mean "news covered the boycott"
- It means "news covered the company in the same week as boycott"
- This weakens the "news as gateway" story
- But strengthens the "markets are skeptical" story (even with lots of news, no negative effect)

## Interpreting Results

### Scenario A: All Checks Pass
- Classifier is accurate
- Wendy's event is confounded (exclude)
- Geographic coding is reliable
- News events are actually about boycott
- **Story:** Markets are systematically skeptical of boycott effectiveness

### Scenario B: Wendy's is Confounded, Others Pass
- Exclude Wendy's from analysis
- Recalculate: News-backed mean CAR likely becomes positive or near-zero
- **Story flips:** From "news-backed boycotts are modestly negative" to "markets dismiss boycott risk"

### Scenario C: Geographic Coding is Unreliable
- Can't do Option C (MENA vs. global)
- Focus on Option A (when do boycotts move markets?)
- Geographic story needs more work

### Scenario D: "News-Backed" Events Aren't About Boycott
- "News-backed" definition is too loose
- Need to refine: Only count events that explicitly mention boycott
- Or: Acknowledge that "news-backed" means "company had news coverage during boycott week"
- **Story:** Even with extensive news coverage, boycotts don't move markets

### Scenario E: Classifier Has Issues
- False positives: Classifier catching non-boycott content
- False negatives: Missing obvious boycott posts
- Need to refine classifier before proceeding
- Current results may be unreliable

## Next Steps After Stress Test

1. **If Wendy's is confounded:**
   - Exclude from analysis
   - Recalculate all statistics
   - Update abstract/intro with new findings

2. **If geographic coding is unreliable:**
   - Either fix coding methodology
   - Or drop Option C geographic story
   - Focus on other framings

3. **If "news-backed" definition is loose:**
   - Refine definition (only boycott-related news)
   - Or acknowledge limitation in paper
   - Update interpretation of results

4. **If classifier has issues:**
   - Refine classifier rules
   - Re-run entire pipeline
   - Recalculate all statistics

5. **If all checks pass:**
   - Proceed with "markets are skeptical" reframing
   - Build paper on solid foundation
   - This is the strongest story

## Running the Stress Test

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate  # if using venv
python scripts/stress_test_findings.py
```

Outputs will be saved to `data/processed/stress_test/` for manual review.

