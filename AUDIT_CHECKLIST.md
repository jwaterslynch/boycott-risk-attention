# Classifier Audit Checklist

## Quick Start

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
open data/processed/boycott_classifier_samples.csv
```

## Step-by-Step Audit Process

### 1. Add Human Label Column

In Excel/Numbers:
- Add new column: `human_label`
- Values: `boycott`, `non_boycott`, `unclear`

### 2. Review Boycott Samples (50 rows)

For rows where `classifier_label = "boycott"`:

**Mark as `human_label = "boycott"` if:**
- ✅ Clearly calling for boycott/not buying/banning the brand
- ✅ Using boycott hashtags (#BoycottStarbucks, etc.)
- ✅ Explicit consumer action language

**Mark as `human_label = "non_boycott"` if:**
- ❌ Historical references ("Montgomery bus boycott")
- ❌ Jokes/memes ("boycotting homework")
- ❌ Generic market analysis mentioning "boycott" as keyword
- ❌ "Ban" used in unrelated context
- ❌ Abstract discussion without consumer action

**Mark as `human_label = "unclear"` if:**
- 🤷 You genuinely can't tell
- 🤷 Ambiguous context

### 3. Review Non-Boycott Samples (50 rows)

For rows where `classifier_label = "non_boycott"`:

**Mark as `human_label = "boycott"` if:**
- ❌ Clearly calling for boycott but using different language:
  - "stop supporting [brand]"
  - "never buying [brand] again"
  - "avoid [brand] at all costs"
  - "refuse to shop at [brand]"
  - "don't give money to [brand]"
  - Non-English equivalents ("boicot", "boykott", Arabic)

**Mark as `human_label = "non_boycott"` if:**
- ✅ Not about boycotting/avoiding the brand

### 4. Save and Analyze

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python scripts/analyze_classifier_accuracy.py
```

## What to Look For

### Common False Positive Patterns
- Historical references
- Jokes/memes
- Generic market analysis
- "Ban" in unrelated contexts
- Abstract discussions

### Common False Negative Patterns
- "stop supporting [brand]"
- "never buying [brand] again"
- "avoid [brand]"
- "refuse to shop at [brand]"
- "don't give money to [brand]"
- Non-English boycott terms

## After Analysis

Once you run `analyze_classifier_accuracy.py`, you'll get:
- Overall accuracy
- Precision (of flagged boycotts, how many are real?)
- Recall (of real boycotts, how many did we catch?)
- Lists of false positives and false negatives

**Share the summary and 2-3 example FP/FN rows** to refine the classifier.

## Tips

- **Don't overthink:** If it's clearly a boycott call → `boycott`. If clearly not → `non_boycott`. If unsure → `unclear`.
- **Focus on patterns:** Look for systematic errors, not individual edge cases.
- **Partial labeling is fine:** Even 40-60 labels will give good signal.
- **Save frequently:** Don't lose your work!

