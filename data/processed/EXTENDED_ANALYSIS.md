# Extended Analysis Summary

**Created:** 2024-12-22
**Status:** Complete

---

## Executive Summary

We squeezed more from the Brandwatch data by moving beyond binary event studies. Key findings:

| Analysis | Finding | Significance |
|----------|---------|--------------|
| **Starbucks deep dive** | Gaza period (10 events) drove the result | Mean CAR = -0.78% |
| **Continuous regression** | No relationship between boycott mentions and returns | All t-stats < 1 |
| **Sustained vs spike** | Sustained campaigns show no larger effect | t = 0.55 |
| **Volatility** | Boycotts don't increase volatility | t = 0.46 |
| **Platform effects** | **Reddit-led boycotts → positive returns** | t = +2.62*** |
| **Sentiment interaction** | Negative sentiment doesn't amplify effect | t = -0.75 |
| **Geographic concentration** | No effect | t = 0.56 |

**Bottom line:** The null result is robust. The one significant finding (Reddit effect) goes in the *opposite* direction expected.

---

## Task 10: Starbucks Deep Dive

### What drove the t = -2.70?

The Starbucks effect (the only significant result) is driven by **10 Gaza-period events** (Oct-Dec 2023):

| Period | n | Mean CAR (3-day) |
|--------|---|------------------|
| Gaza (Oct-Dec 2023) | 10 | **-0.78%** |
| BLM (June 2020) | 1 | -2.43% |
| Union (Dec 2021) | 1 | +1.77% |
| Other | 1 | -0.79% |

### Top 5 Most Negative Events

| Date | CAR | Mentions | Period |
|------|-----|----------|--------|
| 2020-06-11 | -2.43% | 38 | BLM |
| 2023-12-21 | -2.26% | 9 | Gaza |
| 2023-11-19 | -1.95% | 7 | Gaza |
| 2023-12-08 | -1.63% | 13 | Gaza |
| 2023-11-27 | -1.47% | 7 | Gaza |

### Interpretation

The Starbucks effect is:
1. **Concentrated in Gaza period** — 10 of 13 events
2. **Not driven by highest-intensity days** — Peak (Oct 30, 71 mentions) isn't in top 5 negative
3. **Possibly confounded** — Nov-Dec 2023 had other factors (holiday season, general market)

**Caution:** With n=13, this could be period-specific noise rather than a causal boycott effect.

### Visualization

![Starbucks Timeline](starbucks_timeline.png)

---

## Task 6: Continuous Panel Regression

Instead of 60 binary events, we used all 2,238 brand-days with returns.

### Results

| Model | Variable | Coefficient | t-stat | p-value |
|-------|----------|-------------|--------|---------|
| Same-day | boycott_mentions_t | +0.00018 | +0.92 | 0.356 |
| Lagged | boycott_mentions_t-1 | -0.00006 | -0.29 | 0.773 |
| With controls | boycott_mentions_t-1 | -0.00004 | -0.18 | 0.857 |

### By Brand

| Brand | Coefficient | t-stat |
|-------|-------------|--------|
| starbucks | +0.00003 | +0.23 |
| chipotle | +0.00187 | +0.72 |
| wendy | -0.00074 | -0.86 |

### Interpretation

**No relationship between boycott intensity and returns.** Using continuous data (not just events) confirms the null result. The coefficients are economically tiny: a 10-mention increase predicts ~0.002% return change.

---

## Task 8: Sustained vs Spike Effects

Does campaign duration matter?

### Streak Statistics

- Max boycott streak: **67 consecutive days** (Starbucks Gaza)
- Sustained campaigns (3+ days): 66 streak-ends
- One-day spikes: 298 occurrences

### Results

| Type | n | Mean AR | t-stat |
|------|---|---------|--------|
| Sustained (3+ days) | 43 | +0.15% | +0.55 |
| Spike (1 day) | 208 | -0.01% | -0.05 |

### Regression: AR ~ streak length

- Coefficient: -0.00009
- t-stat: -1.01
- Interpretation: Each additional day → -0.009% AR (not significant)

**Conclusion:** Sustained campaigns don't have larger effects. If anything, the sign is opposite (longer streak → slightly negative, but not significant).

---

## Task 7: Alternative Outcomes

Maybe returns aren't the right outcome. What about volatility?

### Test 1: Volatility

Does boycott activity predict higher 5-day realized volatility?

- Coefficient: +0.00005
- t-stat: +0.46
- **Result: No effect**

### Test 2: Extreme Returns

Do boycotts predict larger absolute returns (more uncertainty)?

- Coefficient: +0.00008
- t-stat: +0.64
- **Result: No effect**

### Test 3: High vs Low Boycott Days

| Group | Mean Volatility | n |
|-------|-----------------|---|
| High boycott (top 10%) | 1.30% | 265 |
| Low boycott | 1.38% | 3,554 |

Difference: -0.08pp (t = -0.79, p = 0.43)

**Conclusion:** Boycotts don't increase volatility. If anything, high-boycott days have *lower* volatility (likely spurious).

---

## Task 9: Platform Effects

Do different platforms carry different signals?

### Results

| Platform | Coefficient | t-stat | Interpretation |
|----------|-------------|--------|----------------|
| Twitter | -0.93% | -1.47 | Negative but not significant |
| **Reddit** | **+1.63%** | **+2.62***| **Significant POSITIVE** |
| Tumblr | -0.34% | -0.39 | No effect |

### Comparison

| Platform-led | n | Mean AR |
|--------------|---|---------|
| Twitter-led (>50%) | 141 | -0.20% |
| Reddit-led (>50%) | 70 | +0.26% |

### Interpretation

**Reddit-led boycotts predict *positive* returns.** This is the opposite of what we'd expect.

Possible explanations:
1. **Contrarian indicator:** Reddit hype signals retail overreaction, smart money fades it
2. **Selection effect:** Reddit-heavy days might coincide with positive news
3. **Spurious:** Small sample, multiple testing

This doesn't support the "boycotts hurt stocks" hypothesis.

---

## Task 11: Sentiment Interaction

Does negative sentiment amplify the boycott effect?

### Model: AR ~ boycott_mentions + neg_share + (boycott × neg_share)

| Variable | Coefficient | t-stat |
|----------|-------------|--------|
| boycott_mentions | +0.00061 | +1.04 |
| neg_share | +0.00115 | +0.12 |
| boycott × neg_share | -0.00076 | -0.75 |

R-squared: 0.003

**Conclusion:** The interaction is not significant. Negative sentiment doesn't amplify the (already null) boycott effect.

---

## Task 12: Geographic Concentration

Are US-concentrated boycotts more relevant to US-listed stocks?

### HHI Statistics

- Mean geo_hhi: 0.49 (moderate concentration)
- 1.0 = all posts from one country
- Lower = more globally dispersed

### Results

| Group | n | Mean AR |
|-------|---|---------|
| Concentrated (high HHI) | 295 | +0.03% |
| Dispersed (low HHI) | 296 | -0.16% |

### Regression

| Variable | t-stat |
|----------|--------|
| geo_hhi | +1.08 |
| boycott × geo_hhi | +0.56 |

**Conclusion:** Geographic concentration doesn't matter. Dispersed boycotts actually have (slightly) more negative returns, but not significant.

---

## Overall Conclusions

### The Null is Robust

We tested every dimension we could think of:

| Test | Result |
|------|--------|
| Event study (60 events) | Null (except Starbucks) |
| Continuous regression (2,238 obs) | Null |
| Sustained campaigns | Null |
| Volatility | Null |
| Platform effects | **Opposite** of expected |
| Sentiment interaction | Null |
| Geographic concentration | Null |

### What About Starbucks?

The Starbucks effect (t = -2.70) is:
- Concentrated in **10 Gaza-period events**
- Potentially **confounded** by other Nov-Dec 2023 factors
- Based on **small sample** (n = 13)

With multiple testing and small samples, this could easily be a false positive.

### The Story

**Markets don't care about social media boycotts.** Professional financial news ignores them (2 mentions vs 850 social days), and the market appears to agree. This is a descriptive finding about information asymmetry between social media discourse and financial markets.

---

## Files Created

| File | Description |
|------|-------------|
| `starbucks_deep_dive.csv` | All 13 Starbucks events with CARs |
| `starbucks_timeline.png` | Visualization of boycotts and returns |
| `panel_regression_results.csv` | Continuous regression results |
| `sustained_vs_spike.csv` | Duration analysis results |
| `alternative_outcomes.csv` | Volatility analysis results |
| `platform_effects.csv` | Platform breakdown results |
| `sentiment_interaction.csv` | Sentiment interaction results |
| `geographic_effects.csv` | Geographic concentration results |

---

## Implications for Paper

### Framing Options

**Option A: Pure null result**
> "Social media boycotts do not affect stock returns, regardless of intensity, duration, platform, sentiment, or geographic concentration."

**Option B: Information asymmetry story**
> "Professional financial news filters out consumer boycotts. Markets appear to agree this information is non-material."

**Option C: Cautious Starbucks mention**
> "We find suggestive evidence that high-profile, sustained boycotts (Starbucks/Gaza) may have small negative effects, but this is based on a single brand and period, and could reflect confounds."

### Recommended Approach

Lead with the **information asymmetry story** (Option B). This is the novel contribution:
- 850 social media boycott-days
- 2 financial news mentions
- Markets show no response

The null result on returns *supports* the finding that financial news correctly filters out non-material information.
