# Boycott Text Coding Scheme

## Overview

This document describes the coding scheme for classifying boycott text samples. The goal is to categorize boycotts by theme, ideology, and trigger type to enable quantitative analysis of what drives different boycott patterns.

## Coding Columns

### 1. theme_primary (Required)

**What is this boycott about?**

| Category | Description | Examples |
|----------|-------------|----------|
| `labour` | Wages, working conditions, unionization, worker exploitation, strikes | Deliveroo riders, Wendy's farm labor, Starbucks unions |
| `food_safety_health` | E. coli, contamination, unhealthy products, obesity concerns | Food poisoning incidents, health warnings |
| `animal_welfare` | Factory farming, animal abuse in supply chain | Animal cruelty, factory farming practices |
| `lgbtq_gender` | Pride campaigns, trans inclusion, same-sex marriage, gender issues | Target Pride backlash, Bud Light Dylan Mulvaney |
| `race_blm` | BLM, police brutality, racism, anti-Black discrimination | BLM-related boycotts, racial justice |
| `geopolitics_palestine` | Palestine/Gaza, Israel, IDF, BDS movement | Starbucks Gaza boycott, BDS campaigns |
| `geopolitics_other` | Xinjiang/H&M, Russia/Ukraine, China-related nationalism, sanctions | H&M Xinjiang cotton, Russia/Ukraine boycotts |
| `religion_morality` | Blasphemy, anti-Christian, anti-Islam, "immorality", religious sensibilities | Religious objections to products/campaigns |
| `nationalism_identity` | "Unpatriotic", "anti-country", nationalist mobilization | Nationalist boycotts, "buy local" campaigns |
| `corporate_ethics_governance` | Corruption, fraud, tax evasion, executive misbehavior | Corporate scandals, executive misconduct |
| `other` | Hard to classify; joke uses of "boycott"; unclear | Miscellaneous, unclear, or joke boycotts |

### 2. theme_secondary (Optional)

Secondary theme if the boycott has multiple themes. Use same categories as `theme_primary`, or leave blank if not applicable.

### 3. ideology (Required)

**Political/ideological orientation of the boycott**

| Category | Description | Examples |
|----------|-------------|----------|
| `left` | Labor rights, BLM, anti-corporate, anti-colonial, climate/ESG activism | Unionization, BLM, climate activism |
| `right` | Anti-woke, anti-LGBTQ, pro-police/anti-BLM, Christian-right moralism, anti-immigration | Target Pride backlash, anti-woke campaigns |
| `religious` | Explicitly religious doctrine or religious identity frames | Religious objections, faith-based boycotts |
| `nationalist` | National-interest or ethnic-national identity frames | "Buy local", nationalist boycotts |
| `non_political` | Pure product/quality/operations gripes | Food poisoning, poor service, product defects |
| `unclear` | Genuinely cannot determine ideology | Ambiguous or unclear |

**Note:** Some boycotts may overlap categories (e.g., religious + right, nationalist + geopolitics). Choose the primary driver.

### 4. trigger_type (Required)

**Structural cause category**

| Category | Description | Examples |
|----------|-------------|----------|
| `labour_conditions` | Worker-related issues | Wages, working conditions, unionization |
| `product_quality_safety` | Product defects, safety issues | Food poisoning, product recalls |
| `geopolitics` | International relations, conflicts | Palestine, Xinjiang, Russia/Ukraine |
| `identity_culture_war` | LGBTQ, BLM, gender, culture war issues | Pride campaigns, BLM, trans issues |
| `religion` | Religious doctrine or sensibilities | Religious objections, blasphemy |
| `corporate_misconduct` | Fraud, corruption, executive scandal | Corporate scandals, executive misconduct |
| `environment_climate` | Environmental or climate concerns | Climate activism, environmental issues |
| `other` | Other triggers | Miscellaneous or unclear |

### 5. notes (Optional)

Free-text notes about the boycott, unusual features, or coding decisions.

## Coding Workflow

1. **Open** `data/processed/boycott_text_coding_template.csv` in Excel/Numbers
2. **Read** the `full_text`, `title`, and `snippet` columns
3. **Code** each row:
   - `theme_primary`: Main theme (required)
   - `theme_secondary`: Secondary theme (optional)
   - `ideology`: Political orientation (required)
   - `trigger_type`: Structural cause (required)
   - `notes`: Any additional notes (optional)
4. **Save** the CSV
5. **Run** `python scripts/aggregate_boycott_coding.py` to aggregate to event level

## Aggregation

The aggregation script will:
- Group samples by `(brand, week_start)` (event identifier)
- Compute mode (most frequent) for each coding column
- Compute mode_share (proportion of samples with mode value)
- Merge back to `boycott_events_all_brands.parquet`

**Output:** `data/processed/boycott_events_coded.parquet` with:
- All original event-level metrics (boycott_mentions, boycott_share, CAR, etc.)
- Coding aggregates: `theme_primary_mode`, `ideology_mode`, `trigger_type_mode`
- Mode shares: `theme_primary_mode_share`, etc.
- Sample counts: `n_samples`

## Research Questions

This coding scheme enables analysis of:

1. **Do different themes have different price impacts?**
   - Compare CAR for `labour` vs `geopolitics_palestine` vs `identity_culture_war`

2. **Do ideological boycotts behave differently?**
   - Compare `left` vs `right` vs `religious` vs `nationalist` boycotts

3. **Are "non-political" boycotts more impactful?**
   - Compare `non_political` (product quality) vs political boycotts

4. **Geographic patterns:**
   - Do certain themes cluster by `country_code` or `language`?

5. **News-backed vs social-only by theme:**
   - Are some themes more likely to be news-backed?

## Tips

- **Don't overthink:** Choose the most obvious primary theme
- **Use "other" liberally:** If unclear, use "other" rather than forcing a category
- **Code consistently:** Review previous similar samples for consistency
- **Batch code:** Code all samples for one event together to maintain consistency
- **Use notes:** Document unusual cases or edge cases in the `notes` column

## Example

| full_text | theme_primary | ideology | trigger_type | notes |
|-----------|---------------|----------|--------------|-------|
| "Boycott Starbucks for supporting Israel! #BDS" | `geopolitics_palestine` | `left` | `geopolitics` | BDS campaign |
| "Starbucks workers need a union! #UnionizeStarbucks" | `labour` | `left` | `labour_conditions` | Unionization |
| "Don't buy from Target - they support Pride month" | `lgbtq_gender` | `right` | `identity_culture_war` | Anti-Pride boycott |

