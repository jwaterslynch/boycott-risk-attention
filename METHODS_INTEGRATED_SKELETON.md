# Methods: Integrated Pipeline Skeleton

## Overview

This document provides a skeleton for an integrated Methods section covering the entire pipeline from Brandwatch data to event study results.

## Structure

### 1. Data Sources

**Brandwatch:**
- Social media mentions from [date range]
- [Number] brands: [list]
- Coverage: [platforms, languages, regions]
- Stored in DuckDB as `silver.brandwatch_mentions`

**RavenPack:**
- News events and analytics
- Entity-level events for [brands]
- Coverage: [date range]
- Relevance/novelty thresholds: [specify]

**Refinitiv/LSEG:**
- Daily price data
- Returns, volatility
- Coverage: [date range]
- RICs: [list]

### 2. Boycott Classification

[Insert classifier description from METHODS_CLASSIFIER_VALIDATION.md]

**Key points:**
- Keyword-based classifier on combined text fields
- v2 classifier (removed "ban" after audit)
- Validated on 100-post sample (86 clearly labelable, 0 misclassifications)

### 3. Boycott Event Definition

We define boycott "events" as weeks where boycott discourse is unusually salient around a brand. Specifically:

- **Threshold:** Brand-specific quantiles (e.g., 90th percentile) of:
  - `boycott_mentions` (count)
  - `boycott_share` (boycott_mentions / total mentions)

- **Minimum volume:** Only weeks with at least [X] total mentions

- **Event flag:** A week is flagged as a boycott event if either:
  - `boycott_mentions >= brand's q_boycott_cnt`, OR
  - `boycott_share >= brand's q_boycott_share`

This yields [N] boycott events across [brands] from [date range].

### 4. News-Backed Events

We combine Brandwatch boycott events with RavenPack news events:

- **Matching:** A boycott event is "news-backed" if there is a high-relevance RavenPack event (relevance ≥ 80, novelty ≥ 80) for the same brand within ±1 week of the boycott event week.

- **Classification:**
  - **News-backed:** Both social boycott spike AND news coverage
  - **Social-only:** Social boycott spike but no matching news event

This allows us to test whether news coverage amplifies or moderates market responses to boycott attention.

### 5. Market Data and Returns

**Price data:**
- Daily closing prices from Refinitiv
- RICs: [list]
- Date range: [specify]

**Returns:**
- Log returns: `ret = log(P_t / P_{t-1})`
- Simple returns: `ret_simple = (P_t - P_{t-1}) / P_{t-1}`
- Market returns: [specify benchmark, e.g., S&P 500]

**Volatility:**
- Realized volatility: [specify window, e.g., 30-day rolling]
- [Other measures if used]

### 6. Event Study Design

**Event dates:**
- Map boycott event weeks to specific event dates (first trading day of the week)

**Event windows:**
- Pre-event: [-5, -1] trading days
- Post-event: [0, +5] trading days
- Full window: [-5, +5] trading days

**Abnormal returns:**
- Market model: `AR_{it} = R_{it} - (α_i + β_i R_{mt})`
- [Specify estimation window, e.g., [-60, -6] trading days]

**Cumulative Abnormal Returns (CAR):**
- `CAR_i = Σ AR_{it}` over event window
- Primary outcome: CAR[-5, +5]

**Controls:**
- Market returns
- Firm fixed effects
- Time fixed effects
- [Other controls]

### 7. Regression Specifications

**Main specification:**
```
CAR_i = α + β₁ NewsBacked_i + β₂ BoycottIntensity_i + β₃ Controls_i + ε_i
```

Where:
- `NewsBacked_i`: Indicator for news-backed vs. social-only events
- `BoycottIntensity_i`: [Specify measure, e.g., boycott_mentions, boycott_share]
- `Controls_i`: [List controls]

**Extensions:**
- Brand fixed effects
- Time period fixed effects
- Interaction terms
- Robustness checks (different windows, simple returns, etc.)

### 8. Robustness Checks

- **Alternative event windows:** ±3 days, ±10 days
- **Alternative return measures:** Simple returns instead of log returns
- **Exclusion criteria:** Exclude events with low boycott mentions
- **Alternative event definitions:** Different quantile thresholds
- **Placebo tests:** Random event dates

## Key Tables/Figures

1. **Table 1:** Descriptive statistics (boycott events by brand, news-backed vs. social-only)
2. **Table 2:** Event study results (mean/median CAR by group)
3. **Table 3:** Regression results (CAR on news-backed, intensity, controls)
4. **Figure 1:** Boycott intensity over time (by brand)
5. **Figure 2:** CAR distribution (news-backed vs. social-only)
6. **Figure 3:** Event timeline (example events with CAR)

## Notes

- This is a skeleton - fill in specific numbers, dates, and thresholds
- Adjust based on actual analysis results
- Include citations for standard methods (event study, market model, etc.)

