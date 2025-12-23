# Boycott Classifier Documentation

## Overview

The `is_boycott` flag in `silver.brandwatch_mentions` is a keyword-based classifier that identifies boycott-related mentions from Brandwatch data.

## How It Works

### Current Implementation

The classifier is created during the ETL process that builds `silver.brandwatch_mentions` from raw Brandwatch CSV files. It uses a simple keyword-matching approach:

1. **Text Concatenation:**
   - Combines: `Full Text` + `Title` + `Snippet`
   - Converts to lowercase

2. **Keyword Matching:**
   The classifier flags a mention as `is_boycott = TRUE` if the combined text contains any of these patterns:
   
   - `'%boycott%'` - Contains the word "boycott"
   - `'%#boycott%'` - Contains the hashtag "#boycott"
   - `'%don''t buy%'` - Contains "don't buy"
   - `'%do not buy%'` - Contains "do not buy"
   - `'% ban %'` - Contains " ban " (with spaces)

   **Note:** There may be additional patterns in the actual ETL code. The exact implementation is in the ETL script that created the DuckDB table.

### SQL Pattern (Simplified)

```sql
CASE
  WHEN lower(
    COALESCE("Full Text", '') || ' ' ||
    COALESCE("Title", '') || ' ' ||
    COALESCE("Snippet", '')
  ) LIKE '%boycott%'
     OR lower(...) LIKE '%#boycott%'
     OR lower(...) LIKE '%don''t buy%'
     OR lower(...) LIKE '%do not buy%'
     OR lower(...) LIKE '% ban %'
  THEN TRUE
  ELSE FALSE
END AS is_boycott
```

## Known Limitations

### Potential False Positives

1. **Joke/Meme Uses:**
   - "Boycotting homework" (not a real boycott)
   - "I'm boycotting my alarm clock" (humor)

2. **Historical References:**
   - "The Montgomery bus boycott" (historical, not current)

3. **Unrelated Context:**
   - "Boycott" mentioned in unrelated articles

### Potential False Negatives

1. **Alternative Language:**
   - "Stop supporting [brand]"
   - "Refuse to shop at [brand]"
   - "Don't support [brand]"
   - Arabic/French equivalents of "boycott"

2. **Implied Boycotts:**
   - "We must stop buying from [brand]"
   - "Avoid [brand]"
   - "Don't give money to [brand]"

3. **Brand-Specific Hashtags:**
   - `#BoycottStarbucks`
   - `#BoycottMcDonalds`
   - (May be caught by `%boycott%` but could miss brand-specific variants)

## How to Inspect the Classifier

### 1. Sample Random Examples

Run:
```bash
python scripts/audit_boycott_classifier.py
```

This creates:
- `data/processed/classifier_audit_boycott_samples.csv` - 50 random boycott examples
- `data/processed/classifier_audit_non_boycott_samples.csv` - 50 random non-boycott examples

### 2. Manual Review

1. **Open both CSV files** in Excel/Numbers
2. **Review boycott samples:**
   - Does each one clearly look like a boycott?
   - Mark false positives (should be FALSE)
3. **Review non-boycott samples:**
   - Are there obvious boycotts that slipped through?
   - Mark false negatives (should be TRUE)
4. **Note patterns:**
   - What types of errors are common?
   - What keywords/phrases are missing?

### 3. Direct DuckDB Queries

You can also query directly:

```bash
cd /Volumes/Jules\ Hardrive/data/brandwatch

# 50 random boycott examples
duckdb brandwatch.duckdb -c "
SELECT
  brand, ts, page_type, sentiment, language, country_code,
  url, title, snippet
FROM silver.brandwatch_mentions
WHERE is_boycott = TRUE
ORDER BY random()
LIMIT 50;
"

# 50 random non-boycott examples
duckdb brandwatch.duckdb -c "
SELECT
  brand, ts, page_type, sentiment, language, country_code,
  url, title, snippet
FROM silver.brandwatch_mentions
WHERE is_boycott = FALSE
ORDER BY random()
LIMIT 50;
"
```

## Improving the Classifier

### Potential Additions

Based on common boycott language, consider adding:

1. **Stop/Refuse Patterns:**
   - `'%stop supporting%'`
   - `'%refuse to%'`
   - `'%don''t support%'`
   - `'%do not support%'`

2. **Avoid Patterns:**
   - `'%avoid [brand]%'`
   - `'%stay away from%'`

3. **Brand-Specific Hashtags:**
   - `'%#boycottstarbucks%'`
   - `'%#boycottmcdonalds%'`
   - (Could use regex for `#boycott[brand]`)

4. **Multi-Language:**
   - Arabic: `'%مقاطعة%'` (boycott in Arabic)
   - French: `'%boycott%'` (same spelling)
   - Spanish: `'%boicot%'`

### Exclusion Patterns

To reduce false positives, consider excluding:

1. **Historical References:**
   - `'%montgomery%'` + `'%boycott%'` → exclude
   - `'%historical%'` + `'%boycott%'` → exclude

2. **Joke Patterns:**
   - `'%boycott%'` + `'%homework%'` → exclude
   - `'%boycott%'` + `'%alarm%'` → exclude

## Current Status

- **Classifier Type:** Keyword-based (simple LIKE patterns)
- **Coverage:** Basic English patterns
- **Known Issues:** 
  - May miss alternative language ("stop supporting")
  - May catch jokes/historical references
- **Next Steps:** 
  - Audit with random samples
  - Identify common errors
  - Refine patterns based on findings

## Finding the Exact Implementation

To see the exact SQL that creates `is_boycott`:

1. **Check ETL scripts:**
   ```bash
   cd /Volumes/Jules\ Hardrive/active_projects/boycott-risk-attention
   grep -r "is_boycott" --include="*.py" --include="*.sql" --include="*.sh"
   ```

2. **Check DuckDB schema:**
   ```bash
   cd /Volumes/Jules\ Hardrive/data/brandwatch
   duckdb brandwatch.duckdb -c "DESCRIBE silver.brandwatch_mentions;"
   ```

3. **Inspect table creation:**
   - The ETL script that created `silver.brandwatch_mentions` contains the exact logic
   - Look for SQL CREATE TABLE or INSERT statements with `is_boycott`

## Using the Audit Results

After reviewing samples:

1. **Document errors:**
   - List false positives and false negatives
   - Note common patterns

2. **Propose improvements:**
   - Add missing keywords
   - Add exclusion patterns
   - Consider regex for brand-specific hashtags

3. **Update classifier:**
   - Modify ETL script (if accessible)
   - Or create a post-processing step to refine flags

4. **Re-run ETL:**
   - Rebuild `silver.brandwatch_mentions` with improved classifier
   - Re-run downstream analyses

## Example: What to Look For

### Good Boycott Examples (True Positives)
- "Boycott Starbucks for supporting Israel"
- "Don't buy from Target - they support Pride"
- "#boycott #starbucks"

### False Positives (Should be FALSE)
- "I'm boycotting homework this week" (joke)
- "The Montgomery bus boycott was historic" (historical)

### False Negatives (Should be TRUE)
- "Stop supporting Starbucks" (missing pattern)
- "We must refuse to shop at Target" (missing pattern)
- "Avoid McDonald's" (missing pattern)

