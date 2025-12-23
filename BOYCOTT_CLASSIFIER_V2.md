# Boycott Classifier v2: Refined Implementation

## Overview

Based on manual audit of 100 random samples, we've refined the `is_boycott` classifier to improve precision by removing the ambiguous "ban" pattern.

## Conceptual Framework

The classifier captures **"boycott discourse"** or **"boycott vocabulary prevalence"** rather than confirmed individual boycott behavior. This includes:

- **Direct boycott calls**: "I will boycott Starbucks"
- **Boycott mobilization**: "Boycott fatigue you bitches are WEAK..."
- **Boycott theory/discourse**: Long-form explainers about boycott strategy
- **Boycott references**: Meta-discussion about boycott phenomena (e.g., "WAR ON CHRISTMAS" red cup boycotts)

This framing is appropriate for measuring weeks where boycott rhetoric is **salient** around the brand, which is the construct of interest for the paper.

## Changes from v1

### Removed
- ❌ `% ban %` pattern (too many false positives from regulatory/policy contexts)

### Kept
- ✅ `boycott`, `boycotting`, `boycotted` (all variations)
- ✅ `#boycott` (hashtag)
- ✅ `don't buy`, `do not buy`

## Rationale

### Why Remove "ban"?

From the audit, we found that "ban" was catching:
- **Regulatory bans**: "governments are taking an initiative to ban the use of single-use plastic pods"
- **Policy discussions**: Generic policy chatter unrelated to consumer boycotts
- **Spam/unrelated content**: Random mentions in unrelated contexts

### Why Keep Everything Else?

The audit confirmed that:
- **"boycott" variations** catch the vast majority of genuine boycott calls:
  - Gaza/Palestine boycotts: "#BoycottStarbucks"
  - Union/labor boycotts: "Not buying anymore Starbucks until partners have their union!"
  - BDS campaigns: "anyways, boycott starbucks, mcdonald's, and disney"
  - Ethical sourcing: "#BoycottEthiopianCoffee"
  - Fair food: "I join them in boycotting Wendy's"

- **"don't buy" / "do not buy"** catch explicit consumer action language

### Trade-off

We accept missing the occasional "ban Starbucks" post that doesn't use "boycott" language, in exchange for:
- **Higher precision**: Fewer false positives from regulatory/policy contexts
- **Cleaner signal**: Focus on consumer boycott vocabulary

## SQL Implementation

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

## Usage

### Update Existing Table

```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate

# Preview changes (dry-run)
python scripts/update_boycott_classifier.py

# Apply changes
python scripts/update_boycott_classifier.py --apply
```

### Rebuild Derived Tables

After updating the classifier, rebuild:

1. **Weekly panel:**
   ```bash
   python scripts/build_boycott_events_all_brands.py
   ```

2. **Event samples:**
   ```bash
   python scripts/sample_boycott_classifier_examples.py
   ```

## Expected Impact

Based on the audit:
- **Precision improvement**: Should reduce false positives from regulatory "ban" mentions
- **Recall**: Minimal change (real boycotts use "boycott" language)
- **Boycott count**: Likely decreases by 5-15% (removing false positives)

## Future Refinements

Based on further audits, we may add:
- "stop supporting [brand]"
- "never buying [brand] again"
- "avoid [brand]"
- "refuse to shop at [brand]"
- Non-English equivalents ("boicot", "boykott", Arabic)

But for now, the v2 classifier focuses on precision over recall.

## Audit Evidence

From manual review of 100 samples:
- **True positives**: ~85-90% of "boycott" flagged posts were genuine boycotts
- **False positives**: Mainly from "ban" pattern catching regulatory/policy content
- **False negatives**: Some "stop supporting" language, but most real boycotts use "boycott" vocabulary

## Notes

- The classifier is case-insensitive (lowercase conversion)
- Text is combined from: Full Text + Title + Snippet
- Brand-specific hashtags like `#BoycottStarbucks` are caught by `%boycott%` pattern

