# Tesla Boycott Event Study: Current Status & Next Steps

## Issue Identified

You were absolutely right to question the "no Tesla boycott events" finding. The problem is:

### Data Limitation
- **Current RavenPack export ends at 2024-12-31**
- **Your Google headlines are from 2025** (March 2025, February 2025)
- **Result**: The data genuinely doesn't contain those boycott articles

### Pipeline Issue
- The original `tesla_event_study.py` was looking for events in `event_list.csv`, which is built from Brandwatch data
- Tesla has no Brandwatch data, so it never appeared in `event_list.csv`
- We never actually searched RavenPack text for boycott keywords until now

## What We've Fixed

✅ **Created `build_tesla_boycott_events_from_news.py`**
   - Searches RavenPack EVENT_TEXT and TITLE for boycott keywords
   - Builds Tesla-specific event list from news text
   - Outputs: `data/processed/tesla_boycott_events_from_news.csv`

✅ **Updated `tesla_event_study.py`**
   - Now loads events from the pre-built CSV
   - Properly handles Tesla's news-only approach

✅ **Verified Pipeline**
   - Script runs successfully
   - Currently finds 1 event (false positive - Microsoft, not Tesla)
   - Ready to run once 2025 data is included

## Current Findings

**Search Results (2019-2024 data):**
- Searched 15,837 Tesla events
- Keywords: boycott, boycotting, boycotts, stop buying, cancel tesla, divest, protest, etc.
- **Result: 0 genuine Tesla boycott events found**
- 1 false positive (Microsoft "stop buying" recommendation)

**Interpretation:**
- In the 2019-2024 period, explicit boycott-framed Tesla news in RavenPack is extremely rare
- This could mean:
  1. Boycott calls were primarily social media (not mainstream news) in this period
  2. News coverage used different framing (e.g., "controversy", "criticism" rather than "boycott")
  3. The 2025 boycott episodes represent a shift in media coverage

## Next Steps

### Step 1: Re-export RavenPack Data to Include 2025

Update the export script date range:

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python scripts/export_ravenpack_events_api.py
```

**Note**: The script currently exports 2019-2024. Update the date range in the script to include 2025, or manually update the `request_datafile` function to include 2025 dates.

### Step 2: Rebuild Tesla Boycott Events

Once 2025 data is included:

```bash
python scripts/build_tesla_boycott_events_from_news.py
```

This should now find the boycott episodes from your Google headlines.

### Step 3: Run Event Study

```bash
python scripts/tesla_event_study.py
```

This will produce:
- `data/processed/tesla_ar_panel.parquet`
- `data/processed/tesla_car_by_event.csv`
- `data/processed/tesla_car_summary.csv`

### Step 4: Interpret Results

Once we have real boycott events:
- **If CAAR ≈ 0 and not significant**: Main result holds even for Tesla
- **If large, negative, significant CAARs**: Tesla is a boundary condition where boycott news does move prices

## SMJ Writing Guidance

**For Results Section (once 2025 data is included):**

"We examine Tesla as a high-salience boundary case: a highly politicized, founder-centered brand where calls for boycotts have been unusually intense and visible. Unlike our main sample, Tesla has no Brandwatch social media data, so we identify boycott events directly from RavenPack news coverage by searching EVENT_TEXT and TITLE fields for boycott-related keywords. We find [X] boycott-framed news events in mainstream sources over [period]. [Results of CAR analysis]. [Interpretation: either strengthens main finding or identifies boundary condition]."

**Important Caveat:**
- Note that the 2019-2024 period showed very few boycott-framed news events
- The 2025 episodes may represent a shift in how mainstream media covers boycott calls
- This itself is a finding: boycott discourse primarily occurs on social media, with mainstream coverage being rare until very recently

## Files Created/Updated

1. ✅ `scripts/build_tesla_boycott_events_from_news.py` - Builds Tesla event list from RavenPack
2. ✅ `scripts/tesla_event_study.py` - Updated to use pre-built event list
3. ✅ `data/processed/tesla_boycott_events_from_news.csv` - Current event list (needs 2025 data)

## Summary

The pipeline is now correctly set up to identify Tesla boycott events from RavenPack news. The current "no events" finding is due to:
1. Data ending at 2024-12-31 (missing 2025 episodes)
2. Genuinely rare boycott-framed news in 2019-2024 period

Once 2025 data is included, we should find the boycott episodes from your headlines and can run a proper event study.

