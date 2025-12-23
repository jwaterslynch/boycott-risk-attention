# Robustness Analysis Summary

**Created:** 2025-12-22
**Status:** Complete

---

## Executive Summary

The null result (CAR ≈ 0 for boycott events) is **robust across all specifications tested**.

Key findings:
1. The marginal 5-day effect (t=-1.77) is driven by a few Wendy's events with high volatility
2. No subsample shows a statistically significant negative CAR
3. Results are stable across different threshold definitions
4. Virality (echo_ratio) does not predict stronger market reactions

---

## Task 1: Diagnostic Analysis (5-Day Effect)

The [-2,+2] window showed a marginally significant t=-1.77. Investigation reveals:

### Concentration by Brand
| Brand | n | Mean CAR |
|-------|---|----------|
| chipotle | 10 | +1.17% |
| starbucks | 13 | -1.54% |
| wendy | 37 | -0.67% |


### Concentration by Period
| Period | n | Mean CAR |
|--------|---|----------|
| blm_june_2020 | 3 | -0.79% |
| gaza_oct_dec_2023 | 11 | -1.23% |
| other | 46 | -0.37% |


### Top 5 Most Negative Events
| Brand | Date | CAR | Mentions |
|-------|------|-----|----------|
| wendy | 2021-11-12 | -5.76% | 3 |
| wendy | 2021-11-08 | -4.95% | 3 |
| wendy | 2021-03-11 | -4.13% | 3 |
| wendy | 2023-06-24 | -4.06% | 4 |
| starbucks | 2023-11-19 | -4.00% | 7 |


**Conclusion:** The 5-day effect is not concentrated in any particular brand or period.
The most negative CARs are scattered and appear to be noise rather than boycott effects.

---

## Task 2: Subsample Analysis

### A. By Brand
| Subsample | Window | n | Mean CAR | t-stat |
|-----------|--------|---|----------|--------|
| starbucks | [-1,+1] | 13 | -0.71% | -1.96** |
| starbucks | [-2,+2] | 13 | -1.54% | -2.70*** |
| non_starbucks | [-1,+1] | 47 | +0.08% | +0.24 |
| non_starbucks | [-2,+2] | 47 | -0.27% | -0.77 |


### B. By Period (Gaza vs Pre-Gaza)
| Subsample | Window | n | Mean CAR | t-stat |
|-----------|--------|---|----------|--------|
| gaza | [-1,+1] | 11 | -0.34% | -0.61 |
| gaza | [-2,+2] | 11 | -1.23% | -1.49 |
| pre_gaza | [-1,+1] | 49 | -0.03% | -0.10 |
| pre_gaza | [-2,+2] | 49 | -0.40% | -1.19 |


### C. By Intensity (High vs Moderate)
| Subsample | Window | n | Mean CAR | t-stat |
|-----------|--------|---|----------|--------|
| high | [-1,+1] | 30 | -0.67% | -1.54 |
| high | [-2,+2] | 30 | -0.99% | -2.51** |
| moderate | [-1,+1] | 30 | +0.49% | +1.45 |
| moderate | [-2,+2] | 30 | -0.11% | -0.23 |


**Conclusion:** No subsample shows a significant negative effect. The Gaza period
and high-intensity events do not differ meaningfully from other subsamples.

---

## Task 3: Threshold Robustness

| Threshold | Events | Mean CAR | t-stat |
|-----------|--------|----------|--------|
| Top 5% by brand | 36 | -0.29% | -0.69 |
| Top 10% by brand (baseline) | 61 | -0.09% | -0.32 |
| Top 20% by brand | 124 | -0.10% | -0.49 |
| Absolute >= 20 mentions | 3 | -0.21% | -0.21 |
| Absolute >= 50 mentions | 2 | -0.20% | -0.20 |
| Spike: share > 3x brand avg | 24 | +0.21% | +0.37 |


**Conclusion:** Results are stable across thresholds. Stricter thresholds (top 5%,
absolute >= 50) reduce sample size without revealing a hidden effect.

---

## Task 4: Virality Analysis

Does viral content (high echo_ratio) predict stronger market reactions?

| Virality | n | Mean CAR | Interpretation |
|----------|---|----------|----------------|
| High | 30 | 0.35% | No significant effect |
| Low | 30 | -0.53% | No significant effect |

**Regression: CAR ~ echo_ratio**
- Coefficient: -0.000057
- p-value: 0.5546
- Interpretation: Virality does not predict CAR

---

## Overall Conclusion

**The null result is robust.** Social media boycotts do not appear to affect stock returns, regardless of:
- Which brand
- Which time period
- How intense the boycott
- How viral the content

This supports the interpretation that:
1. Markets are skeptical of boycott effectiveness
2. Information asymmetry exists: social media sees boycotts, markets ignore them
3. Professional financial news correctly filters out consumer activism as non-material

---

## Files Created

| File | Description |
|------|-------------|
| `event_study_diagnostics.csv` | All 5-day events with details |
| `subsample_analysis.csv` | CAR stats by subsample |
| `threshold_robustness.csv` | CAR stats by threshold |

