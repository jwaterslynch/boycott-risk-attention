# CAR Analysis Summary

**Generated:** 2025-01-XX  
**Events Analyzed:** 88 (out of 107 total; 19 excluded due to missing price data for Deliveroo)

---

## Key Findings

### 1. News-Backed vs Social-Only CAR

**Overall:**
- **News-backed events (n=62):**
  - Mean CAR: **-0.0019** (-0.19%)
  - Median CAR: **0.0016** (0.16%)
  - Std: 0.0596

- **Social-only events (n=26):**
  - Mean CAR: **0.0066** (0.66%)
  - Median CAR: **-0.0138** (-1.38%)
  - Std: 0.0503

**Difference:** News-backed events have **-0.0085** lower mean CAR than social-only events.

**Interpretation:** 
- Social-only events show slightly positive average returns (0.66%)
- News-backed events show slightly negative average returns (-0.19%)
- The difference is small and may not be statistically significant
- Both groups have high variance (std ~5-6%)

### 2. Brand-Specific Patterns

| Brand | News-Backed | Mean CAR | Social-Only | Mean CAR |
|-------|-------------|----------|------------|----------|
| **Chipotle** | 32 events | 0.0003 | 6 events | 0.0080 |
| **Starbucks** | 19 events | 0.0002 | 5 events | -0.0033 |
| **Wendy's** | 11 events | -0.0117 | 15 events | 0.0093 |

**Observations:**
- **Chipotle:** Both types show positive CAR, social-only slightly higher
- **Starbucks:** News-backed slightly positive, social-only slightly negative
- **Wendy's:** News-backed negative (-1.17%), social-only positive (0.93%) - **largest difference**

### 3. Most Negative CAR Events

1. **Wendy's (2021-06-14):** CAR = -0.223 (-22.3%), news-backed, 70 mentions
2. **Chipotle (2022-10-31):** CAR = -0.125 (-12.5%), news-backed, 4 mentions
3. **Chipotle (2022-01-18):** CAR = -0.120 (-12.0%), news-backed, 4 mentions
4. **Chipotle (2022-04-25):** CAR = -0.114 (-11.4%), news-backed, 4 mentions, 21 RP events
5. **Starbucks (2020-06-15):** CAR = -0.088 (-8.8%), news-backed, 222 mentions (unionization period)

### 4. Most Positive CAR Events

1. **Chipotle (2020-05-18):** CAR = 0.127 (12.7%), news-backed, 2 mentions
2. **Starbucks (2023-11-06):** CAR = 0.123 (12.3%), news-backed, 444 mentions, 3 RP events
3. **Wendy's (2020-06-01):** CAR = 0.099 (9.9%), news-backed, 138 mentions
4. **Chipotle (2023-10-30):** CAR = 0.095 (9.5%), social-only, 21 mentions
5. **Starbucks (2023-10-30):** CAR = 0.081 (8.1%), news-backed, **5,787 mentions** (Gaza boycott)

**Notable:** The **Starbucks Gaza boycott (Oct 2023)** - the largest boycott event with 5,787 mentions - had a **positive CAR of 8.1%**. This suggests the boycott did not immediately translate to negative returns, or that other factors (market conditions, earnings, etc.) dominated.

### 5. Largest Boycott Events and Their CAR

| Brand | Date | Mentions | Share | News-Backed | CAR |
|-------|------|----------|-------|-------------|-----|
| Starbucks | 2023-10-30 | 5,787 | 83.0% | Yes (52 RP) | **+0.081** |
| Starbucks | 2023-12-04 | 1,588 | 47.8% | Yes (2 RP) | -0.046 |
| Starbucks | 2020-06-08 | 1,390 | 24.1% | Yes (45 RP) | -0.018 |
| Wendy's | 2020-10-05 | 1,022 | 54.3% | No | **+0.084** |
| Starbucks | 2023-10-23 | 1,008 | 63.8% | No | -0.023 |

**Pattern:** The largest boycott events do not necessarily have the most negative CAR. In fact, two of the top 5 largest events (Starbucks Gaza, Wendy's Oct 2020) had positive CAR.

---

## Statistical Summary

- **Overall mean CAR:** 0.0006 (0.06%)
- **Overall median CAR:** -0.0015 (-0.15%)
- **Overall std CAR:** 0.0569 (5.69%)

**Interpretation:**
- On average, boycott events have near-zero impact on returns
- High variance suggests heterogeneous effects
- Median is slightly negative, suggesting some events have large negative impacts

---

## Research Questions

### 1. Do news-backed boycotts have different price impacts than social-only?

**Finding:** News-backed events have slightly more negative mean CAR (-0.19% vs +0.66%), but the difference is small (-0.85 percentage points) and may not be statistically significant.

### 2. Does boycott intensity predict CAR?

**Finding:** The largest boycott event (Starbucks Gaza, 5,787 mentions) had positive CAR (+8.1%), suggesting intensity alone does not predict negative returns. Need regression analysis to control for other factors.

### 3. Are there brand-specific patterns?

**Finding:** Yes. Wendy's shows the largest difference: news-backed events have negative CAR (-1.17%) while social-only have positive CAR (+0.93%). Chipotle shows the opposite pattern (both positive, social-only higher).

---

## Next Steps

1. **Statistical tests:**
   - t-test for difference in means (news-backed vs social-only)
   - Non-parametric tests (Mann-Whitney U)
   - Regression with controls (market returns, brand FE, time FE)

2. **Event window analysis:**
   - Check CAR at different horizons (+1, +3, +5, +10 days)
   - Pre-event returns (to check for anticipation)
   - Volatility changes

3. **Robustness checks:**
   - Exclude outliers (e.g., Wendy's -22.3% event)
   - Alternative event date definitions
   - Market-adjusted returns (if market data available)

4. **Case studies:**
   - Deep dive into Starbucks Gaza boycott (why positive CAR?)
   - Wendy's June 2021 event (why -22.3%?)
   - Compare to known boycott outcomes from news

---

## Files Generated

- `data/processed/returns_brand_day.parquet` - Daily returns (4 brands, 6,283 days)
- `data/processed/event_list.parquet` - 88 events with dates
- `data/processed/event_windows.parquet` - Returns in [-5,+5] windows
- `data/processed/car.parquet` - CAR per event

---

## Notes

- **Deliveroo excluded:** No price data (RIC `ROO.L` invalid)
- **19 events excluded:** Deliveroo (17) + events with incomplete windows (2)
- **Event date:** First trading day of boycott event week
- **CAR window:** [-5, +5] trading days
- **Returns:** Log returns (additive)

