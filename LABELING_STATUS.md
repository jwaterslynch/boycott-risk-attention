# Labeling Status & Next Steps

## Current Status

✅ **CSV prepared for labeling**
- File: `data/processed/boycott_classifier_samples.csv`
- Total rows: 100 (50 boycott + 50 non_boycott)
- `human_label` column added (empty, ready for labels)

✅ **Accuracy analysis script ready**
- File: `scripts/analyze_classifier_accuracy.py`
- Computes: precision, recall, F1, confusion matrix
- Shows: false positives, false negatives, error patterns
- Saves summary to: `data/processed/classifier_accuracy_summary.csv`

✅ **Documentation ready**
- `CODING_GUIDE_BOYCOTT_CLASSIFIER.md` - Practical labeling guide
- `METHODS_APPENDIX_CODING_RATIONALE.md` - For paper Methods section
- `BOYCOTT_CLASSIFIER_V2.md` - Classifier documentation

## Next Steps

### 1. Label the Samples

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
open data/processed/boycott_classifier_samples.csv
```

**Labeling rules:**
- `boycott` → explicit boycott call/endorsement/mobilization/meta-discussion
- `non_boycott` → generic criticism, spam, policy bans, unrelated
- `unclear` → only if genuinely uncertain (should be rare)

**Reference:** See `CODING_GUIDE_BOYCOTT_CLASSIFIER.md` for detailed examples

### 2. Run Accuracy Analysis

After labeling at least 50-100 rows:

```bash
source .venv/bin/activate
python scripts/analyze_classifier_accuracy.py
```

**Output will show:**
- Overall accuracy
- Precision (of flagged boycotts, how many are real?)
- Recall (of real boycotts, how many did we catch?)
- F1 score
- False positives list
- False negatives list
- Confusion matrix

### 3. Review Results

- Check precision/recall metrics
- Review false positive/negative patterns
- Decide if v2 classifier is good enough to lock in

### 4. Update ETL (After Validation)

**ONLY AFTER** human validation confirms v2 is good:

1. Get SQL pattern:
   ```bash
   python scripts/update_boycott_classifier.py --sql-only
   ```

2. Update ETL script:
   - Edit `/Volumes/Jules Hardrive/data/brandwatch/etl_brandwatch.sh`
   - Replace old `is_boycott` CASE expression with v2 SQL

3. Re-run ETL to rebuild `silver.brandwatch_mentions`

4. Rebuild derived tables:
   ```bash
   python scripts/build_boycott_events_all_brands.py
   python scripts/sample_boycott_classifier_examples.py
   ```

## What NOT to Do Yet

❌ **DO NOT** touch ETL code yet
❌ **DO NOT** modify classifier logic yet
❌ **DO NOT** rebuild silver tables yet
❌ **DO NOT** infer labels automatically

Wait for human validation to complete first.

## Files Ready

- ✅ `data/processed/boycott_classifier_samples.csv` - Ready for labeling
- ✅ `scripts/analyze_classifier_accuracy.py` - Ready to run
- ✅ `scripts/prepare_labeling_template.py` - Already run (added column)
- ✅ `scripts/update_boycott_classifier.py` - Ready for ETL update (after validation)

## Quick Reference

**Labeling decision rule:**
1. Is it explicit boycott call/endorsement/mobilization? → `boycott`
2. Is it generic criticism/spam/policy ban? → `non_boycott`
3. Genuinely uncertain? → `unclear` (rare)

**After labeling:**
```bash
python scripts/analyze_classifier_accuracy.py
```

**After validation:**
```bash
python scripts/update_boycott_classifier.py --sql-only  # Get SQL for ETL
# Then update ETL and rebuild
```

