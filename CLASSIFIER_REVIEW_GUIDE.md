# Classifier Review Guide

## Quick Start

### 1. Open the CSV File

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
open data/processed/boycott_classifier_samples.csv
```

Or if the file doesn't exist, regenerate it:
```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python scripts/sample_boycott_classifier_examples.py
open data/processed/boycott_classifier_samples.csv
```

### 2. What's in the File

**100 rows total:**
- 50 rows with `classifier_label = "boycott"` (flagged by current classifier)
- 50 rows with `classifier_label = "non_boycott"` (not flagged)

**Columns:**
- `brand` - Brand name
- `ts` - Timestamp
- `page_type` - Platform (twitter, reddit, tumblr, etc.)
- `sentiment` - Brandwatch sentiment
- `language` - Language code
- `country_code` - Country code
- `domain` - Domain name
- `url` - Original URL
- `classifier_label` - Current classifier label ("boycott" or "non_boycott")

## How the Current Classifier Works

A mention is flagged as `is_boycott = TRUE` if the text contains:
- `boycott`
- `#boycott`
- `don't buy`
- `do not buy`
- `ban`

Otherwise → `FALSE`

## Review Process

### Step 1: Add Human Label Column

In Excel/Numbers:
1. Add a new column: `human_label`
2. Values: `boycott`, `non_boycott`, `unclear`

### Step 2: Review Boycott Samples (50 rows)

For rows where `classifier_label = "boycott"`:

- **If it really looks like boycott talk:**
  - `human_label = "boycott"` ✅ (true positive)

- **If it clearly isn't a boycott:**
  - `human_label = "non_boycott"` ❌ (false positive)
  - Examples: jokes ("boycotting homework"), historical references

- **If you genuinely can't tell:**
  - `human_label = "unclear"`

### Step 3: Review Non-Boycott Samples (50 rows)

For rows where `classifier_label = "non_boycott"`:

- **If it is clearly calling for boycott / stop buying:**
  - `human_label = "boycott"` ❌ (false negative)
  - Examples: "stop supporting", "refuse to shop", "avoid [brand]"

- **If it's not a boycott:**
  - `human_label = "non_boycott"` ✅ (true negative)

### Step 4: Save Your Labels

Save the CSV with your `human_label` column filled in.

**Tip:** You don't need to label all 100 rows - even 40-60 labels will give us good signal.

## What to Look For

### False Positives (Classifier says boycott, but it's not)

Common patterns:
- Jokes: "I'm boycotting homework"
- Historical: "The Montgomery bus boycott"
- Unrelated mentions of "boycott" word

### False Negatives (Classifier misses obvious boycotts)

Common patterns:
- "Stop supporting [brand]"
- "Refuse to shop at [brand]"
- "Don't support [brand]"
- "Avoid [brand]"
- "Don't give money to [brand]"
- Brand-specific hashtags: `#BoycottStarbucks`

## After Review

Once you've labeled a decent chunk (40-100 rows), we can:

1. **Compute precision/recall:**
   - Run analysis script to see how accurate the classifier is
   - Identify common error patterns

2. **Update classifier:**
   - Add missing patterns (e.g., "stop supporting")
   - Add exclusion patterns (e.g., jokes, historical)

3. **Re-run analysis:**
   - Recompute `is_boycott` with improved patterns
   - Rebuild event panels

## Notes

- **Text not in CSV:** The CSV doesn't include full text (title/snippet) because those aren't in the DuckDB table. Use the `url` to look up original text if needed, or use `scripts/audit_boycott_classifier_with_text.py` for a version with text.

- **Focus on patterns:** Don't worry about perfect accuracy - focus on identifying systematic patterns in errors.

- **Save frequently:** Save your progress as you label rows.

