# Clean Sample Definition: Proposed Inclusion Criteria for Defensible Analysis

**Date:** 2025-01-XX  
**Purpose:** Define clean sample after all fixes and exclusions

---

## PROPOSED INCLUSION CRITERIA

### 1. Minimum Boycott Mentions Threshold

**Criterion:** `boycott_mentions >= 50`

**Rationale:**
- Excludes noise events with very few boycott mentions
- Already implemented in current pipeline
- Balances sample size with signal quality

**Impact:**
- Original events: ~107
- After min_mentions=50: ~88 events

**Status:** ✅ Already implemented

---

### 2. Earnings Exclusion Window

**Criterion:** Exclude events where earnings announcement falls within `[event_date - 5, event_date + 5]` trading days

**Rationale:**
- Earnings announcements cause large price movements
- Contaminate boycott event windows
- Example: Starbucks Gaza +8.1% was earnings beat, not boycott effect

**Implementation:**
- Obtain earnings calendar from Refinitiv or external source
- For each event, check if earnings in window
- Flag as "earnings_confounded" and exclude from main analysis

**Expected Impact:**
- After min_mentions: ~88 events
- After earnings exclusion: ~60-70 events (estimated 20-30% exclusion rate)

**Status:** ⚠️ Not yet implemented (requires earnings data)

---

### 3. Text-Filtered "News-Backed" Definition

**Criterion:** `news_backed = TRUE` if ≥1 RavenPack event in `[event_date - 1, event_date + 7]` contains boycott-related terms

**Boycott-Related Terms:**
- `boycott`, `boycotting`, `boycotted`
- `protest`, `backlash`
- `consumer action`, `calls to boycott`
- `withhold purchases`, `refrain from buying`
- `#boycott` (hashtag)

**Rationale:**
- Current definition (temporal co-occurrence) is invalid
- 0% of "news-backed" events have actual boycott-related news
- Need to measure actual news coverage, not just any news

**Expected Impact:**
- Original "news-backed" events: 64
- Text-filtered "news-backed" events: ~0-5 (estimated)
- % retained: <10%

**Status:** ⚠️ Not yet implemented (requires code change)

---

### 4. High-Volatility Exclusion

**Criterion:** Flag events with `|CAR| > 10%` or `|CAR| > 3 * std(CAR)` for manual review

**Rationale:**
- Extreme price movements may be driven by non-boycott factors
- Examples: Meme stocks, macro shocks, M&A rumors
- Need to identify and exclude confounded events

**Implementation:**
1. Compute `|CAR|` for all events
2. Flag events exceeding threshold
3. Manual review: Check news/context for non-boycott causes
4. Exclude or document as confounded

**Expected Impact:**
- After earnings exclusion: ~60-70 events
- After high-volatility exclusion: ~50-60 events (estimated 10-15% exclusion rate)

**Status:** ⚠️ Not yet implemented

---

### 5. Market-Adjusted CAR Calculation

**Criterion:** Use market-adjusted returns, not raw returns

**Rationale:**
- Current CAR calculation sums raw returns (includes market movements)
- Need abnormal returns: `AR = R - R_market`
- Proper event study methodology

**Implementation:**
- Obtain market index returns (S&P 500 or relevant index)
- Compute: `ar = ret - market_ret`
- Sum `ar` over window to get CAR

**Expected Impact:**
- All CAR values will change (may be smaller in magnitude)
- Better reflects actual boycott effects (net of market movements)

**Status:** ⚠️ Not yet implemented (requires market returns data)

---

## EXPECTED SAMPLE SIZES

### Current Sample (After Basic Filters)

- **Total events:** 48 (after min_mentions=50 and basic confound exclusions)
- **News-backed (flawed definition):** 28
- **Social-only:** 20

### Clean Sample (After All Fixes)

**Estimated:**
- **Total events:** ~50-60 (after earnings and high-volatility exclusions)
- **News-backed (text-filtered):** ~0-5 (estimated)
- **Social-only:** ~45-55 (estimated)

**Note:** Text-filtered "news-backed" sample will be very small. May need to:
- Relax text filtering criteria
- Use broader time window
- Consider alternative definition (e.g., "any news in same week" as separate category)

---

## EXCLUSION CATEGORIES

### Category 1: Earnings-Confounded

**Definition:** Events with earnings announcement in `[event_date - 5, event_date + 5]`

**Examples:**
- Starbucks Gaza (Oct 30, 2023) - Q4 earnings on Nov 2
- Other events with earnings in window

**Treatment:** Exclude from main analysis, report separately

---

### Category 2: High-Volatility (Non-Boycott)

**Definition:** Events with `|CAR| > 10%` or extreme movements driven by non-boycott factors

**Examples:**
- Wendy's June 2021 - Meme stock crash
- Other events with macro/market shocks

**Treatment:** Exclude from main analysis, document as confounded

---

### Category 3: Insufficient Mentions

**Definition:** Events with `boycott_mentions < 50`

**Treatment:** Already excluded by min_mentions threshold

---

## FINAL CLEAN SAMPLE

### Inclusion Criteria (All Must Be Met)

1. ✅ `boycott_mentions >= 50`
2. ✅ No earnings announcement in `[event_date - 5, event_date + 5]`
3. ✅ `|CAR| <= 10%` OR manually verified as boycott-driven
4. ✅ Market-adjusted CAR calculated (not raw returns)

### Classification

**News-Backed (Text-Filtered):**
- ≥1 RavenPack event in `[event_date - 1, event_date + 7]` contains boycott-related terms

**Social-Only:**
- No boycott-related RavenPack events in window

**Note:** If text-filtered "news-backed" sample is too small (<5 events), consider:
- Alternative definition (e.g., "any news" as separate category)
- Broader text matching (e.g., include "controversy", "criticism")
- Longer time window

---

## SENSITIVITY ANALYSIS

### Threshold Sensitivity

**Min Mentions:**
- Current: 50
- Test: 25, 50, 100
- Impact: Sample size, signal quality

**Quantile Threshold:**
- Current: 90th percentile
- Test: 85th, 90th, 95th
- Impact: Event counts, characteristics

**CAR Window:**
- Current: [-5, +5] trading days
- Test: [-3, +3], [-5, +5], [-10, +10]
- Impact: CAR magnitude, statistical power

**High-Volatility Threshold:**
- Current: |CAR| > 10% or 3 std dev
- Test: 5%, 10%, 15%
- Impact: Exclusion rate, outlier handling

---

## DOCUMENTATION REQUIREMENTS

### For Each Event

- Event ID
- Brand
- Event date
- Week start
- Boycott mentions
- Boycott share
- News-backed flag (text-filtered)
- CAR (market-adjusted)
- Exclusion flags (earnings, high-volatility)
- Notes (manual review findings)

### Summary Statistics

- Total events (before exclusions)
- Events excluded (by category)
- Final clean sample size
- News-backed vs social-only breakdown
- CAR distribution statistics
- Sensitivity analysis results

---

## NEXT STEPS

1. **Implement all fixes** (see `RECOMMENDED_FIXES.md`)
2. **Apply exclusion criteria** to all events
3. **Document excluded events** with reasons
4. **Recalculate statistics** on clean sample
5. **Conduct sensitivity analysis** on thresholds
6. **Finalize clean sample definition** based on results

---

**END OF CLEAN SAMPLE DEFINITION DOCUMENT**

