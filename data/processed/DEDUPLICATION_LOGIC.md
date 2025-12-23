# Deduplication Logic

**Date:** 2025-01-XX  
**Purpose:** Document and implement deduplication rules for Brandwatch data

---

## PROBLEM

Brandwatch data contains duplicates from:
1. **Tumblr reblogs** - Same content, different URLs
2. **Cross-posted content** - Same text on multiple platforms
3. **Potential data export duplicates** - Same post exported multiple times

---

## DEDUPLICATION RULES

### Rule 1: Exact URL Duplicates
- **If two rows have identical "Url"**, keep only the first occurrence
- **Sort by Date ascending** before deduplication (keep earliest)
- **Rationale:** Same URL = same post, regardless of other fields

### Rule 2: Near-Duplicate Text (Same Brand-Day)
- **Compute text fingerprint:** First 200 characters of "Full Text", lowercased, whitespace-normalized
- **Within each brand-day**, if fingerprint matches, keep only first occurrence
- **Rationale:** Catches Tumblr reblogs and cross-posts where URL differs but content is identical

### Rule 3: Preserve Reblog Signal
- **Before deduplication**, count total mentions per unique fingerprint
- **Store as "echo_count"** on the surviving row
- **Rationale:** Preserves diffusion/virality information for analysis

---

## WHAT WE KEEP

- ✅ One row per unique (brand, date_only, text_fingerprint) combination
- ✅ Original full text preserved
- ✅ Reblog/echo count attached
- ✅ Earliest occurrence (by date)

## WHAT WE LOSE

- ❌ Individual reblog metadata (author, exact timestamp of reblog)
- ❌ Duplicate URLs (kept first only)
- ❌ Near-duplicate text within same brand-day (kept first only)

**Tradeoff:** Acceptable for clean aggregation and analysis.

---

## IMPLEMENTATION DETAILS

### Text Normalization
```python
def normalize_text(text):
    """Normalize text for fingerprinting."""
    if pd.isna(text) or text == '':
        return ''
    # Take first 200 chars, lowercase, normalize whitespace
    text = str(text)[:200].lower()
    text = ' '.join(text.split())  # normalize whitespace
    return text
```

### Fingerprint Computation
```python
def compute_fingerprint(text):
    """Compute MD5 hash of normalized text."""
    normalized = normalize_text(text)
    if normalized == '':
        return None
    return hashlib.md5(normalized.encode()).hexdigest()
```

### Deduplication Order
1. Sort by `parsed_date` (ascending)
2. Remove exact URL duplicates (keep first)
3. Group by `(brand, date_only, text_fingerprint)`
4. Count echoes per group
5. Keep first occurrence per group
6. Attach `echo_count` to surviving row

---

## EXPECTED RESULTS

Based on typical social media data:
- **URL duplicates:** ~5-10% of rows
- **Text duplicates (reblogs):** ~10-20% of rows
- **Total deduplication rate:** ~15-25%

**Target:** Reduce 800,686 posts to ~600,000-680,000 unique posts

---

## VALIDATION

After deduplication, verify:
1. ✅ No duplicate URLs exist
2. ✅ No duplicate (brand, date_only, text_fingerprint) combinations
3. ✅ echo_count >= 1 for all rows
4. ✅ Total row reduction is reasonable (15-25%)
5. ✅ High echo_count posts are legitimately viral content

---

**END OF DEDUPLICATION LOGIC**
