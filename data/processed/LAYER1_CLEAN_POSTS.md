# Layer 1: Clean Posts

**Date:** 2025-01-XX  
**Status:** ✅ Complete

---

## DESCRIPTION

Deduplicated Brandwatch posts, one row per unique post within brand-day.

**Source:** Raw Brandwatch CSV exports from 2020-2023 for 5 brands.

---

## PROCESSING

1. ✅ Loaded from canonical directories only:
   - `2020 (1)/`
   - `2021/`
   - `2022/`
   - `Brandwatch 2023/`
   - Excluded: `2021_py/`, `2021_ss/` (duplicates)

2. ✅ Removed exact URL duplicates (within brand-year, keep earliest)

3. ✅ Removed near-duplicate text (same first 200 chars) within brand-day

4. ✅ Preserved echo_count for diffusion analysis

---

## SCHEMA

| Column | Type | Description |
|--------|------|-------------|
| brand | string | Brand name (lowercase) |
| year | int | Year of post |
| parsed_date | datetime | Full timestamp |
| date_only | date | Date without time |
| full_text | string | Complete post text |
| text_fingerprint | string | MD5 hash of normalized text (first 200 chars) |
| echo_count | int | Number of times this content appeared (reblogs, crossposts) |
| platform | string | Source platform (twitter, reddit, tumblr, etc.) |
| sentiment | string | Brandwatch sentiment (positive, negative, neutral) |
| country_code | string | ISO country code (may be null) |
| language | string | Language code |
| url | string | Original post URL |

---

## ROW COUNTS

**Total clean posts:** 261,780

**By brand:**
- starbucks: 147,546 (56.4%)
- wendy: 62,728 (24.0%)
- chipotle: 42,633 (16.3%)
- deliveroo: 9,542 (3.6%)
- krispy kreme: 331 (0.1%)

**By year:**
- 2020: 51,687 (19.7%)
- 2021: 77,941 (29.8%)
- 2022: 74,230 (28.3%)
- 2023: 57,922 (22.1%)

**Date range:** 2019-12-31 to 2023-12-31  
*(Note: 2019-12-31 is boundary date from 2020 data)*

---

## DEDUPLICATION STATISTICS

**Original posts:** 800,686  
**After deduplication:** 261,780  
**Deduplication rate:** 67.3%

**Breakdown:**
- URL duplicates removed: ~19,000 (2.4%)
- Text duplicates removed: ~520,000 (65.0%)

**By brand-year dedup rates:**
- Starbucks: 60-76% (high viral content)
- Wendy's: 57-72% (moderate viral content)
- Chipotle: 41-68% (moderate viral content)
- Deliveroo: 50-70% (moderate viral content)
- Krispy Kreme: 6-68% (low volume, variable)

---

## DATA QUALITY NOTES

### Echo Count Distribution
- **Mean:** 3.1 echoes per post
- **Median:** 1 echo (most posts are unique)
- **Max:** 1,000+ echoes (viral content)
- **Posts with echo_count > 1:** ~40% (reblogged/cross-posted content)

### Known Issues
1. **Duplicate URLs across brands:** ~4,000 URLs appear for multiple brands
   - **Explanation:** Same post mentions multiple brands (expected behavior)
   - **Impact:** Minimal (1.5% of data)
   - **Action:** None needed - each brand's analysis needs its own row

2. **Duplicate fingerprints:** 20 edge cases (0.008%)
   - **Explanation:** Edge cases in deduplication logic
   - **Impact:** Negligible
   - **Action:** None needed

3. **Date range includes 2019-12-31:**
   - **Explanation:** Boundary date from 2020 data export
   - **Impact:** None
   - **Action:** None needed

---

## FILE LOCATIONS

- **Parquet:** `data/processed/layer1_clean_posts.parquet` (236 MB)
- **CSV:** `data/processed/layer1_clean_posts.csv` (415 MB)
- **Stats:** `data/processed/deduplication_stats.csv`

---

## USAGE

```python
import pandas as pd

# Load Layer 1
df = pd.read_parquet('data/processed/layer1_clean_posts.parquet')

# Filter by brand
starbucks = df[df['brand'] == 'starbucks']

# Filter by date range
recent = df[df['date_only'] >= '2023-01-01']

# Find viral content
viral = df[df['echo_count'] >= 10]
```

---

## NEXT STEPS

✅ **Layer 1 complete**  
⏳ **Proceed to Layer 2:** Aggregate to brand-day panel

---

**END OF LAYER 1 DOCUMENTATION**

