# Classifier Refinement Summary

## What We Did

Based on manual audit of 100 random samples from `boycott_classifier_samples.csv`, we refined the `is_boycott` classifier to improve precision.

## Key Findings from Audit

### True Positives (Good)
- **~85-90%** of "boycott" flagged posts were genuine boycotts
- Clear examples: Gaza/Palestine, Tigray/Ethiopia, union/labor, fair food, BDS campaigns
- Most real boycotts use explicit "boycott" vocabulary

### False Positives (Problem)
- **Main issue**: "ban" pattern catching regulatory/policy content
  - "governments are taking an initiative to ban the use of single-use plastic pods"
  - Generic policy discussions unrelated to consumer boycotts
  - Spam/unrelated content

### False Negatives (Minor)
- Some "stop supporting [brand]" language
- But most real boycotts use "boycott" vocabulary, so recall is acceptable

## Refinement: Remove "ban" Pattern

### Changes
- ❌ **Removed**: `% ban %` pattern
- ✅ **Kept**: `boycott`, `boycotting`, `boycotted`, `#boycott`
- ✅ **Kept**: `don't buy`, `do not buy`

### Rationale
- Real boycotts use "boycott" language (confirmed by audit)
- "ban" was causing systematic false positives
- Acceptable trade-off: miss occasional "ban Starbucks" posts that don't use "boycott"

## New SQL Pattern

```sql
CASE
  WHEN lower(
    COALESCE("Full Text", '') || ' ' ||
    COALESCE("Title", '') || ' ' ||
    COALESCE("Snippet", '')
  ) LIKE '%boycott%'
     OR lower(...) LIKE '%boycotting%'
     OR lower(...) LIKE '%boycotted%'
     OR lower(...) LIKE '%#boycott%'
     OR lower(...) LIKE '%don''t buy%'
     OR lower(...) LIKE '%do not buy%'
  THEN TRUE
  ELSE FALSE
END AS is_boycott
```

## How to Apply

### Option 1: Re-run ETL (Recommended)

1. **Get the SQL pattern:**
   ```bash
   cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
   source .venv/bin/activate
   python scripts/update_boycott_classifier.py --sql-only
   ```

2. **Update ETL script:**
   - Edit `/Volumes/Jules Hardrive/data/brandwatch/etl_brandwatch.sh`
   - Replace the old `is_boycott` CASE expression with the new one

3. **Re-run ETL:**
   - This will rebuild `silver.brandwatch_mentions` with the new classifier

4. **Rebuild derived tables:**
   ```bash
   python scripts/build_boycott_events_all_brands.py
   python scripts/sample_boycott_classifier_examples.py
   ```

### Option 2: Join Back to CSVs (Slow)

If you can't re-run ETL, you could join back to raw CSVs to recompute, but this is slow for 800k+ rows.

## Expected Impact

- **Precision**: Should improve (fewer false positives from "ban")
- **Recall**: Minimal change (real boycotts use "boycott" language)
- **Boycott count**: Likely decreases by 5-15% (removing false positives)

## Files Created

1. **`scripts/update_boycott_classifier.py`**: Shows SQL pattern and update guide
2. **`BOYCOTT_CLASSIFIER_V2.md`**: Full documentation of v2 classifier
3. **`CLASSIFIER_REFINEMENT_SUMMARY.md`**: This file

## Next Steps

1. **Apply the refinement** (re-run ETL with new SQL)
2. **Regenerate samples** and verify improvement
3. **Consider future refinements** based on further audits:
   - "stop supporting [brand]"
   - "never buying [brand] again"
   - "avoid [brand]"
   - Non-English equivalents

## Notes

- The classifier is case-insensitive (lowercase conversion)
- Text is combined from: Full Text + Title + Snippet
- Brand-specific hashtags like `#BoycottStarbucks` are caught by `%boycott%` pattern

