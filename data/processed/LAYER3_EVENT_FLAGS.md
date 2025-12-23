# Layer 3: Event Flags

**Date:** 2025-01-XX  
**Status:** ✅ Complete

---

## OVERVIEW

Layer 3 adds event flags to the brand-day panel (Layer 2), including:
- **Boycott classifier flags** (from Layer 1)
- **RavenPack news linkage** (news-backed events)

This layer enables identification of boycott events that are:
1. **Social media-driven** (boycott mentions in Brandwatch)
2. **News-backed** (covered in RavenPack news)
3. **Both** (social media + news coverage)

---

## SCHEMA

### Columns Added to Layer 2

| Column | Type | Description |
|--------|------|-------------|
| `boycott_mentions` | int | Total boycott mentions (with echo) for this brand-day |
| `boycott_unique_posts` | int | Count of unique posts flagged as boycott |
| `boycott_echo` | int | Total echo count for boycott posts |
| `boycott_share` | float | Share of total mentions that are boycott-related (0-1) |
| `ravenpack_event_count` | int | Number of boycott-related RavenPack events on this day |
| `ravenpack_titles` | str | Sample titles from RavenPack events (first 3, pipe-separated) |
| `news_backed` | bool | True if both boycott activity AND RavenPack event on same day |

---

## BOYCOTT CLASSIFIER

### Strategy
**High precision, lower recall** (Option A: Brand Proximity)
- Direct boycott language requires brand proximity (~50 chars)
- Explicit call-to-action patterns
- Brand-specific hashtags
- Context terms (already brand-filtered)
- Exclude spam/bot/incidental mentions

### Performance
- **Precision:** ~86% (validated on 50-sample)
- **Recall:** ~92% (validated on 50-sample)
- **Flagged posts:** 1,939 (0.74% of total)

### Match Types
- **Direct:** Boycott terms within 50 chars of brand name
- **Call-to-action:** Explicit "don't buy", "never purchase" patterns
- **Hashtag:** Brand-specific boycott hashtags (#boycottstarbucks)
- **Context:** Context terms (free palestine, fair food, CIW)

---

## RAVENPACK LINKAGE

### Methodology
1. **Load RavenPack events** for our brands (2019-2025)
2. **Filter for boycott-related** events using keywords:
   - boycott, boycotting, boycotts, boycotted
   - bds, fair food, ciw
   - free palestine, palestine, gaza, israel
   - union, strike, labor
3. **Link to brand-day panel** by brand + date
4. **Create news_backed flag** for days with both boycott activity AND RavenPack event

### Results
- **Total RavenPack events:** 45,041
- **Events for our brands:** 18,869
- **Boycott-related events:** 185
- **Brand-days with RavenPack events:** 48
- **News-backed boycott days:** 19 (2.2% of boycott days)

### Brand Name Mapping
- `Starbucks Corp.` → `starbucks`
- `Chipotle Mexican Grill Inc.` → `chipotle`
- `The Wendy's Co.` → `wendy`
- `Krispy Kreme Inc.` → `krispykreme`

---

## SUMMARY STATISTICS

### Boycott Activity
- **Total brand-days:** 5,682
- **Brand-days with boycott activity:** 850 (15.0%)
- **Total boycott mentions:** 1,939

### News-Backed Events
- **News-backed boycott days:** 19 (2.2% of boycott days)
- **Top news-backed day:** Starbucks 2023-11-17 (12 mentions, 6 RP events)
  - "Starbucks Baristas Strike on 'Red Cup Day'"

### Top Boycott Days (by mentions)
| Brand | Date | Mentions | Share | News-Backed |
|-------|------|----------|-------|-------------|
| starbucks | 2023-10-30 | 71 | 19.6% | No |
| starbucks | 2020-06-12 | 65 | 7.3% | No |
| starbucks | 2021-12-03 | 45 | 36.3% | No |
| starbucks | 2020-06-11 | 38 | 7.5% | No |
| starbucks | 2023-10-29 | 22 | 13.6% | No |

**Note:** Most high-volume boycott days are NOT news-backed, suggesting social media-driven boycotts that don't make mainstream news.

---

## FILES

### Input Files
- `layer2_brand_day_panel.parquet` - Brand-day panel from Phase 3
- `data/raw/ravenpack/events_all_brands_2019_2025.csv` - RavenPack events

### Output Files
- `layer2_brand_day_panel.parquet` - Updated with event flags
- `layer2_brand_day_panel.csv` - CSV version

### Scripts
- `src/etl/classify_boycott.py` - Boycott classifier (Phase 4.1)
- `src/etl/link_ravenpack.py` - RavenPack linkage (Phase 4.3)

---

## INTERPRETATION

### News-Backed vs. Social-Only Boycotts

**News-backed (19 days, 2.2%):**
- Typically union/labor-related (Starbucks strikes)
- Covered by mainstream news
- May have different market impact than social-only

**Social-only (831 days, 97.8%):**
- Driven by social media without news coverage
- Examples: Gaza boycott (Oct 2023), Fair Food campaign
- May represent grassroots movements

### Research Implications

1. **News-backed events** may be more "legitimate" or have different market impact
2. **Social-only events** may represent emerging trends before news coverage
3. **Both types** are valid for analysis, but may need separate treatment

---

## NEXT STEPS

**Phase 5: Build Layer 4 (Returns)**
- Link stock returns data
- Calculate market-adjusted returns
- Create event study dataset

---

**END OF LAYER 3 DOCUMENTATION**

