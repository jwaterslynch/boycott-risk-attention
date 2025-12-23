# Layer 4: Returns and Abnormal Returns

**Created:** 2024-12-22
**Status:** Complete

---

## Overview

Layer 4 adds market-adjusted abnormal returns to the brand-day panel, enabling event study analysis of boycott effects on stock prices.

---

## Data Sources

### Stock Returns
- **Source:** Already in Layer 2 (from Refinitiv via `returns_brand_day.parquet`)
- **Column:** `stock_return` (log returns)
- **Coverage:** 2,847 brand-days with stock returns (50% of panel)

### Market Returns
- **Source:** S&P 500 (^GSPC) via Yahoo Finance
- **File:** `data/processed/sp500_daily_returns.csv`
- **Column:** `market_return` (simple percentage change)
- **Date Range:** 2019-12-02 to 2024-01-29
- **Trading Days:** 1,046

---

## Abnormal Returns Calculation

**Formula:**
```
abnormal_return = stock_return - market_return
```

This is the market-adjusted model (simplest form). We do not use CAPM betas because:
1. Event study windows are short (±5 days)
2. Restaurant stocks have beta ≈ 1 anyway
3. Simpler specification reduces degrees of freedom concerns

**Coverage:**
- Brand-days with stock returns: 2,847
- Brand-days with market returns: 3,925
- Brand-days with abnormal returns: 2,847

---

## Columns Added to Panel

| Column | Type | Description |
|--------|------|-------------|
| `market_return` | float | S&P 500 daily return |
| `abnormal_return` | float | Stock return minus market return |
| `is_boycott_event` | bool | True if in top 10% of boycott mentions for brand |
| `is_first_event` | bool | True if first day of boycott event cluster |

---

## Boycott Event Definition

**Threshold:** Top 10% (p90) of boycott mentions per brand

**Per-Brand Thresholds:**
| Brand | Threshold | Events |
|-------|-----------|--------|
| starbucks | 7 mentions | 52 |
| chipotle | 2 mentions | 12 |
| wendy | 3 mentions | 53 |
| krispy kreme | 1 mention | 1 |

**Clustering:** Consecutive days above threshold are grouped; only the first day of each cluster is used for CAR calculation (61 first-in-cluster events).

---

## Files

| File | Description |
|------|-------------|
| `layer2_brand_day_panel.parquet` | Updated with abnormal returns and event flags |
| `sp500_daily_returns.csv` | S&P 500 daily data |
| `event_study_cars.csv` | CAR results for all events and windows |
| `event_study_cars.parquet` | Same, parquet format |

---

## Validation

### Sample Abnormal Returns
```
chipotle     2019-12-31: stock=+0.12%, market=+0.29%, AR=-0.17%
chipotle     2020-01-02: stock=+2.49%, market=+0.84%, AR=+1.65%
chipotle     2020-01-03: stock=+0.81%, market=-0.71%, AR=+1.51%
```

### Distribution Check
- Mean AR: ~0% (expected for market-adjusted returns)
- Std AR: ~2% (reasonable for daily stock returns)
- No systematic bias detected

---

## Usage

```python
import pandas as pd

# Load panel with abnormal returns
panel = pd.read_parquet('data/processed/layer2_brand_day_panel.parquet')

# Filter to boycott events
events = panel[panel['is_first_event']]

# Get abnormal returns for analysis
print(events[['brand', 'date_only', 'boycott_mentions', 'abnormal_return']])
```

---

## Notes

1. **Missing Returns:** ~50% of brand-days lack stock returns (non-trading days, weekends, holidays). Event windows handle gaps gracefully.

2. **Deliveroo Excluded:** UK-listed (ROO.L), requires FTSE for market adjustment. Analysis is US-only (4 brands).

3. **Krispy Kreme:** Only 1 event above threshold. Limited statistical power for this brand.

4. **Market Model:** Using simple market-adjusted returns, not CAPM. For short event windows, this is standard practice.
