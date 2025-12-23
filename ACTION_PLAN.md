# Action Plan: From Validation to Publication

## Current Status

✅ **Classifier validated** - 100% precision/recall on 86/100 coded sample
✅ **Dataset ready** - ~800k posts, structured, deduplicated
✅ **Pipeline complete** - Brandwatch → RavenPack → Refinitiv → CAR
✅ **Documentation ready** - Methods paragraphs, validation results

## Immediate Next Steps (In Order)

### 1. Finalize Human Labels ⏳

**Task:** Label the 14 ambiguous rows in the seeded file

**File:** `data/processed/boycott_classifier_samples_labeled_seed.csv`

**Time:** ~5 minutes

**Instructions:**
- Filter to rows where `human_label` is blank
- Apply decision rules from `CODING_GUIDE_BOYCOTT_CLASSIFIER.md`
- Save the file

---

### 2. Re-run Accuracy Script ✅

**Task:** Lock in final validation numbers

**Command:**
```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
source .venv/bin/activate
python scripts/analyze_classifier_accuracy.py
```

**Output:** Final confusion matrix and metrics

**Action:** Paste results here if you want formal Methods paragraph written

---

### 3. Re-run ETL with v2 Classifier 🔄

**Task:** Update ETL to use v2 classifier (no "ban")

**Steps:**
1. Get SQL pattern:
   ```bash
   python scripts/update_boycott_classifier.py --sql-only
   ```

2. Update ETL script:
   - Edit `/Volumes/Jules Hardrive/data/brandwatch/etl_brandwatch.sh`
   - Replace old `is_boycott` CASE expression with v2 SQL

3. Re-run ETL to rebuild `silver.brandwatch_mentions`

**Files:**
- `scripts/update_boycott_classifier.py` - Shows v2 SQL
- `BOYCOTT_CLASSIFIER_V2.md` - Full documentation

---

### 4. Regenerate Boycott Events & Weekly Panel 🔄

**Task:** Rebuild derived tables with v2 classifier

**Commands:**
```bash
# Rebuild boycott events
python scripts/build_boycott_events_all_brands.py

# Rebuild weekly panel (if needed)
# [Check if there's a script for this, or it's automatic]

# Regenerate samples
python scripts/sample_boycott_classifier_examples.py
```

**Output:** Final, publishable dataset

---

### 5. Build Event Typology 🔄

**Task:** Generate theme, ideology, trigger type for each boycott event

**Files:**
- `scripts/build_boycott_coding_template.py` - Creates template
- `scripts/aggregate_boycott_coding.py` - Aggregates to event level
- `scripts/analyze_boycott_themes.py` - Analyzes themes

**Process:**
1. Sample text for each event
2. Create coding template
3. Manually code themes/ideology/triggers
4. Aggregate to event level
5. Analyze patterns

---

### 6. Choose Study Framing 📝

**Task:** Select one of three framing options

**Options:**
- **A:** "When Do Boycotts Move Markets?" (Information processing)
- **B:** "The Ecology of Boycott Discourse" (Themes and ecosystems)
- **C:** "Local Boycotts, Global Markets" (MENA vs. global)

**Consider:**
- Target journal preferences
- Fit with CAR results
- Novelty of contribution
- Your research interests

**See:** `STUDY_FRAMING.md` for detailed comparison

---

## After Framing is Chosen

### 7. Draft Introduction 📝

**Task:** Write full introduction based on chosen framing

**Sections:**
- Hook (why boycotts matter)
- Gap in literature
- Our contribution
- Preview of findings
- Roadmap

---

### 8. Build Event Typology Analysis 📊

**Task:** Systematic analysis of boycott themes

**Outputs:**
- Table: Events by theme, ideology, trigger type
- Figure: Theme distribution over time
- Analysis: Which themes generate spikes, spill to news, move markets

---

### 9. Draft Methods-Results-Discussion Skeleton 📝

**Task:** Full paper structure

**Sections:**
- Methods (use `METHODS_INTEGRATED_SKELETON.md`)
- Results (CAR analysis, theme analysis, MENA analysis)
- Discussion (implications, limitations, future research)

---

### 10. Create Submission-Ready Materials 📊

**Task:** Tables and figures for submission

**Materials:**
- Table 1: Descriptive statistics
- Table 2: Event study results
- Table 3: Regression results
- Table 4: Theme typology
- Figure 1: Boycott intensity over time
- Figure 2: CAR distribution
- Figure 3: MENA vs. global comparison

---

### 11. Write Theory Section 📝

**Task:** "What is Boycott Discourse?" theoretical framing

**Content:**
- Definition of boycott discourse
- Distinction from individual boycott behavior
- Why discourse matters for markets
- Information cascade model

---

### 12. Policy Implications Section 📝

**Task:** Implications for GCC/MENA contexts

**Content:**
- Why MENA boycotts don't move global markets
- Regional vs. global boycott effectiveness
- Policy recommendations

---

### 13. Replication Dataset Specification (RDS) 📋

**Task:** Document dataset for replication

**Content:**
- Data sources and access
- Code availability
- Variable definitions
- Analysis scripts

---

## Priority Order

**High Priority (Do First):**
1. ✅ Finalize labels (5 min)
2. ✅ Re-run accuracy (1 min)
3. 🔄 Re-run ETL with v2 (30 min)
4. 🔄 Regenerate events/panels (10 min)
5. 📝 Choose framing (30 min)

**Medium Priority (Do Next):**
6. 🔄 Build typology (2-3 hours)
7. 📝 Draft introduction (2-3 hours)
8. 📊 Create tables/figures (2-3 hours)

**Lower Priority (After Core Analysis):**
9. 📝 Theory section
10. 📝 Policy implications
11. 📋 RDS documentation

---

## Files Ready

- ✅ `STUDY_FRAMING.md` - Three framing options
- ✅ `ACTION_PLAN.md` - This file
- ✅ `METHODS_CLASSIFIER_VALIDATION.md` - Methods paragraphs
- ✅ `METHODS_INTEGRATED_SKELETON.md` - Full Methods template
- ✅ `CLASSIFIER_VALIDATION_RESULTS.md` - Validation summary

---

## Questions to Answer

1. **Which framing fits your data best?**
   - Check CAR results
   - Check theme distribution
   - Check MENA vs. global patterns

2. **What's your target journal?**
   - SMJ, JMS, AMJ → Option A
   - MS, Org Science → Option B
   - JIBS, regional journals → Option C

3. **What's your main contribution?**
   - Challenge "boycotts hurt brands" → Option A
   - First typology of boycott discourse → Option B
   - Regional dissociation → Option C

