# Pre-labeling Summary

## What Was Done

Ran `scripts/prelabel_classifier_samples.py` to auto-label obvious cases:

- **36 rows** auto-labeled as `boycott` (classifier says boycott + has boycott language)
- **50 rows** auto-labeled as `non_boycott` (classifier says non_boycott + no boycott language)
- **14 rows** left blank for manual review (ambiguous/possible errors)

## Output File

`data/processed/boycott_classifier_samples_labeled_seed.csv`

## Next Steps

### 1. Open the Seeded File

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
open data/processed/boycott_classifier_samples_labeled_seed.csv
```

### 2. Filter to Blank Rows

In Excel/Numbers:
- Filter `human_label` column to show only blank/empty values
- You should see 14 rows that need manual review

### 3. Label the Ambiguous Cases

For each blank row, apply the decision rules:

**Set to `boycott` if:**
- Explicit "boycott X", "boycotting X", "I've been boycotting X..."
- BDS/Gaza/Tigray/labor campaigns that clearly tell people not to buy/support the brand
- Meta-discussion about whether/how to boycott the brand (boycott fatigue, strategy posts, etc.)
- Union/labor posts that explicitly say "don't buy", "boycott", "stop supporting", etc.

**Set to `non_boycott` if:**
- Regulatory/policy "ban" (plastic pods, conversion therapy bans, etc.)
- Spam/account-selling lists ("Wendys – $4", etc.)
- Generic wage/inequality/CEO-pay discourse with no "don't buy/boycott" framing
- Generic labor/economics pieces where brands are just illustrative examples

**Set to `unclear` if:**
- Genuinely can't decide after reading full_text (should be rare)

### 4. Save and Analyze

After labeling all 14 ambiguous cases:

```bash
source .venv/bin/activate
python scripts/analyze_classifier_accuracy.py
```

The analysis script will automatically use the seeded file if it exists.

### 5. Optional: Copy to Original

If you want to use the original filename:

```bash
cp data/processed/boycott_classifier_samples_labeled_seed.csv \
   data/processed/boycott_classifier_samples.csv
```

## What Was Auto-Labeled

### Auto-labeled as `boycott` (36 rows)
- Clear true positives where classifier says boycott AND text contains boycott language
- Examples: "#BoycottStarbucks", "I'm boycotting X", "don't buy from X", etc.

### Auto-labeled as `non_boycott` (50 rows)
- Clear true negatives where classifier says non_boycott AND text has no boycott language
- Examples: Generic wage discussions, CEO pay, labor conditions without boycott calls

### Left Blank (14 rows)
- Ambiguous cases that need human judgment
- Likely includes: regulatory "ban" posts, spam, edge cases where classifier and language don't align

## Reference

See `CODING_GUIDE_BOYCOTT_CLASSIFIER.md` for detailed labeling rules and examples.

