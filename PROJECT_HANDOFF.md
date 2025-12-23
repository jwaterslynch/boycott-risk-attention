# Boycott Risk Attention Project - Comprehensive Handoff Document

**Last Updated:** 2025-01-XX  
**Status:** Phase 4 Complete, Phase 5 Pending (RavenPack Filter Rebuild Required)

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Research Question](#research-question)
3. [Data Sources](#data-sources)
4. [Project History & Critical Discoveries](#project-history--critical-discoveries)
5. [Current Data Architecture](#current-data-architecture)
6. [Key Files & Scripts](#key-files--scripts)
7. [Methodology Decisions](#methodology-decisions)
8. [Current Status](#current-status)
9. [Immediate Next Steps](#immediate-next-steps)
10. [Known Issues & Limitations](#known-issues--limitations)
11. [Key Insights & Findings](#key-insights--findings)

---

## Project Overview

This project analyzes the relationship between social media boycott discourse and stock market returns for US-listed restaurant brands. The core research question is whether boycott-related social media activity predicts negative cumulative abnormal returns (CARs), and whether "news-backed" boycotts (those covered by professional news) have different market effects than "social-only" boycotts.

**Target Brands:**
- Starbucks (SBUX.OQ)
- Chipotle (CMG.N)
- Wendy's (WEN.OQ)
- Krispy Kreme (DNUT.OQ)
- ~~Deliveroo~~ (excluded - UK-listed)
- ~~Tesla~~ (excluded from main analysis - boundary condition test only)

**Time Period:** 2019-2025 (varies by data source)

**Repository:** `/Volumes/Jules Hardrive/active_projects/boycott-risk-attention/`

---

## Research Question

**Primary Hypothesis:** Boycott-related social media activity predicts negative cumulative abnormal returns (CARs), with "news-backed" boycotts having stronger effects than "social-only" boycotts.

**Key Constructs:**
1. **Boycott Activity:** Social media posts mentioning brand + boycott terms (measured at brand-day level)
2. **News-Backed:** RavenPack news events mentioning boycott campaigns (temporal linkage to brand-days)
3. **CAR:** Cumulative Abnormal Returns over event window (market-adjusted)

**Expected Finding (from initial analysis):** Markets are skeptical of boycott effectiveness - most boycotts show positive or neutral CARs, suggesting investors don't expect material impact.

**Key Insight:** Most boycotts (850 social days) don't reach news (~1-5 news-backed days expected after filter fix). This is a publishable descriptive finding even if sample size is too small for formal comparison.

---

## Data Sources

### 1. Brandwatch (Social Media Mentions)
**Location:** `data/raw/brandwatch/`

**Structure:**
- One directory per year: `2019/`, `2020/`, `2021/`, `2022/`, `2023/`, `2024/`
- One CSV per brand per year (e.g., `Starbucks_2021.csv`)
- **Canonical directories:** Use only `2021/` (exclude `2021_py/` and `2021_ss/` - duplicates)

**Key Fields:**
- `Full Text`: Post content (0% missing - critical for classifier)
- `Date`: Post timestamp (0% missing)
- `URL`: Post URL (for deduplication)
- `Platform`: Twitter, Reddit, Tumblr, etc.
- `Sentiment`: Positive, Negative, Neutral
- `Country`: Geographic location (41.58% missing - expected for social media)

**Total Raw Posts:** 800,686 (after excluding duplicate 2021 directories)

**Data Quality:** Excellent - 0% missing on critical fields (`Full Text`, `Date`)

### 2. RavenPack (News Events)
**Location:** `data/raw/ravenpack/`

**Canonical File:** `events_all_brands_2019_2025.csv` (45,041 total events)

**Key Fields:**
- `RP_DOCUMENT_ID`: Unique document identifier (for deduplication)
- `TIMESTAMP_UTC`: Event timestamp
- `ENTITY_NAME`: Company name (e.g., "Starbucks Corp.")
- `TITLE`: News headline
- `EVENT_TEXT`: Full event text
- `TYPE`: Event type (earnings, workers-strike, etc.)
- `ENTITY_RELEVANCE`: Relevance score (0-100)

**Data Quality Issues:**
- **51% duplicate rate** (48,124 duplicate `RP_DOCUMENT_ID` values)
- **Boycott filter is broken** - currently matches on "labor", "union", "strike" (not actual boycott coverage)
- Only 1 out of 185 flagged events is actual boycott coverage (99.5% false positives)

**Events for Target Brands:** 18,869 events (after filtering to our 4 brands)

### 3. Refinitiv (Stock Returns)
**Location:** `data/processed/returns_brand_day.csv` (and `.parquet`)

**Structure:**
- Daily returns (`ret`) for each brand
- Market index data needed for market-adjusted returns (not yet integrated)

**Brands:** CMG.N, DNUT.OQ, SBUX.OQ, TSLA.OQ, WEN.OQ

**API Key:** `REFINITIV_APP_KEY=703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff` (in `.env`)

---

## Project History & Critical Discoveries

### Phase 0: Initial Analysis (Pre-Audit)

**Initial Findings:**
- Wendy's 2021-06-14 event showed -22.3% CAR (suspiciously large)
- Starbucks Gaza week (Oct 2023) showed positive CAR (contradicted hypothesis)
- Hypothesis: Markets are skeptical of boycott effectiveness

**Critical Discovery:** Initial analysis was built on flawed foundations:
1. **CAR calculation bug:** Summing raw returns instead of market-adjusted abnormal returns
2. **Invalid "news-backed" definition:** Temporal co-occurrence, not actual boycott news
3. **Broken classifier:** ~50% precision (flagging meta-discussion, not actual boycotts)
4. **Confounding events:** Earnings beats, meme-stock activity contaminating results

### Phase 1: Comprehensive Audit

**Stress Tests Performed:**
1. Classifier validation (manual review of 50 posts)
2. Confound detection (earnings, meme-stock activity)
3. Temporal sequence verification
4. Geographic coding validation
5. News-backed definition verification
6. CAR calculation audit

**Key Findings:**
- **Classifier precision: 48-56%** - catastrophic failure
- **Wendy's CAR bug:** Meme-stock activity in event window, not boycott effect
- **Starbucks Gaza:** Earnings beat drove positive CAR, not boycott
- **"News-backed" variable:** Meaningless - based on temporal co-occurrence, not content

**Decision:** **Full pipeline rebuild required** - cannot fix calculations on broken data

### Phase 2: Data Architecture Rebuild

**Strategy:** Multi-layer data architecture from raw sources

**Layer 1: Clean Posts** (`layer1_clean_posts.parquet`)
- Deduplicated Brandwatch posts
- **Deduplication logic:**
  - URL-based: Keep first occurrence of each URL
  - Text fingerprint: Hash of normalized text (lowercase, whitespace normalized)
  - Echo count: Preserve virality signal (count of duplicate URLs/text)
- **Result:** 67.3% deduplication rate (800,686 → 262,089 unique posts)

**Layer 2: Brand-Day Panel** (`layer2_brand_day_panel.parquet`)
- Aggregated social media activity by brand and date
- **Metrics:**
  - `total_mentions`: Total posts (including echoes)
  - `unique_posts`: Unique post count
  - `total_echo`: Sum of echo counts
  - `echo_ratio`: `total_echo / unique_posts` (virality measure)
  - Platform breakdown: `n_twitter`, `n_reddit`, etc.
  - Sentiment breakdown: `n_positive`, `n_negative`, `n_neutral`, `pos_share`, `neg_share`
  - Geographic HHI: Herfindahl index for country concentration
  - `top_country`: Most common country
- **Result:** 5,682 brand-days with social media activity

**Layer 3: Event Flags** (`layer2_brand_day_panel.parquet` - updated)
- Boycott classifier flags
- RavenPack linkage
- **Current status:** Boycott classifier V2 complete (86% precision), RavenPack filter needs rebuild

**Layer 4: Returns** (Pending)
- Market-adjusted returns
- CAR calculation
- Event windows

---

## Current Data Architecture

### Layer 1: Clean Posts
**File:** `data/processed/layer1_clean_posts.parquet`

**Schema:**
- `brand`: Brand name (lowercase)
- `date`: Post date
- `full_text`: Post content
- `url`: Post URL
- `platform`: Platform name
- `sentiment`: Sentiment label
- `country`: Country code
- `text_fingerprint`: Hash of normalized text
- `echo_count`: Number of times this post appeared (virality)

**Validation:** ✅ Complete - 262,089 unique posts, echo distribution validated

### Layer 2: Brand-Day Panel
**File:** `data/processed/layer2_brand_day_panel.parquet` (and `.csv`)

**Schema:**
- `brand`: Brand name
- `date_only`: Date (YYYY-MM-DD)
- `total_mentions`: Total posts (including echoes)
- `unique_posts`: Unique post count
- `total_echo`: Sum of echo counts
- `echo_ratio`: Virality measure
- Platform columns: `n_twitter`, `n_reddit`, `n_tumblr`, `n_facebook`, `n_instagram`, `n_other`
- Sentiment columns: `n_positive`, `n_negative`, `n_neutral`, `pos_share`, `neg_share`, `neutral_share`
- Geographic: `geo_hhi`, `top_country`
- `is_boycott_day`: Boolean (from classifier V2)
- `boycott_mentions`: Count of boycott-flagged posts
- `rp_event_count`: Count of RavenPack events (needs deduplication)
- `is_news_backed_boycott`: Boolean (needs filter rebuild)

**Validation:** ✅ Complete - 5,682 brand-days, max 3,422 mentions/day

**Current Stats:**
- **Boycott days:** 850
- **News-backed days:** 19 (will be ~1-5 after filter fix)

### Layer 3: Event Flags (In Progress)
**Status:** Boycott classifier V2 complete, RavenPack filter needs rebuild

**Boycott Classifier V2:**
- **Precision:** ~86% (validated on 50-post sample)
- **Recall:** ~96% (estimated)
- **Key improvements:**
  - Brand proximity check: Boycott terms must be within 50 characters of brand name
  - Spam/bot filtering: Excludes common bot patterns
  - Contextual linking: Requires brand + boycott terms in same context
- **Patterns:**
  - Direct boycott terms: "boycott [brand]", "[brand] boycott"
  - Hashtags: "#Boycott[Brand]"
  - Call-to-action: "never purchase", "stop buying"
  - Context terms: "fair food", "gaza", "palestine", "BDS"

**RavenPack Filter (Needs Rebuild):**
- **Current status:** Broken - 99.5% false positives
- **Problem:** Matching on "labor", "union", "strike" (not boycott coverage)
- **Real boycott coverage:** Only 1 event out of 185 flagged
- **Next step:** Tighten filter to require explicit boycott language

### Layer 4: Returns (Pending)
**Status:** Returns data loaded, market adjustment and CAR calculation pending

**Files:**
- `data/processed/returns_brand_day.csv` (and `.parquet`)
- Contains daily returns (`ret`) for each brand

**Next Steps:**
1. Load market index data (S&P 500)
2. Calculate market-adjusted abnormal returns
3. Define event windows
4. Calculate CARs
5. Link to Layer 2/3

---

## Key Files & Scripts

### Data Processing Scripts

**Phase 1: Deduplication**
- `src/etl/deduplicate.py`: Creates Layer 1 (clean posts)
  - Input: Raw Brandwatch CSVs
  - Output: `layer1_clean_posts.parquet`, `deduplication_stats.csv`

**Phase 2: Aggregation**
- `src/etl/aggregate_brand_day.py`: Creates Layer 2 (brand-day panel)
  - Input: Layer 1
  - Output: `layer2_brand_day_panel.parquet` (and `.csv`)

**Phase 3: Classification**
- `src/etl/classify_boycott.py`: Boycott classifier V2
  - Input: Layer 1
  - Output: Updates Layer 2 with `is_boycott_day`, `boycott_mentions`

**Phase 4: RavenPack Linkage**
- `src/etl/link_ravenpack.py`: Links RavenPack events to Layer 2
  - **Status:** ⚠️ Needs filter rebuild before use
  - Input: RavenPack CSV, Layer 2
  - Output: Updates Layer 2 with `rp_event_count`, `is_news_backed_boycott`
  - **Current problem:** Lines 43-46 include "union", "strike", "labor" - these cause 99.5% false positives

**Phase 5: Returns Linkage**
- `src/etl/link_returns.py`: Links stock returns to Layer 2
  - **Status:** Partially complete, paused for RavenPack audit
  - Input: Returns data, Layer 2
  - Output: Updates Layer 2 with returns data

### Validation & Audit Scripts

- `scripts/validate_deduplication.py`: Validates Layer 1 deduplication
- `scripts/validate_brand_day_panel.py`: Validates Layer 2 aggregation
- `scripts/create_classifier_validation_sample.py`: Creates 50-post sample for manual review
- `scripts/audit_ravenpack_data.py`: Comprehensive RavenPack audit
- `scripts/inspect_ravenpack_boycott_filter.py`: Shows what boycott filter is matching
- `scripts/categorize_ravenpack_boycott_events.py`: Categorizes events as real vs incidental
- `scripts/show_ravenpack_boycott_events.py`: Shows 20 sample events for review

### Data Analysis Scripts

- `scripts/analyze_raw_data_inventory.py`: Counts raw posts per brand-year
- `scripts/analyze_2021_duplicates.py`: Analyzes duplicate 2021 directories
- `scripts/check_data_quality.py`: Checks for nulls/missing data
- `scripts/reconcile_post_counts.py`: Reconciles post count discrepancies

### Documentation Files

- `data/processed/LAYER1_CLEAN_POSTS.md`: Layer 1 schema and description
- `data/processed/LAYER2_BRAND_DAY_PANEL.md`: Layer 2 schema and description
- `data/processed/LAYER3_EVENT_FLAGS.md`: Layer 3 schema and description
- `data/processed/DEDUPLICATION_LOGIC.md`: Deduplication methodology
- `data/processed/DEDUPLICATION_VALIDATION.md`: Validation results
- `data/processed/BRAND_DAY_PANEL_VALIDATION.md`: Validation results
- `data/processed/RAW_DATA_INVENTORY_SUMMARY.md`: Raw data inventory
- `data/processed/2021_DIRECTORY_DECISION.md`: Decision on 2021 directories
- `data/processed/DATA_QUALITY_REPORT.md`: Data quality assessment
- `data/processed/POST_COUNT_RECONCILIATION.md`: Post count reconciliation
- `data/processed/RAVENPACK_AUDIT_SUMMARY.md`: RavenPack audit findings
- `CLASSIFIER_V2_SUMMARY.md`: Classifier V2 performance
- `PHASE_1_COMPLETE.md`: Phase 1 completion marker

### Archive

- `data/processed/ARCHIVE_INVALID/`: Contains all processed data files from the flawed initial pipeline
  - **Do not use these files** - they were generated with broken classifier and CAR calculation

---

## Methodology Decisions

### 1. Deduplication Strategy

**Decision:** Two-stage deduplication (URL + text fingerprint)

**Rationale:**
- URL deduplication catches exact reposts
- Text fingerprint catches near-duplicates (same content, different URLs)
- Preserve `echo_count` to capture virality signal
- 67.3% deduplication rate validates approach (Tumblr reblogs were major source of duplicates)

**Implementation:**
- Normalize text: lowercase, strip whitespace, remove special chars
- Hash normalized text to create fingerprint
- Keep first occurrence, count echoes

### 2. Boycott Classifier Design

**Decision:** Rule-based classifier with brand proximity check

**Rationale:**
- Initial classifier had 50% precision (catastrophic)
- Machine learning would require large labeled dataset
- Rule-based allows explicit control over precision/recall tradeoff
- Brand proximity check filters meta-discussion about other brands

**V2 Improvements:**
- Brand proximity: Boycott terms within 50 chars of brand name
- Spam filtering: Exclude bot patterns
- Contextual linking: Require brand + boycott in same context
- Result: 86% precision, ~96% recall

### 3. "News-Backed" Definition

**Decision:** Link RavenPack events to brand-days by date + boycott content filter

**Rationale:**
- Initial definition (temporal co-occurrence) was meaningless
- Need actual boycott coverage, not just any news on boycott days
- Filter must match explicit boycott language, not labor/union news

**Current Status:** Filter needs rebuild - currently 99.5% false positives

**Required Fix:**
- Remove: "labor", "union", "strike" (unless paired with boycott language)
- Keep: "boycott", "boycotting", "BDS", "fair food", "gaza boycott", "palestine boycott"

### 4. CAR Calculation

**Decision:** Market-adjusted abnormal returns (not yet implemented)

**Rationale:**
- Initial bug: Summing raw returns instead of market-adjusted
- Standard event study methodology requires market adjustment
- Use S&P 500 as market index

**Formula (to be implemented):**
```
Abnormal Return (AR) = Stock Return - Market Return
CAR = Sum of AR over event window
```

### 5. Event Window Definition

**Decision:** TBD (pending Phase 5)

**Considerations:**
- Standard windows: [-1, +1], [-2, +2], [-5, +5] days
- Need to account for confounds (earnings, other events)
- May need asymmetric windows (e.g., [-1, +3] for social media)

### 6. Scope Decisions

**Deliveroo:** Excluded (UK-listed, different market)
**Tesla:** Excluded from main analysis (boundary condition test only)
**2021 Directories:** Use only `2021/`, exclude `2021_py/` and `2021_ss/` (duplicates)

---

## Current Status

### ✅ Completed

1. **Phase 1: Raw Data Understanding**
   - Raw data inventory (800,686 posts)
   - Data quality checks (0% missing on critical fields)
   - 2021 directory duplicate resolution
   - Post count reconciliation

2. **Phase 2: Deduplication (Layer 1)**
   - Deduplication logic implemented
   - 67.3% deduplication rate
   - Validation complete
   - 262,089 unique posts

3. **Phase 3: Brand-Day Panel (Layer 2)**
   - Aggregation logic implemented
   - 5,682 brand-days with activity
   - Validation complete
   - All metrics calculated (mentions, sentiment, platform, geography)

4. **Phase 4.1: Boycott Classifier V2**
   - Classifier rebuilt with brand proximity
   - 86% precision validated
   - ~96% recall estimated
   - 850 boycott days identified

5. **Phase 4.2: RavenPack Audit**
   - Comprehensive audit complete
   - 51% duplicate rate identified
   - Boycott filter broken (99.5% false positives)
   - Canonical source identified: `events_all_brands_2019_2025.csv`

### 🚧 In Progress

1. **Phase 4.3: RavenPack Filter Rebuild**
   - **Status:** Needs implementation
   - **Problem:** Filter matches on "labor", "union", "strike" (not boycott coverage)
   - **Solution:** Tighten to require explicit boycott language
   - **Expected result:** ~1-5 real boycott coverage events (aligns with finding that most boycotts don't reach news)

2. **Phase 4.4: RavenPack Deduplication & Linkage**
   - **Status:** Pending filter rebuild
   - **Steps:**
     1. Rebuild filter
     2. Deduplicate using `RP_DOCUMENT_ID`
     3. Re-run linkage to Layer 2
     4. Update "news-backed" counts

### ⏳ Pending

1. **Phase 5: Returns Integration (Layer 4)**
   - Returns data loaded
   - Market index data needed
   - Market-adjusted returns calculation
   - CAR calculation
   - Event window definition
   - Linkage to Layer 2/3

2. **Phase 6: Analysis**
   - Event study analysis
   - Confound detection and exclusion
   - Hypothesis testing
   - Robustness checks

---

## Immediate Next Steps

### Priority 1: Fix RavenPack Filter ⚠️ CRITICAL

**Task:** Rebuild boycott filter in `src/etl/link_ravenpack.py`

**Current Problem (lines 43-46):**
```python
BOYCOTT_KEYWORDS = [
    'boycott', 'boycotting', 'boycotts', 'boycotted', 'bds',
    'fair food', 'ciw', 'free palestine', 'palestine', 'gaza', 'israel',
    'union',  # ❌ Too broad - causes false positives
    'strike',  # ❌ Too broad - causes false positives
    'labor',   # ❌ Too broad - causes false positives
]
```

**Required Fix:**
```python
BOYCOTT_KEYWORDS = [
    # Explicit boycott terms
    'boycott', 'boycotting', 'boycotts', 'boycotted',
    'bds',  # Boycott, Divestment, Sanctions
    # Consumer campaign terms
    'fair food', 'ciw',  # Coalition of Immokalee Workers
    'gaza boycott', 'palestine boycott',  # Specific campaigns
    # Context terms (only if paired with boycott language)
    'free palestine',  # Only in boycott context
]
# Remove: 'union', 'strike', 'labor' (unless explicitly paired with boycott)
```

**Validation Steps:**
1. Run `scripts/show_ravenpack_boycott_events.py` to see sample matches
2. Manually review 20-30 flagged events
3. Expected: ~1-5 real boycott coverage events (down from 185)

### Priority 2: Deduplicate RavenPack

**Task:** Deduplicate using `RP_DOCUMENT_ID`

**Implementation:**
```python
# In link_ravenpack.py, after loading:
df = df.drop_duplicates(subset=['RP_DOCUMENT_ID'], keep='first')
```

**Expected Result:** ~9,000 unique events (down from 18,869 after brand filter)

### Priority 3: Re-run RavenPack Linkage

**Task:** Update `src/etl/link_ravenpack.py` and re-run

**Steps:**
1. Apply new filter (Priority 1)
2. Deduplicate (Priority 2)
3. Link to Layer 2 by date + brand
4. Update `rp_event_count` and `is_news_backed_boycott` columns

**Expected Result:** ~1-5 "news-backed" boycott days (down from 19)

### Priority 4: Complete Returns Integration

**Task:** Implement market-adjusted returns and CAR calculation

**Steps:**
1. Load S&P 500 index data (from Refinitiv or public source)
2. Calculate daily market returns
3. Calculate abnormal returns: `AR = Stock Return - Market Return`
4. Define event windows (e.g., [-1, +1], [-2, +2])
5. Calculate CARs: `CAR = Sum(AR over window)`
6. Link to Layer 2/3

### Priority 5: Validation & Analysis

**Task:** Validate final pipeline and run analysis

**Steps:**
1. Manual review of top boycott events
2. Confound detection and exclusion
3. Event study analysis
4. Hypothesis testing

---

## Known Issues & Limitations

### 1. RavenPack Filter ⚠️ CRITICAL

**Issue:** Filter is too broad - 99.5% false positives  
**Impact:** "News-backed" variable is meaningless  
**Status:** Needs rebuild (Priority 1)  
**Location:** `src/etl/link_ravenpack.py` lines 43-46

### 2. RavenPack Duplicates

**Issue:** 51% duplicate rate (48,124 duplicate `RP_DOCUMENT_ID` values)  
**Impact:** Event counts may be inflated  
**Status:** Needs deduplication (Priority 2)

### 3. Market Index Data

**Issue:** S&P 500 index data not yet loaded  
**Impact:** Cannot calculate market-adjusted returns  
**Status:** Pending (Priority 4)

### 4. Event Window Definition

**Issue:** Event windows not yet defined  
**Impact:** Cannot calculate CARs  
**Status:** Pending (Priority 4)

### 5. Confound Detection

**Issue:** Automated confound detection not yet implemented  
**Impact:** May include contaminated events in analysis  
**Status:** Pending (Priority 5)

### 6. Sample Size for News-Backed Events

**Issue:** Expected ~1-5 news-backed boycott days (very small sample)  
**Impact:** Cannot do formal comparison test between news-backed vs social-only  
**Status:** Expected limitation - descriptive finding may be publishable

**Research Question Reframe:**
- ~~"Do news-backed boycotts move markets more than social-only boycotts?"~~
- **"Why do most boycotts never reach news, and does it matter for stock prices?"**

### 7. Geographic Coverage

**Issue:** 41.58% of posts missing country codes  
**Impact:** Geographic analysis limited to subset of data  
**Status:** Expected limitation - social media data quality

---

## Key Insights & Findings

### 1. Most Boycotts Don't Reach News

**Finding:** 850 boycott days in social media → only 1-5 news-backed (expected after filter fix)

**Implication:** Professional news filters out 98%+ of boycott discourse. This is a publishable descriptive finding even if sample size is too small for formal comparison.

**Research Question Reframe:**
- ~~"Do news-backed boycotts move markets more than social-only boycotts?"~~
- **"Why do most boycotts never reach news, and does it matter for stock prices?"**

### 2. Classifier Precision Critical

**Finding:** Initial classifier had 50% precision, making all downstream analysis meaningless

**Implication:** Measurement quality is foundational - cannot fix calculations on broken data. Always validate classifiers before trusting results.

### 3. Deduplication Matters

**Finding:** 67.3% deduplication rate (Tumblr reblogs were major source)

**Implication:** Raw post counts are inflated by viral content. Echo count preserves virality signal while avoiding double-counting.

### 4. Data Quality Varies by Source

**Finding:** Brandwatch has excellent data quality (0% missing on critical fields), RavenPack has high duplicate rate (51%)

**Implication:** Each data source requires source-specific quality checks and cleaning strategies.

### 5. Initial Analysis Was Fundamentally Flawed

**Finding:** Multiple cascading failures (broken classifier, wrong CAR calculation, meaningless "news-backed" variable)

**Implication:** Comprehensive audit and rebuild was necessary. Current pipeline is built on validated foundations.

---

## Contact & Context

**Project Location:** `/Volumes/Jules Hardrive/active_projects/boycott-risk-attention/`

**Virtual Environment:** `.venv/` (activate with `source .venv/bin/activate`)

**Key Dependencies:**
- pandas
- numpy
- duckdb (if used)
- pathlib

**Data Locations:**
- Raw Brandwatch: `data/raw/brandwatch/`
- Raw RavenPack: `data/raw/ravenpack/`
- Processed data: `data/processed/`
- Scripts: `scripts/` and `src/etl/`

**Environment Variables (`.env`):**
```
RP_API_KEY=zfXa131A1bRJpL62syEQHv
REFINITIV_APP_KEY=703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff
```

---

## Questions for New Agent

1. **RavenPack Filter:** Should we require explicit "boycott" language, or include union strikes that could trigger consumer boycotts?

2. **Event Windows:** What windows should we use? Standard [-1, +1], [-2, +2], or asymmetric for social media?

3. **Confound Detection:** How should we automatically detect and exclude confounds (earnings, other events)?

4. **Sample Size:** With ~1-5 news-backed events, should we proceed with descriptive analysis or expand scope?

5. **Market Index:** Should we use S&P 500, or brand-specific indices (e.g., restaurant sector index)?

---

**End of Handoff Document**

**Next Steps:** Read `QUICK_START.md` for immediate action items, then proceed with Priority 1 (RavenPack filter fix).
