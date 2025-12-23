# Text Sampling for Boycott Events

## Overview

The text sampling module extracts original Brandwatch mention text for each boycott event, enabling qualitative analysis and coding of what these boycotts are actually about.

## What It Does

For each of the 107 boycott events identified in `boycott_events_all_brands.parquet`, the sampler:
1. Finds all boycott-flagged mentions in that event week
2. Joins to the original Brandwatch CSV files to get full text
3. Samples up to 50 mentions per event (ordered by timestamp)
4. Extracts key fields: brand, week_start, timestamp, language, country_code, page_type, sentiment, url, full_text, title, snippet

## Usage

```bash
cd /Volumes/Jules\ Hardrive/active_projects/boycott-risk-attention
source .venv/bin/activate
python scripts/sample_boycott_text.py
```

**Output:** `data/processed/boycott_text_samples.csv`

## Current Status

**Last run results:**
- **2,934 text samples** extracted
- **80 events** covered (out of 107 total)
- **4 brands:** Chipotle, Deliveroo, Starbucks, Wendy's
- **Krispy Kreme:** No samples (events may be in years without CSV files)

## Output Columns

- `brand` - Brand name
- `week_start` - Week of the boycott event
- `ts` - Timestamp of the mention
- `language` - Language code
- `country_code` - Country code
- `page_type` - Platform (Twitter/X, Reddit, Tumblr, News, etc.)
- `sentiment` - Brandwatch sentiment label
- `url` - Original URL
- `full_text` - Full text of the mention
- `title` - Title (if available)
- `snippet` - Snippet (if available)

## CSV File Mapping

The sampler automatically maps brands and years to CSV files:

**Brands:**
- `starbucks` → `Starbucks.csv`
- `chipotle` → `Chipotle.csv`
- `wendy` → `Wendy.csv`
- `krispy kreme` → `Krispy Kreme.csv`
- `deliveroo` → `Deliveroo.csv`

**Years:**
- 2020 → `csv_out/2020 (1)/`
- 2021 → `csv_out/2021/`
- 2022 → `csv_out/2022/`
- 2023 → `csv_out/Brandwatch 2023/`

## Use Cases

1. **Qualitative coding:** Read through samples to understand what each boycott is about (Gaza, unionization, labor issues, etc.)

2. **Quality check:** Verify that the `is_boycott` flag is working correctly

3. **Content analysis:** Identify common themes, hashtags, or language patterns

4. **Event validation:** Cross-check with known boycott campaigns

## Next Steps

1. **Manual review:** Open `boycott_text_samples.csv` and review samples
2. **Coding:** Create a coding scheme (e.g., "Gaza/Palestine", "Unionization", "Labor", "Political", etc.)
3. **Extend mapping:** Add more brands/years as needed
4. **Analysis:** Use coded samples to understand what drives different CAR patterns

## Notes

- The sampler uses a LEFT JOIN to the CSV files, so some mentions may not have full text if the URL doesn't match
- Sampling is limited to 50 mentions per event to keep the output manageable
- Events are sampled chronologically (first 50 by timestamp)
- Some events may have fewer than 50 mentions if that's all that exists

