# Quick Start Guide for New Agent

**Read this first, then read `PROJECT_HANDOFF.md` for full context.**

---

## 🚨 Critical Issues (Fix These First)

### 1. RavenPack Filter is Broken ⚠️ CRITICAL
- **File:** `src/etl/link_ravenpack.py` (lines 43-46)
- **Problem:** Matches on "labor", "union", "strike" → 99.5% false positives (only 1/185 is real boycott coverage)
- **Fix:** Remove "union", "strike", "labor" from keywords. Require explicit boycott language:
  - Keep: "boycott", "boycotting", "BDS", "fair food", "gaza boycott", "palestine boycott"
  - Remove: "union", "strike", "labor" (unless explicitly paired with boycott)
- **Expected result:** ~1-5 real events (down from 185)
- **Validation:** Run `scripts/show_ravenpack_boycott_events.py` to review matches

### 2. RavenPack Needs Deduplication
- **File:** `data/raw/ravenpack/events_all_brands_2019_2025.csv`
- **Problem:** 51% duplicate rate (48,124 duplicate `RP_DOCUMENT_ID` values)
- **Fix:** Add `df.drop_duplicates(subset=['RP_DOCUMENT_ID'], keep='first')` in `link_ravenpack.py`
- **Expected result:** ~9,000 unique events (down from 18,869 after brand filter)

### 3. Market-Adjusted Returns Not Implemented
- **File:** `src/etl/link_returns.py` (or new script)
- **Problem:** CAR calculation needs market-adjusted returns, not raw returns
- **Fix:** Load S&P 500, calculate `AR = Stock Return - Market Return`, then `CAR = Sum(AR)`
- **Status:** Returns data loaded, market adjustment pending

---

## ✅ What's Working

1. **Layer 1 (Clean Posts):** ✅ Complete - 262,089 unique posts, deduplicated
2. **Layer 2 (Brand-Day Panel):** ✅ Complete - 5,682 brand-days with all metrics
3. **Boycott Classifier V2:** ✅ Complete - 86% precision, validated
4. **Data Quality:** ✅ Excellent - 0% missing on critical fields

---

## 📁 Key Files

### Data Files
- **Layer 1:** `data/processed/layer1_clean_posts.parquet` (262,089 posts)
- **Layer 2:** `data/processed/layer2_brand_day_panel.parquet` (5,682 brand-days)
- **Returns:** `data/processed/returns_brand_day.parquet`
- **Raw Brandwatch:** `data/raw/brandwatch/` (use only `2021/`, not `2021_py/` or `2021_ss/`)
- **Raw RavenPack:** `data/raw/ravenpack/events_all_brands_2019_2025.csv` (canonical)

### Scripts
- **Deduplication:** `src/etl/deduplicate.py` ✅
- **Aggregation:** `src/etl/aggregate_brand_day.py` ✅
- **Classifier:** `src/etl/classify_boycott.py` ✅
- **RavenPack Linkage:** `src/etl/link_ravenpack.py` ⚠️ (needs filter rebuild)
- **Returns Linkage:** `src/etl/link_returns.py` 🚧 (partial)

### Documentation
- **Full Handoff:** `PROJECT_HANDOFF.md` (read this!)
- **Layer Docs:** `data/processed/LAYER*.md`
- **Validation:** `data/processed/*_VALIDATION.md`

---

## 🎯 Immediate Next Steps

### Priority 1: Fix RavenPack Filter ⚠️ CRITICAL
**File:** `src/etl/link_ravenpack.py` (lines 43-46)

**Current (broken):**
```python
BOYCOTT_KEYWORDS = [
    'boycott', 'boycotting', 'boycotts', 'boycotted', 'bds',
    'fair food', 'ciw', 'free palestine', 'palestine', 'gaza', 'israel',
    'union',  # ❌ Too broad
    'strike',  # ❌ Too broad
    'labor',   # ❌ Too broad
]
```

**Required fix:**
```python
BOYCOTT_KEYWORDS = [
    'boycott', 'boycotting', 'boycotts', 'boycotted',
    'bds',  # Boycott, Divestment, Sanctions
    'fair food', 'ciw',  # Coalition of Immokalee Workers
    'gaza boycott', 'palestine boycott',  # Specific campaigns
    'free palestine',  # Only in boycott context
]
# Remove: 'union', 'strike', 'labor'
```

**Validation:** Run `scripts/show_ravenpack_boycott_events.py` to review matches

### Priority 2: Deduplicate RavenPack
**File:** `src/etl/link_ravenpack.py`

Add after loading:
```python
df = df.drop_duplicates(subset=['RP_DOCUMENT_ID'], keep='first')
```

### Priority 3: Re-run RavenPack Linkage
1. Update filter (Priority 1)
2. Deduplicate (Priority 2)
3. Re-run `python src/etl/link_ravenpack.py`
4. Expected: ~1-5 news-backed days (down from 19)

### Priority 4: Complete Returns Integration
1. Load S&P 500 index data
2. Calculate market-adjusted returns: `AR = Stock Return - Market Return`
3. Calculate CARs: `CAR = Sum(AR over event window)`
4. Link to Layer 2/3

---

## 🔍 Validation Commands

```bash
# Activate environment
source .venv/bin/activate

# Check Layer 1
python scripts/validate_deduplication.py

# Check Layer 2
python scripts/validate_brand_day_panel.py

# Inspect RavenPack filter (before fix)
python scripts/show_ravenpack_boycott_events.py

# Audit RavenPack
python scripts/audit_ravenpack_data.py
```

---

## 📊 Current Stats

- **Raw posts:** 800,686
- **Unique posts (Layer 1):** 262,089 (67.3% dedup rate)
- **Brand-days (Layer 2):** 5,682
- **Boycott days:** 850 (15.0% of brand-days)
- **News-backed days:** 19 (will be ~1-5 after filter fix)
- **Boycott classifier precision:** 86% (V2 validated)

---

## ⚠️ Common Pitfalls

1. **Don't use archived data:** `data/processed/ARCHIVE_INVALID/` contains broken data
2. **Don't use duplicate 2021 dirs:** Only use `2021/`, not `2021_py/` or `2021_ss/`
3. **Don't trust old classifier:** Use V2 only (86% precision)
4. **Don't sum raw returns:** Use market-adjusted returns for CAR

---

## 🆘 If Stuck

1. Read `PROJECT_HANDOFF.md` - it has everything
2. Check validation reports in `data/processed/*_VALIDATION.md`
3. Review Layer documentation in `data/processed/LAYER*.md`
4. Check script comments for methodology decisions

---

**Now read `PROJECT_HANDOFF.md` for full context!**
