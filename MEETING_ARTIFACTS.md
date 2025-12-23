# Meeting Artifacts for Jan

## Generated Files

All outputs are in `data/processed/`:

### 1. Brand-Level Summary
**File:** `boycott_summary.csv`

One row per brand with:
- Total mentions
- Total boycott mentions
- Boycott percentage
- Date coverage (first_ts, last_ts)

**Key findings:**
- **Starbucks**: 4.22% boycott rate (21,555 boycott mentions out of 511K total)
- **Wendy's**: 3.75% boycott rate (6,465 out of 172K)
- **Krispy Kreme**: 4.76% boycott rate (32 out of 672 - small sample)
- **Deliveroo**: 1.91% boycott rate (488 out of 25K)
- **Chipotle**: 0.43% boycott rate (389 out of 90K)

### 2. Top Boycott Weeks
**File:** `boycott_top_weeks.csv`

Top 10 weeks per brand ranked by boycott_mentions, including:
- Week start date
- Total mentions that week
- Boycott mentions
- Boycott share percentage

**Notable spikes:**
- **Deliveroo**: Week of 2021-09-13 had 177 boycott mentions (88% of all mentions that week)
- **Chipotle**: Week of 2021-05-10 had 49 boycott mentions
- **Starbucks**: Multiple high-intensity weeks (not shown in top 10, but visible in timeseries)

### 3. Sample Boycott Posts
**File:** `boycott_sample_chipotle.csv`

50 recent Chipotle posts flagged as `is_boycott = true`, including:
- Timestamp
- Sentiment
- Platform (page_type)
- Language, country
- URL (for reference)

Use this to validate the boycott detection heuristic quality.

### 4. Timeseries Plots
**Directory:** `data/processed/figures/`

PNG files for each brand showing:
- Weekly boycott mentions (red line)
- Weekly negative sentiment share (orange dashed line)

Files:
- `chipotle_boycott_timeseries.png`
- `deliveroo_boycott_timeseries.png`
- `krispy kreme_boycott_timeseries.png`
- `starbucks_boycott_timeseries.png`
- `wendy_boycott_timeseries.png`

## How to Regenerate

From the repo root:

```bash
source .venv/bin/activate
python scripts/run_boycott_eda.py      # Generates CSVs
python scripts/plot_boycott_timeseries.py  # Generates PNGs
```

## Next Steps for Paper

1. **Validate boycott detection**: Review sample posts to confirm heuristic quality
2. **Align with known events**: Cross-reference top weeks with documented boycott campaigns
3. **Link to RavenPack**: Add news-backed boycott events (novelty ≥ 80, relevance ≥ 80)
4. **Link to Refinitiv**: Pull price/volatility data for event study windows
5. **Define event criteria**: 
   - Top N boycott weeks per brand
   - Minimum threshold (e.g., ≥ 10 boycott mentions, ≥ 5% share)
   - News-backed vs. social-only events

## Questions for Jan

1. Do the top boycott weeks align with known campaigns?
2. Does the sample text look like genuine boycott chatter?
3. Are there other brands/queries we should add?
4. Should we refine the `is_boycott` heuristic based on sample review?

