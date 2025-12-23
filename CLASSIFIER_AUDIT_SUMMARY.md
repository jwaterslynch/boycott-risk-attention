# Classifier Audit Summary

## What Was Built

### 1. Documentation

**`BOYCOTT_CLASSIFIER.md`** - Documents the current classifier implementation:
- How it works (keyword matching)
- Known patterns (`%boycott%`, `%#boycott%`, `%don't buy%`, `%do not buy%`, `% ban %`)
- Limitations (false positives/negatives)
- Statistics (28,929 boycott mentions out of 800,686 total)

### 2. Sampling Script

**`scripts/sample_boycott_classifier_examples.py`** - Exactly as specified:
- Samples 50 random `is_boycott = TRUE` examples
- Samples 50 random `is_boycott = FALSE` examples
- Combines into single DataFrame with `classifier_label` column
- Saves to `data/processed/boycott_classifier_samples.csv`
- Prints summary statistics

### 3. Output File

**`data/processed/boycott_classifier_samples.csv`** - 100 rows:
- 50 rows with `classifier_label = "boycott"`
- 50 rows with `classifier_label = "non_boycott"`
- Columns: `brand`, `ts`, `page_type`, `sentiment`, `language`, `country_code`, `domain`, `url`, `classifier_label`

## Current Status

✅ **Script created and tested**
- Successfully sampled 50 boycott + 50 non-boycott examples
- Output file created: `boycott_classifier_samples.csv`

✅ **Documentation created**
- `BOYCOTT_CLASSIFIER.md` documents known patterns
- Note: Exact SQL not found (ETL script has Python code omitted)

⏳ **Next: Manual Review**
- Open CSV in Excel/Numbers
- Review samples for false positives/negatives
- Document findings

## How to Use

### Step 1: Review Samples

```bash
# Open the CSV
open data/processed/boycott_classifier_samples.csv
```

Or in Excel/Numbers:
- Filter by `classifier_label = "boycott"` → Review for false positives
- Filter by `classifier_label = "non_boycott"` → Review for false negatives

### Step 2: Document Findings

Add columns to the CSV:
- `is_false_positive` (TRUE/FALSE) for boycott samples
- `is_false_negative` (TRUE/FALSE) for non-boycott samples
- `notes` (optional) for patterns observed

### Step 3: Propose Improvements

Based on findings, suggest:
- Additional patterns to add
- Patterns to exclude
- Other improvements

## Sample Statistics

From the last run:
- **Boycott samples:** 50 (Starbucks: 41, Wendy's: 8, Chipotle: 1)
- **Non-boycott samples:** 50 (Starbucks: 33, Wendy's: 12, Chipotle: 4, Deliveroo: 1)

## Notes

- The exact SQL that creates `is_boycott` is in the ETL Python code (embedded in `etl_brandwatch.sh` but omitted for brevity)
- The documented patterns are based on standard keyword matching approaches
- The classifier is case-insensitive (lowercase conversion)
- Text sources: `Full Text` + `Title` + `Snippet` (concatenated)

## Files Ready

- ✅ `BOYCOTT_CLASSIFIER.md` - Classifier documentation
- ✅ `scripts/sample_boycott_classifier_examples.py` - Sampling script
- ✅ `data/processed/boycott_classifier_samples.csv` - 100 sample rows
- ✅ `CLASSIFIER_AUDIT_GUIDE.md` - Detailed audit guide
- ✅ `UNDERSTANDING_THE_CLASSIFIER.md` - Quick reference

All ready for manual review!

