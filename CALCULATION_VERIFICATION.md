# Calculation Verification: CAR Formula Documentation + Unit Test Results

**Date:** 2025-01-XX  
**Purpose:** Document CAR calculation methodology and verify correctness

---

## CURRENT CAR CALCULATION (FLAWED)

### Code Location

`src/boycott_risk/models/event_study.py::compute_car()`

### Current Implementation

```python
def compute_car(
    event_windows: pd.DataFrame,
    window_start: int = -5,
    window_end: int = 5,
) -> pd.DataFrame:
    """
    Compute Cumulative Abnormal Returns (CAR) for each event.

    Args:
        event_windows: Event windows (from build_event_windows)
        window_start: Start of CAR window (default: -5)
        window_end: End of CAR window (default: +5)

    Returns:
        DataFrame with one row per event:
        - brand, event_date, and event metadata
        - car: cumulative abnormal return (sum of returns in window)
        - car_simple: CAR using simple returns
    """
    # Filter to window
    window = event_windows[
        (event_windows["days_from_event"] >= window_start)
        & (event_windows["days_from_event"] <= window_end)
    ].copy()

    # Group by event and sum returns
    car = (
        window.groupby(
            [
                "brand",
                "event_date",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
            ]
        )
        .agg(
            {
                "ret": "sum",  # CAR (log returns sum)
                "ret_simple": "sum",  # CAR (simple returns sum)
            }
        )
        .reset_index()
    )

    car = car.rename(columns={"ret": "car", "ret_simple": "car_simple"})

    return car
```

### ⚠️ CRITICAL ISSUE

**The current code is NOT computing abnormal returns. It's just summing raw returns.**

**What it does:**
```
CAR = sum(R_it) over window
```

**What it should do:**
```
AR_it = R_it - E[R_it]  (abnormal return)
CAR = sum(AR_it) over window
```

**Impact:** All CAR values are contaminated by market movements. Cannot interpret as boycott effects.

---

## PROPER EVENT STUDY METHODOLOGY

### Standard Approach

1. **Estimate Expected Returns:**
   - Market model: `E[R_it] = α_i + β_i * R_mt`
   - Market-adjusted: `E[R_it] = R_mt` (simpler, assumes β=1)
   - Mean-adjusted: `E[R_it] = mean(R_i)` (uses historical average)

2. **Compute Abnormal Returns:**
   ```
   AR_it = R_it - E[R_it]
   ```

3. **Compute Cumulative Abnormal Returns:**
   ```
   CAR_i = sum(AR_it) over event window
   ```

### Recommended Implementation

**Market-Adjusted Returns (Simplest):**

```python
def compute_car_market_adjusted(
    event_windows: pd.DataFrame,
    market_returns: pd.DataFrame,  # Market index returns
    window_start: int = -5,
    window_end: int = 5,
) -> pd.DataFrame:
    """
    Compute CAR using market-adjusted returns.
    
    AR_it = R_it - R_mt
    CAR_i = sum(AR_it) over window
    """
    # Merge market returns
    event_windows = event_windows.merge(
        market_returns[['date', 'market_ret']],
        on='date',
        how='left'
    )
    
    # Compute abnormal returns
    event_windows['ar'] = event_windows['ret'] - event_windows['market_ret']
    
    # Filter to window
    window = event_windows[
        (event_windows["days_from_event"] >= window_start)
        & (event_windows["days_from_event"] <= window_end)
    ].copy()
    
    # Sum abnormal returns
    car = (
        window.groupby([...])
        .agg({"ar": "sum"})
        .reset_index()
        .rename(columns={"ar": "car"})
    )
    
    return car
```

**Market Model (More Sophisticated):**

```python
def compute_car_market_model(
    event_windows: pd.DataFrame,
    market_returns: pd.DataFrame,
    estimation_window: int = 250,  # Days before event
    window_start: int = -5,
    window_end: int = 5,
) -> pd.DataFrame:
    """
    Compute CAR using market model.
    
    Estimate: R_it = α_i + β_i * R_mt + ε_it (over estimation window)
    Expected: E[R_it] = α_i + β_i * R_mt
    Abnormal: AR_it = R_it - E[R_it]
    CAR_i = sum(AR_it) over event window
    """
    # For each event, estimate market model over estimation window
    # Then compute AR and CAR
    # (Implementation details omitted)
    pass
```

---

## UNIT TEST: KNOWN VALUES

### Test Case

**Stock Prices:** [100, 102, 100, 103, 101] (days -2 to +2)  
**Market Prices:** [1000, 1010, 1005, 1015, 1010]

### Hand Calculation

**Arithmetic Returns:**
```
Day -1 to 0: (102 - 100) / 100 = 0.020000 (2.00%)
Day 0 to 1: (100 - 102) / 102 = -0.019608 (-1.96%)
Day 1 to 2: (103 - 100) / 100 = 0.030000 (3.00%)
Day 2 to 3: (101 - 103) / 103 = -0.019417 (-1.94%)

Sum (CAR arithmetic): 0.010975 (1.10%)
```

**Log Returns:**
```
Day -1 to 0: log(102 / 100) = 0.019803
Day 0 to 1: log(100 / 102) = -0.019803
Day 1 to 2: log(103 / 100) = 0.029559
Day 2 to 3: log(101 / 103) = -0.019608

Sum (CAR log): 0.009950 (1.00%)
```

**Market Returns (Log):**
```
Day -1 to 0: log(1010 / 1000) = 0.009950
Day 0 to 1: log(1005 / 1010) = -0.004963
Day 1 to 2: log(1015 / 1005) = 0.009901
Day 2 to 3: log(1010 / 1015) = -0.004938
```

**Market-Adjusted Returns:**
```
Day -1 to 0: 0.019803 - 0.009950 = 0.009853
Day 0 to 1: -0.019803 - (-0.004963) = -0.014840
Day 1 to 2: 0.029559 - 0.009901 = 0.019658
Day 2 to 3: -0.019608 - (-0.004938) = -0.014670

Sum (CAR market-adjusted): 0.000000 (0.00%)
```

### Test Results

**Current Code Output:**
- CAR (raw log returns): 0.009950 (1.00%) ❌ **WRONG**

**Expected Output (Market-Adjusted):**
- CAR (abnormal returns): 0.000000 (0.00%) ✅ **CORRECT**

**Conclusion:** Current code does NOT compute abnormal returns. It's just summing raw returns, which includes market movements.

---

## WENDY'S DEEP DIVE

### Event: Wendy's 2021-06-14

**Status:** Excluded from cleaned dataset (correctly identified as confound)

**Historical Context:**
- June 8, 2021: $24.06 (+25.85%) - Meme stock spike
- June 9, 2021: $21.01 (-12.68%) - Reversal
- June 14, 2021: $20.33 (+1.08%) - Event date

**Original CAR:** -22.3% (from flawed calculation)

**Analysis:**
- The -22.3% CAR was capturing the June 8-9 meme-stock crash
- NOT a boycott effect
- ✅ Correctly excluded in cleaned dataset

**If computed correctly (market-adjusted):**
- Would need market returns for June 8-9
- Abnormal return would be: stock return - market return
- Likely still negative (meme-stock crash), but not boycott-related

---

## FIVE RANDOM EVENT SPOT-CHECKS

**Status:** Not completed (requires external price verification)

**Recommended Approach:**
1. Select 5 random events (1 large positive, 1 large negative, 1 near-zero, 2 medium)
2. For each event:
   - Verify stock prices against Yahoo Finance / Refinitiv
   - Verify market prices (S&P 500 or relevant index)
   - Hand-calculate CAR using market-adjusted method
   - Compare to stored CAR value
   - Identify any discrepancies

---

## RECOMMENDED FIXES

### Priority 1: Implement Market-Adjusted Returns

**Steps:**
1. Obtain market index returns (S&P 500 or relevant index)
2. Merge with event windows by date
3. Compute `ar = ret - market_ret`
4. Sum `ar` over window to get CAR
5. Recalculate all CARs

**Code Changes:**
- Modify `compute_car()` to accept market returns
- Compute abnormal returns before summing
- Update all downstream analysis

### Priority 2: Consider Market Model (Optional)

**If time permits:**
- Estimate market model for each stock over estimation window
- Use estimated α and β to compute expected returns
- More sophisticated but may not change results significantly

### Priority 3: Unit Tests

**Add automated tests:**
- Test with known values (toy example)
- Test with real events (spot-checks)
- Verify against external sources

---

## VERIFICATION CHECKLIST

- [ ] Market returns data obtained
- [ ] Market-adjusted CAR calculation implemented
- [ ] Unit test passes (toy example)
- [ ] All CARs recalculated
- [ ] Five random events spot-checked
- [ ] Results verified against external sources
- [ ] Documentation updated

---

**END OF CALCULATION VERIFICATION DOCUMENT**

