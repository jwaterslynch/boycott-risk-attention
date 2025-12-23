# Event Study Results: Boycott Effects on Stock Returns

**Created:** 2024-12-22
**Status:** Complete - Preliminary Findings

---

## Executive Summary

**Main Finding:** Social media boycotts show no statistically significant effect on stock returns.

| Window | Mean CAR | t-stat | n | Interpretation |
|--------|----------|--------|---|----------------|
| Same-day [0] | +0.21% | +0.82 | 49 | No effect |
| 3-day [-1,+1] | -0.09% | -0.32 | 60 | No effect |
| 5-day [-2,+2] | -0.55% | -1.77* | 60 | Marginally negative |
| 7-day [-1,+5] | -0.00% | -0.00 | 60 | No effect |
| 11-day [-5,+5] | -0.30% | -0.53 | 60 | No effect |

*Significance: * p<0.10, ** p<0.05, *** p<0.01 (two-tailed)*

**Interpretation:** Markets appear skeptical of boycott effectiveness. Social media boycott campaigns—even intense ones—do not reliably move stock prices.

---

## Methodology

### Event Definition
- **Threshold:** Top 10% of boycott mentions per brand (percentile-based)
- **Clustering:** First day of consecutive events only (avoids double-counting)
- **Sample:** 61 first-in-cluster boycott events

### Abnormal Returns
- **Model:** Market-adjusted (AR = Stock Return - S&P 500 Return)
- **Source:** Yahoo Finance (^GSPC) for market, Refinitiv for stocks

### Event Windows
| Window | Description | Trading Days |
|--------|-------------|--------------|
| [0,0] | Same-day reaction | 1 |
| [-1,+1] | Immediate (±1 day) | 3 |
| [-2,+2] | Short-term (±2 days) | 5 |
| [-1,+5] | Asymmetric (pre + 5 post) | 7 |
| [-5,+5] | Extended (±5 days) | 11 |

### Confound Flags
- **Incomplete windows:** Missing trading days in event window
- **High volatility:** |CAR| > 10% (potential other news)
- **Cluster follows:** Not first day of event cluster

---

## Results by Window

### All Events (n=60 per window, except same-day n=49)

| Window | Mean CAR | Std | t-stat | % Negative |
|--------|----------|-----|--------|------------|
| [+0,+0] | +0.21% | 1.81% | +0.82 | 49.0% |
| [-1,+1] | -0.09% | 2.19% | -0.32 | 50.0% |
| [-2,+2] | -0.55% | 2.41% | -1.77* | 56.7% |
| [-1,+5] | -0.00% | 4.30% | -0.00 | 55.0% |
| [-5,+5] | -0.30% | 4.44% | -0.53 | 55.0% |

### Clean Events Only (excluding confound flags)

| Window | Mean CAR | t-stat | n | Sig |
|--------|----------|--------|---|-----|
| [+0,+0] | +0.21% | +0.82 | 49 | |
| [-1,+1] | -0.63% | -1.21 | 24 | |
| [-2,+2] | +2.42% | +3.52 | 4 | *** |

Note: The [-2,+2] result with n=4 is an artifact—only 4 events have complete 5-day windows with no missing trading days. Not reliable.

---

## Notable Events

### Top 5 Most Negative CAR ([-1,+1] window)

| Brand | Date | CAR | Boycott Mentions | Notes |
|-------|------|-----|------------------|-------|
| wendy | 2022-05-10 | -9.10% | 4 | Likely confound (earnings?) |
| wendy | 2022-05-12 | -4.96% | 11 | Cluster with above |
| wendy | 2020-12-29 | -2.99% | 3 | Low intensity event |
| starbucks | 2020-06-11 | -2.43% | 38 | BLM/George Floyd protests |
| starbucks | 2023-12-21 | -2.26% | 9 | Gaza boycott period |

### Top 5 Most Positive CAR ([-1,+1] window)

| Brand | Date | CAR | Boycott Mentions | Notes |
|-------|------|-----|------------------|-------|
| wendy | 2021-05-19 | +2.60% | 3 | Low intensity |
| wendy | 2021-03-09 | +2.55% | 3 | Low intensity |
| wendy | 2020-06-02 | +1.68% | 16 | Counter to boycott during BLM |
| wendy | 2022-03-29 | +1.39% | 3 | Low intensity |
| chipotle | 2021-06-09 | +1.31% | 3 | Low intensity |

### Key Observations

1. **Highest-intensity events don't show largest CARs:**
   - Starbucks Gaza boycott (2023-10-30, 71 mentions): Not in top 5 negative
   - Starbucks BLM period (2020-06-11, 38 mentions): -2.43% (rank #4)

2. **Wendy's dominates extreme CARs:**
   - Most negative and positive events are Wendy's
   - Likely due to smaller market cap (higher volatility)

3. **Cluster effects visible:**
   - Multiple events in same period (e.g., Wendy's May 2022)

---

## Interpretation

### Why No Significant Effect?

1. **Market Skepticism:** Investors don't believe boycotts materially impact revenue
2. **Information Already Priced:** By time boycott peaks on social media, markets may have already reacted
3. **Noise Dominates Signal:** Boycott mentions are small relative to total brand discussion
4. **Short-Term Window:** Effects may be too transient to detect

### Comparison with News Coverage Finding

| Source | Boycott Coverage | Stock Effect |
|--------|-----------------|--------------|
| Social Media | 850 brand-days | Not significant |
| Financial News | 2 incidental mentions | N/A (no events) |

**Implication:** Financial news ignores boycotts, and markets appear to agree they're not material.

---

## Limitations

1. **Small Sample:** 61 first-in-cluster events, ~24 clean events
2. **Threshold Sensitivity:** Results may change with different event definitions
3. **Confounds:** Cannot rule out other news driving returns on boycott days
4. **US Only:** Excludes Deliveroo (UK-listed)
5. **Period-Specific:** 2019-2023 may not generalize

---

## Files

| File | Description |
|------|-------------|
| `event_study_cars.csv` | All CAR calculations |
| `event_study_cars.parquet` | Same, parquet format |
| `sp500_daily_returns.csv` | Market benchmark data |
| `layer2_brand_day_panel.parquet` | Panel with all variables |

---

## Reproducibility

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python src/etl/build_event_study.py
```

---

## Next Steps

1. **Robustness Checks:**
   - Alternative thresholds (p95, p85, absolute)
   - Different event windows
   - Exclude high-volatility periods (COVID, meme stocks)

2. **Heterogeneity Analysis:**
   - By brand (Starbucks vs others)
   - By boycott intensity (top 5% vs top 10%)
   - By boycott type (political vs corporate)

3. **Cross-Sectional:**
   - Does virality (echo_ratio) predict stronger effects?
   - Does sentiment intensity matter?

4. **Write-Up:**
   - Frame as "null result" with descriptive finding
   - Emphasize news coverage gap as contribution
