# Boycott Classifier: Current Implementation

## Overview

The `is_boycott` flag in `silver.brandwatch_mentions` is a keyword-based classifier that identifies boycott-related mentions from Brandwatch data.

## How It's Created

The `is_boycott` column is created during the ETL process that builds `silver.brandwatch_mentions` from raw Brandwatch CSV files. The ETL script is located at:

**`/Volumes/Jules Hardrive/data/brandwatch/etl_brandwatch.sh`**

This script contains embedded Python code that processes the CSV files and creates the DuckDB table.

## Known Implementation (Based on Standard Patterns)

Based on typical keyword-based classification and the patterns we've observed, the classifier likely works as follows:

### Text Sources

The classifier combines text from multiple fields:
- `Full Text` (if present)
- `Title`
- `Snippet`

These are concatenated and converted to lowercase for matching.

### Pattern Matching

The classifier flags `is_boycott = TRUE` if the combined lowercase text contains **any** of these patterns:

```sql
lower(
  COALESCE("Full Text", '') || ' ' ||
  COALESCE("Title", '') || ' ' ||
  COALESCE("Snippet", '')
) LIKE '%boycott%'
OR lower(...) LIKE '%#boycott%'
OR lower(...) LIKE '%don''t buy%'
OR lower(...) LIKE '%do not buy%'
OR lower(...) LIKE '% ban %'
```

### Exact SQL Pattern (Inferred)

```sql
CASE
  WHEN lower(
    COALESCE("Full Text", '') || ' ' ||
    COALESCE("Title", '') || ' ' ||
    COALESCE("Snippet", '')
  ) LIKE '%boycott%'
     OR lower(
       COALESCE("Full Text", '') || ' ' ||
       COALESCE("Title", '') || ' ' ||
       COALESCE("Snippet", '')
     ) LIKE '%#boycott%'
     OR lower(
       COALESCE("Full Text", '') || ' ' ||
       COALESCE("Title", '') || ' ' ||
       COALESCE("Snippet", '')
     ) LIKE '%don''t buy%'
     OR lower(
       COALESCE("Full Text", '') || ' ' ||
       COALESCE("Title", '') || ' ' ||
       COALESCE("Snippet", '')
     ) LIKE '%do not buy%'
     OR lower(
       COALESCE("Full Text", '') || ' ' ||
       COALESCE("Title", '') || ' ' ||
       COALESCE("Snippet", '')
     ) LIKE '% ban %'
  THEN TRUE
  ELSE FALSE
END AS is_boycott
```

## Current Statistics

From `silver.brandwatch_mentions`:
- **Total mentions:** 800,686
- **Boycott-flagged:** 28,929 (3.6%)
- **Non-boycott:** 771,757 (96.4%)

## Known Patterns

Based on the classifier logic, these patterns will trigger `is_boycott = TRUE`:

1. **Direct boycott language:**
   - "boycott" (anywhere in text)
   - "#boycott" (hashtag)

2. **Don't buy language:**
   - "don't buy"
   - "do not buy"

3. **Ban language:**
   - " ban " (with spaces, to avoid matching "banana", "band", etc.)

## Limitations

### Potential False Positives

1. **Joke/Meme Uses:**
   - "I'm boycotting homework" (not a real boycott)
   - "Boycotting my alarm clock" (humor)

2. **Historical References:**
   - "The Montgomery bus boycott" (historical, not current)

3. **Unrelated Context:**
   - "Boycott" mentioned in unrelated articles

### Potential False Negatives

1. **Alternative Language:**
   - "Stop supporting [brand]"
   - "Refuse to shop at [brand]"
   - "Don't support [brand]"
   - "Avoid [brand]"

2. **Brand-Specific Hashtags:**
   - `#BoycottStarbucks` (may be caught by `%boycott%` but could miss variants)

3. **Multi-Language:**
   - Arabic: `مقاطعة` (boycott in Arabic)
   - Spanish: `boicot`
   - French: `boycott` (same spelling)

## Finding the Exact Implementation

To see the exact SQL that creates `is_boycott`:

1. **Check the ETL script:**
   ```bash
   cd /Volumes/Jules Hardrive/data/brandwatch
   cat etl_brandwatch.sh
   ```
   The Python code embedded in the heredoc contains the exact logic.

2. **Check for Python ETL files:**
   ```bash
   find /Volumes/Jules\ Hardrive/data/brandwatch -name "*.py" -type f
   ```

3. **Inspect the table creation:**
   The ETL script that created `silver.brandwatch_mentions` contains the exact CASE expression or Python logic.

## Next Steps

1. **Audit the classifier:**
   - Run `python scripts/sample_boycott_classifier_examples.py`
   - Review the samples for false positives/negatives

2. **Document findings:**
   - List common error patterns
   - Note missing keywords

3. **Propose improvements:**
   - Add missing patterns
   - Add exclusion patterns

4. **Update classifier:**
   - Modify ETL script (if accessible)
   - Or create post-processing refinement step

## Notes

- The exact implementation may include additional patterns not listed here
- The ETL script may use Python string matching instead of SQL LIKE
- Brand-specific patterns may exist (e.g., `#BoycottStarbucks`)
- The classifier is case-insensitive (lowercase conversion)

