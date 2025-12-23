# Analysis Plan: Boycott Risk and Attention

## Overview

This document outlines the analysis plan for the boycott-risk-attention project, including theme coding, CAR tests, and next steps.

## Current Status

### ✅ Completed

1. **Data Integration**
   - Brandwatch: Social boycott mentions and sentiment (107 events)
   - RavenPack: News coverage and events (16,456 events)
   - Refinitiv: Stock prices and returns (4 brands, 6,283 trading days)

2. **Event Detection**
   - 107 boycott events identified using 90th percentile thresholds
   - 62 news-backed (58%), 45 social-only (42%)

3. **Event Study**
   - 88 events with complete price data
   - CAR computed for [-5, +5] trading day windows
   - Initial findings: News-backed mean CAR = -0.19%, Social-only = +0.66%

4. **Text Sampling**
   - 2,934 text samples extracted across 80 events
   - Coding template created with theme, ideology, trigger_type columns

### 🚧 In Progress

1. **Qualitative Coding**
   - Manual coding of `boycott_text_coding_template.csv`
   - Categories: theme_primary, ideology, trigger_type
   - Target: Code all 2,934 samples (or representative subset)

2. **Theme Analysis**
   - Aggregate coded samples to event level
   - Compute theme/ideology distributions
   - Cross-tabs by brand

### ⏳ Next Steps

1. **Statistical Analysis**
   - Compare CAR by theme (labour vs geopolitics vs culture war)
   - Compare CAR by ideology (left vs right vs religious)
   - Regression: CAR on boycott intensity + theme + ideology + controls

2. **Robustness Checks**
   - CAR with ±3 day window (vs ±5)
   - CAR with simple returns (vs log)
   - Exclude events with <10 boycott mentions
   - Market-adjusted returns (if market data available)

3. **Case Studies**
   - Deep dive into Starbucks Gaza boycott (largest event, positive CAR)
   - Wendy's June 2021 event (most negative CAR: -22.3%)
   - Compare news-backed vs social-only patterns

## Theme Coding Scheme

### Theme Categories

- **labour**: Wages, working conditions, unionization
- **food_safety_health**: E. coli, contamination, health concerns
- **lgbtq_gender**: Pride campaigns, trans issues, gender
- **race_blm**: BLM, police brutality, racism
- **geopolitics_palestine**: Palestine/Gaza, Israel, BDS
- **geopolitics_other**: Xinjiang, Russia/Ukraine, China
- **religion_morality**: Religious objections, blasphemy
- **nationalism_identity**: Nationalist boycotts, "buy local"
- **corporate_ethics_governance**: Corruption, fraud, executive misconduct
- **other**: Unclear or miscellaneous

### Ideology Categories

- **left**: Labor rights, BLM, anti-corporate, climate activism
- **right**: Anti-woke, anti-LGBTQ, Christian-right moralism
- **religious**: Explicitly religious doctrine/identity
- **nationalist**: National-interest or ethnic-national frames
- **non_political**: Pure product/quality/operations gripes
- **unclear**: Cannot determine

### Trigger Types

- **labour_conditions**: Worker-related issues
- **product_quality_safety**: Product defects, safety
- **geopolitics**: International relations, conflicts
- **identity_culture_war**: LGBTQ, BLM, gender, culture war
- **religion**: Religious doctrine/sensibilities
- **corporate_misconduct**: Fraud, corruption, scandals
- **environment_climate**: Environmental/climate concerns
- **other**: Miscellaneous

## Research Questions

### 1. Do different themes have different price impacts?

**Hypothesis:** Geopolitical and culture-war boycotts may have different impacts than labor or product-quality boycotts.

**Analysis:**
- Compare mean CAR by `theme_primary_mode`
- Regression: `CAR ~ theme_primary + controls`
- Test: Are some themes systematically more/less impactful?

### 2. Do ideological boycotts behave differently?

**Hypothesis:** Left-coded boycotts (labor, BLM) may have different patterns than right-coded (anti-woke, religious).

**Analysis:**
- Compare mean CAR by `ideology_mode`
- Cross-tab: ideology × theme
- Test: Do left vs right boycotts have different news-backing rates?

### 3. Are "non-political" boycotts more impactful?

**Hypothesis:** Product-quality boycotts (non_political) may have more predictable negative price impacts.

**Analysis:**
- Compare `non_political` vs political boycotts
- Test: Do non-political boycotts have more negative CAR?

### 4. News-backed vs social-only by theme

**Hypothesis:** Some themes (geopolitics, labor) may be more likely to be news-backed.

**Analysis:**
- Cross-tab: theme × news_backed
- Test: Which themes have highest news-backing rates?

### 5. Geographic patterns

**Hypothesis:** Certain themes may cluster by country/language.

**Analysis:**
- Cross-tab: theme × country_code
- Cross-tab: theme × language
- Test: Do MENA countries have more geopolitics_palestine events?

## Statistical Tests

### Planned Regressions

**Model 1: CAR on Boycott Intensity**
```
CAR_i = α + β₁ boycott_mentions_i + β₂ boycott_share_i + ε_i
```

**Model 2: CAR on News-Backed**
```
CAR_i = α + β₁ news_backed_i + β₂ boycott_mentions_i + ε_i
```

**Model 3: CAR on Theme**
```
CAR_i = α + β₁ theme_labour_i + β₂ theme_geopolitics_i + ... + ε_i
```

**Model 4: CAR on Ideology**
```
CAR_i = α + β₁ ideology_left_i + β₂ ideology_right_i + ... + ε_i
```

**Model 5: Full Model**
```
CAR_i = α + β₁ boycott_mentions_i + β₂ news_backed_i + 
        γ theme_i + δ ideology_i + ζ brand_i + η year_i + ε_i
```

## Robustness Checks

1. **Event Window:** ±3 days vs ±5 days
2. **Returns:** Log returns vs simple returns
3. **Sample:** Exclude events with <10 boycott mentions
4. **Market Adjustment:** CAR vs market-adjusted CAR (if market data available)
5. **Outliers:** Exclude extreme CAR values (>±20%)

## Timeline

### Phase 1: Coding (Current)
- [ ] Code all 2,934 text samples (or representative subset)
- [ ] Aggregate to event level
- [ ] Generate theme/ideology summaries

### Phase 2: Analysis (Next)
- [ ] Run theme/ideology analysis scripts
- [ ] Generate visualizations
- [ ] Build event vignettes
- [ ] Run robustness checks

### Phase 3: Statistical Tests (After Coding)
- [ ] Run regressions
- [ ] Test hypotheses
- [ ] Document findings

### Phase 4: Paper Development
- [ ] Write methodology section
- [ ] Create results tables
- [ ] Generate figures
- [ ] Write discussion

## Files and Scripts

### Analysis Scripts
- `scripts/analyze_boycott_themes.py` - Theme/ideology summaries
- `scripts/plot_boycott_themes.py` - Visualizations
- `scripts/explore_top_boycotts.py` - Top events explorer
- `scripts/build_event_vignettes.py` - Qualitative vignettes
- `scripts/robustness_checks.py` - Robustness tests

### Data Files
- `boycott_text_coding_template.csv` - Samples ready for coding
- `boycott_events_coded.parquet` - Events with coding aggregates
- `car.parquet` - CAR results
- `robustness_results.csv` - Robustness check results

### Output Files
- `boycott_theme_summary.csv` - Theme statistics
- `boycott_ideology_summary.csv` - Ideology statistics
- `top_boycotts_overview.csv` - Top events by various metrics
- `EVENT_VIGNETTES.md` - Qualitative case studies

## Next Actions

1. **Complete coding** of text samples (or code representative subset)
2. **Run aggregation** script to create `boycott_events_coded.parquet`
3. **Run analysis scripts** to generate summaries and visualizations
4. **Review vignettes** to understand key cases
5. **Run robustness checks** to verify findings
6. **Begin statistical analysis** with regressions

