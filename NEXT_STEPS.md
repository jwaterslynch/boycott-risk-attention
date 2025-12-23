# Next Steps for Boycott-Risk-Attention Project

## ✅ Completed

1. **Brandwatch Integration**
   - ✅ Weekly panel loaded
   - ✅ Boycott events defined (107 events)
   - ✅ Brand-specific patterns analyzed

2. **RavenPack Integration**
   - ✅ Events loaded (16,456 events)
   - ✅ Weekly RP panel built (728 brand-weeks)
   - ✅ Combined panel created (707 brand-weeks)
   - ✅ 62 news-backed events (58%), 45 social-only (42%)

3. **Analysis Scripts**
   - ✅ `analyze_combined_panel.py` - Descriptive statistics
   - ✅ Combined panel analysis document

## 🚧 Next: Refinitiv Integration

### Step 1: Fetch Prices

```bash
cd /Volumes/Jules\ Hardrive/active_projects/boycott-risk-attention
source .venv/bin/activate
python scripts/fetch_refinitiv_prices.py
```

**Prerequisites:**
- Refinitiv Workspace desktop app must be open and authenticated
- `eikon` package installed: `pip install eikon`
- API key in `.env`: `REFINITIV_APP_KEY=...`

**Expected output:**
- `data/processed/returns_brand_day.parquet` - Daily returns for 5 brands

### Step 2: Build Event Study Data

```bash
python scripts/build_event_study_data.py
```

**Expected output:**
- `data/processed/event_list.parquet` - 107 events with dates
- `data/processed/event_windows.parquet` - Returns in [-5,+5] windows
- `data/processed/car.parquet` - Cumulative Abnormal Returns

### Step 3: Analyze CAR Patterns

Create `scripts/analyze_car.py` to:
- Compare news-backed vs social-only CAR
- Brand-specific patterns
- Time-series trends
- Statistical tests

## 📊 Analysis Ideas

### 1. Descriptive CAR Analysis

```python
# Load CAR
car = pd.read_parquet("data/processed/car.parquet")

# News-backed vs social-only
print(car.groupby("news_backed")["car"].describe())

# By brand
print(car.groupby(["brand", "news_backed"])["car"].mean())

# Largest events
print(car.nlargest(10, "boycott_mentions")[["brand", "event_date", "car", "news_backed"]])
```

### 2. Regression Analysis

**Model 1: CAR on Boycott Intensity**
```
CAR_i = α + β₁ boycott_mentions_i + β₂ boycott_share_i + ε_i
```

**Model 2: CAR on News-Backed**
```
CAR_i = α + β₁ news_backed_i + β₂ boycott_mentions_i + ε_i
```

**Model 3: Interaction**
```
CAR_i = α + β₁ news_backed_i + β₂ boycott_mentions_i + 
        β₃ (news_backed × boycott_mentions) + ε_i
```

**Model 4: With Controls**
```
CAR_i = α + β₁ news_backed_i + β₂ boycott_mentions_i + 
        γ brand_i + δ year_i + ε_i
```

### 3. Volatility Analysis

- Compute realized volatility in pre-event window ([-5, -1])
- Compute realized volatility in post-event window ([+1, +5])
- Compare: Δvol = vol_post - vol_pre
- Test if news-backed events have larger volatility changes

### 4. Event Timing

- Compare CAR for events that occur on different days of the week
- Check if Monday events (week_start) have different effects than mid-week events
- Consider using actual RP event date for news-backed events

## 📝 Meeting Preparation

### For Jan (Brandwatch)

**Show:**
1. Combined panel analysis summary
2. Top boycott events by brand
3. News-backed vs social-only breakdown

**Ask:**
1. Does the 58% news-backed ratio match your intuition?
2. Are there specific boycott episodes you're aware of that we can cross-check?
3. Should we add more brands/queries?
4. Any concerns about the boycott detection logic (90th percentile)?

### For Paper

**Key Results to Highlight:**
1. **Starbucks Gaza boycott (Oct 2023):** 5,787 mentions, 83% share, news-backed
2. **Wendy's pattern:** Mostly social-only (58%), suggesting meme-driven campaigns
3. **Chipotle:** Many small events, but 84% news-backed
4. **Overall:** 58% of boycott events are news-backed

**Research Questions:**
1. Do news-backed boycotts have larger price impacts than social-only?
2. Does boycott intensity (mentions, share) predict CAR?
3. Are there brand-specific patterns?
4. How does volatility change around boycott events?

## 🔧 Technical Notes

### Event Date Selection

Currently using `method="first_day"` which picks the first trading day of the event week. Alternative approaches:
- Use actual RP event date for news-backed events
- Use day with highest boycott_mentions in the week
- Use Monday of the week (simpler, but may miss timing)

### Returns Calculation

- **Log returns:** `ret = log(1 + pct_change)` - additive over time
- **Simple returns:** `ret_simple = pct_change` - multiplicative over time
- **CAR:** Sum of returns in event window

### Missing Data

- Some brands may have missing trading days (holidays, delistings)
- Event windows may be shorter if event date is near start/end of sample
- Consider excluding events with incomplete windows

## 📚 References

- Event study methodology: MacKinlay (1997)
- Social media and stock prices: Bollen et al. (2011)
- Boycott literature: Koku et al. (1997), Friedman (1999)
