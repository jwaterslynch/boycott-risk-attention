# Boycott Classifier Audit Guide

## Overview

This guide explains how to audit the `is_boycott` classifier to identify false positives and false negatives.

## Understanding the Classifier

### How It Works

The `is_boycott` flag is created using simple keyword matching:

1. **Text Sources:** Combines `Full Text` + `Title` + `Snippet` from Brandwatch CSV files
2. **Lowercase:** Converts to lowercase
3. **Pattern Matching:** Flags as `TRUE` if text contains:
   - `'%boycott%'` - word "boycott"
   - `'%#boycott%'` - hashtag "#boycott"
   - `'%don''t buy%'` - "don't buy"
   - `'%do not buy%'` - "do not buy"
   - `'% ban %'` - " ban " (with spaces)

**Note:** The exact patterns may vary. See `BOYCOTT_CLASSIFIER_DOCS.md` for details.

## Running the Audit

### Option 1: Quick Audit (Metadata Only)

```bash
python scripts/audit_boycott_classifier.py
```

**Output:**
- `classifier_audit_boycott_samples.csv` - 50 random boycott examples
- `classifier_audit_non_boycott_samples.csv` - 50 random non-boycott examples

**Limitation:** Does not include full text (only URLs). Use URLs to look up text if needed.

### Option 2: Full Audit (With Text)

```bash
python scripts/audit_boycott_classifier_with_text.py
```

**Output:**
- `classifier_audit_boycott_samples_with_text.csv` - 50 random boycott examples with text
- `classifier_audit_non_boycott_samples_with_text.csv` - 50 random non-boycott examples with text

**Advantage:** Includes `title`, `snippet`, and `full_text` columns for easier review.

**Note:** This is slower (joins to CSV files) but more useful for manual review.

## Manual Review Process

### Step 1: Review Boycott Samples

Open `classifier_audit_boycott_samples_with_text.csv` and:

1. **Read each row:**
   - Look at `title`, `snippet`, `full_text`
   - Does it clearly mention a boycott or "don't buy" language?

2. **Mark false positives:**
   - Add a column `is_false_positive` (TRUE/FALSE)
   - Mark TRUE if:
     - Joke/meme use ("boycotting homework")
     - Historical reference ("Montgomery bus boycott")
     - Unrelated context (boycott mentioned but not about the brand)

3. **Note patterns:**
   - What types of false positives are common?
   - Are there specific phrases causing issues?

### Step 2: Review Non-Boycott Samples

Open `classifier_audit_non_boycott_samples_with_text.csv` and:

1. **Read each row:**
   - Look at `title`, `snippet`, `full_text`
   - Does it mention boycotting or "don't buy" language?

2. **Mark false negatives:**
   - Add a column `is_false_negative` (TRUE/FALSE)
   - Mark TRUE if:
     - "Stop supporting [brand]"
     - "Refuse to shop at [brand]"
     - "Don't support [brand]"
     - "Avoid [brand]"
     - Other boycott language not caught by current patterns

3. **Note patterns:**
   - What phrases are missing?
   - Are there brand-specific hashtags not caught?

### Step 3: Document Findings

Create a summary document with:

1. **False Positive Examples:**
   - List 5-10 examples
   - Note common patterns

2. **False Negative Examples:**
   - List 5-10 examples
   - Note missing patterns

3. **Recommendations:**
   - Patterns to add
   - Patterns to exclude
   - Other improvements

## Example: What to Look For

### ✅ Good Boycott Examples (True Positives)

- "Boycott Starbucks for supporting Israel"
- "Don't buy from Target - they support Pride"
- "#boycott #starbucks"
- "We must ban McDonald's"

### ❌ False Positives (Should be FALSE)

- "I'm boycotting homework this week" (joke)
- "The Montgomery bus boycott was historic" (historical)
- "Boycott" mentioned in unrelated article

### ❌ False Negatives (Should be TRUE)

- "Stop supporting Starbucks"
- "We must refuse to shop at Target"
- "Avoid McDonald's"
- "Don't give money to [brand]"

## Improving the Classifier

### Potential Additions

Based on common boycott language:

1. **Stop/Refuse Patterns:**
   ```
   '%stop supporting%'
   '%refuse to%'
   '%don''t support%'
   '%do not support%'
   ```

2. **Avoid Patterns:**
   ```
   '%avoid [brand]%'
   '%stay away from%'
   ```

3. **Brand-Specific Hashtags:**
   ```
   '%#boycottstarbucks%'
   '%#boycottmcdonalds%'
   ```

4. **Multi-Language:**
   - Arabic: `'%مقاطعة%'`
   - Spanish: `'%boicot%'`

### Exclusion Patterns

To reduce false positives:

1. **Historical References:**
   - Exclude if contains "montgomery" + "boycott"
   - Exclude if contains "historical" + "boycott"

2. **Joke Patterns:**
   - Exclude if contains "boycott" + "homework"
   - Exclude if contains "boycott" + "alarm"

## Next Steps

After completing the audit:

1. **Document findings** in a summary
2. **Propose improvements** to classifier patterns
3. **Update ETL script** (if accessible) or create post-processing step
4. **Re-run analyses** with improved classifier

## Files Created

- `classifier_audit_boycott_samples.csv` - Boycott examples (metadata)
- `classifier_audit_non_boycott_samples.csv` - Non-boycott examples (metadata)
- `classifier_audit_boycott_samples_with_text.csv` - Boycott examples (with text)
- `classifier_audit_non_boycott_samples_with_text.csv` - Non-boycott examples (with text)

## Direct DuckDB Queries

You can also query directly:

```bash
cd /Volumes/Jules\ Hardrive/data/brandwatch

# 50 random boycott examples
duckdb brandwatch.duckdb -c "
SELECT
  brand, ts, page_type, sentiment, language, country_code,
  url, domain
FROM silver.brandwatch_mentions
WHERE is_boycott = TRUE
ORDER BY random()
LIMIT 50;
"

# 50 random non-boycott examples
duckdb brandwatch.duckdb -c "
SELECT
  brand, ts, page_type, sentiment, language, country_code,
  url, domain
FROM silver.brandwatch_mentions
WHERE is_boycott = FALSE
ORDER BY random()
LIMIT 50;
"
```

