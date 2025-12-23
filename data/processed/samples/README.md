# Classifier Development Samples

**Created:** 2025-01-XX  
**Purpose:** Sample datasets for developing and validating the boycott classifier

---

## FILES CREATED

### 1. `known_boycott_periods.csv` (450 posts)

**Purpose:** Posts from known high-boycott periods - shows what real boycott discourse looks like.

**Sources:**
- **Starbucks Gaza (Oct 15 - Nov 15, 2023):** 200 posts
- **Starbucks Union Drive (Dec 2021):** 100 posts
- **Wendy's Fair Food / #boycottwendys (2021):** 50 posts
- **Chipotle High Activity (2021-2022):** 100 posts

**Key Feature:** Includes ALL posts from these periods (not just classifier-flagged), so you can see:
- What real boycott discourse looks like
- What the classifier might be missing
- Context around boycott discussions

---

### 2. `baseline_periods.csv` (500 posts)

**Purpose:** Posts from "quiet" periods with no known boycott activity - baseline for comparison.

**Sources:**
- **March 2022:** Starbucks (100), Wendy's (100), Chipotle (100)
- **March 2021:** Krispy Kreme (100), Deliveroo (100)

**Key Feature:** Random sample from quiet months - shows normal brand mentions without boycott context.

---

### 3. `random_stratified.csv` (500 posts)

**Purpose:** Random stratified sample - general brand mentions across time and brands.

**Stratification:**
- **By Brand:** 100 posts per brand (Starbucks, Wendy's, Chipotle, Krispy Kreme, Deliveroo)
- **By Year:** Roughly equal across 2020-2023 (~25 per year per brand)

**Key Feature:** No filtering by boycott status - just random brand mentions to see general discourse patterns.

---

### 4. `schema_and_stats.csv` (20 rows)

**Purpose:** Metadata about the Brandwatch data structure and coverage.

**Contents:**
- Brand-year combinations available
- CSV file locations
- File sizes
- Column counts
- Date ranges
- Data quality notes

**Use:** Understand what data is available and where to find it.

---

## COLUMNS INCLUDED

All sample files include (if available in source):

- **Full Text** - Complete post content (most important for classifier)
- **Date** - Post timestamp
- **Page Type** - Platform (Twitter, Reddit, Tumblr, etc.)
- **Url** - Source URL
- **Sentiment** - Brandwatch sentiment classification
- **Language** - Language code
- **Country Code** - Geographic location
- **Brand** - Brand name
- **sample_source** - Which sample this post came from (for tracking)

Plus ~150 additional Brandwatch metadata columns (engagement metrics, author info, etc.)

---

## USAGE

### For Classifier Development:

1. **Start with `known_boycott_periods.csv`:**
   - Read actual boycott discourse
   - Identify patterns in real boycott calls
   - See what language people use

2. **Compare with `baseline_periods.csv`:**
   - See normal brand mentions
   - Identify what's different about boycott discourse
   - Find edge cases

3. **Use `random_stratified.csv`:**
   - Test classifier on general mentions
   - Find false positives
   - Understand data distribution

4. **Reference `schema_and_stats.csv`:**
   - Know what data is available
   - Plan full ETL process
   - Understand data structure

---

## NEXT STEPS

1. **Manual Review:** Read through `known_boycott_periods.csv` to understand real boycott discourse
2. **Pattern Identification:** Identify common patterns in boycott calls
3. **Classifier Design:** Design new classifier based on real patterns
4. **Validation:** Test on these samples before full ETL

---

## NOTES

- **Total Posts:** ~1,450 posts across all files
- **Date Range:** 2020-2023 (varies by file)
- **Brands:** Starbucks, Wendy's, Chipotle, Krispy Kreme, Deliveroo
- **Full Text Available:** Yes - all posts have full text extracted from CSVs

---

**These samples are ready for classifier development and validation.**

