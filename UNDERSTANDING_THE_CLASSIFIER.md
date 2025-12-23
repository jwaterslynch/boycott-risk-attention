# Understanding the Boycott Classifier

## What You Asked

You want to understand how the `is_boycott` classifier works and audit it to identify false positives and false negatives.

## What We Built

1. **Documentation** (`BOYCOTT_CLASSIFIER_DOCS.md`)
   - Explains how the classifier works
   - Lists known patterns
   - Documents limitations

2. **Audit Scripts**
   - `scripts/audit_boycott_classifier.py` - Quick audit (metadata only)
   - `scripts/audit_boycott_classifier_with_text.py` - Full audit (with text from CSV files)

3. **Audit Guide** (`CLASSIFIER_AUDIT_GUIDE.md`)
   - Step-by-step process for reviewing samples
   - What to look for
   - How to document findings

## How the Classifier Works

### Simple Keyword Matching

The `is_boycott` flag is created using **simple SQL LIKE patterns**:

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

### Known Patterns

The classifier flags `is_boycott = TRUE` if text contains:
- `'%boycott%'` - word "boycott"
- `'%#boycott%'` - hashtag "#boycott"
- `'%don''t buy%'` - "don't buy"
- `'%do not buy%'` - "do not buy"
- `'% ban %'` - " ban " (with spaces)

**Note:** There may be additional patterns in the actual ETL code. The exact implementation is in the script that created `silver.brandwatch_mentions`.

## How to Audit It

### Step 1: Generate Samples

**Option A: Quick (metadata only)**
```bash
python scripts/audit_boycott_classifier.py
```

**Option B: Full (with text)**
```bash
python scripts/audit_boycott_classifier_with_text.py
```

This creates:
- `classifier_audit_boycott_samples_with_text.csv` - 50 random boycott examples
- `classifier_audit_non_boycott_samples_with_text.csv` - 50 random non-boycott examples

### Step 2: Review Samples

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

### Step 3: Document Findings

Create a summary with:
- Examples of false positives
- Examples of false negatives
- Recommendations for improvement

## What to Look For

### ✅ Good Examples (True Positives)

- "Boycott Starbucks for supporting Israel"
- "Don't buy from Target"
- "#boycott #starbucks"

### ❌ False Positives (Should be FALSE)

- "I'm boycotting homework" (joke)
- "The Montgomery bus boycott" (historical)
- Unrelated mentions of "boycott"

### ❌ False Negatives (Should be TRUE)

- "Stop supporting Starbucks"
- "Refuse to shop at Target"
- "Avoid McDonald's"
- "Don't support [brand]"

## Potential Improvements

### Add These Patterns

1. **Stop/Refuse:**
   - `'%stop supporting%'`
   - `'%refuse to%'`
   - `'%don''t support%'`

2. **Avoid:**
   - `'%avoid [brand]%'`
   - `'%stay away from%'`

3. **Multi-Language:**
   - Arabic: `'%مقاطعة%'`
   - Spanish: `'%boicot%'`

### Exclude These Patterns

1. **Historical:**
   - Exclude if "montgomery" + "boycott"
   - Exclude if "historical" + "boycott"

2. **Jokes:**
   - Exclude if "boycott" + "homework"
   - Exclude if "boycott" + "alarm"

## Current Status

- **Classifier Type:** Simple keyword matching (SQL LIKE)
- **Coverage:** Basic English patterns
- **Known Issues:** 
  - May miss "stop supporting" type language
  - May catch jokes/historical references
- **Next Steps:** 
  - ✅ Audit scripts created
  - ⏳ Run audit and review samples
  - ⏳ Document findings
  - ⏳ Propose improvements

## Files Ready

- `BOYCOTT_CLASSIFIER_DOCS.md` - Complete documentation
- `CLASSIFIER_AUDIT_GUIDE.md` - Step-by-step audit guide
- `scripts/audit_boycott_classifier.py` - Quick audit script
- `scripts/audit_boycott_classifier_with_text.py` - Full audit script

## Quick Start

```bash
# Generate samples with text
python scripts/audit_boycott_classifier_with_text.py

# Review the CSV files
open data/processed/classifier_audit_boycott_samples_with_text.csv
open data/processed/classifier_audit_non_boycott_samples_with_text.csv
```

Then manually review and document your findings!

