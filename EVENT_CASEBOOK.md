# Event Casebook: Top Boycott Events

## Overview

This document provides a casebook of top boycott events, including exemplar text samples and key characteristics. Generated from coded boycott events.

## How to Use This Casebook

1. **Read through events** to understand what each boycott is about
2. **Compare themes** across different events
3. **Identify patterns** in text, sentiment, and outcomes
4. **Use for paper** as qualitative evidence and case studies

## Generating the Casebook

Run:
```bash
python scripts/build_event_vignettes.py
```

This will generate `EVENT_VIGNETTES.md` with detailed vignettes for each coded event.

## Top Events by Category

### By Boycott Intensity

**Largest Events (by mentions):**
- See `data/processed/top_boycotts_overview.csv` for full rankings

**Key Cases:**
- **Starbucks (2023-10-30):** 5,787 mentions, 83% share, news-backed, CAR = +8.1%
  - Theme: geopolitics_palestine
  - Largest boycott event, but positive CAR

### By Price Impact

**Most Negative CAR:**
- **Wendy's (2021-06-14):** CAR = -22.3%, news-backed, 70 mentions
  - Theme: [to be coded]
  - Most negative price impact

**Most Positive CAR:**
- **Chipotle (2020-05-18):** CAR = +12.7%, news-backed, 2 mentions
  - Theme: [to be coded]
  - Positive despite boycott

### By News Coverage

**Most News-Backed:**
- **Starbucks (2020-06-08):** 45 RP events, 1,390 mentions
  - Theme: [to be coded]
  - High news coverage

**Social-Only (No News):**
- **Wendy's (2020-10-05):** 1,022 mentions, 54% share, 0 RP events
  - Theme: [to be coded]
  - Large social-only boycott

## Event Characteristics

### By Theme

**Labour Events:**
- Deliveroo rider strikes
- Starbucks unionization
- Wendy's farm labor

**Geopolitics Events:**
- Starbucks Gaza boycott
- H&M Xinjiang (if added)
- Russia/Ukraine boycotts

**Culture War Events:**
- Target Pride backlash
- Bud Light Dylan Mulvaney (if added)
- Anti-woke campaigns

### By Ideology

**Left-Coded:**
- Labor rights
- BLM
- Climate activism

**Right-Coded:**
- Anti-woke
- Anti-LGBTQ
- Christian-right moralism

**Religious:**
- Religious objections
- Blasphemy concerns

**Nationalist:**
- "Buy local" campaigns
- Nationalist boycotts

## Exemplar Text Samples

Each event vignette includes:
- Top 5 text samples from that event
- Theme, ideology, trigger classification
- Intensity metrics (mentions, share, sentiment)
- Price impact (CAR)
- News-backing status

## Patterns to Look For

1. **Theme-CAR Relationship:**
   - Do certain themes have consistent CAR patterns?
   - Are geopolitical boycotts more/less impactful?

2. **Ideology-CAR Relationship:**
   - Do left vs right boycotts behave differently?
   - Are non-political boycotts more predictable?

3. **News-Backing Patterns:**
   - Which themes are most likely to be news-backed?
   - Do news-backed events have different CAR?

4. **Brand-Specific Patterns:**
   - Does Starbucks behave differently from Wendy's?
   - Are there brand-specific boycott themes?

## Using This for Analysis

1. **Qualitative Evidence:**
   - Use text samples to illustrate themes
   - Show what boycotts actually look like

2. **Case Studies:**
   - Deep dive into specific events
   - Compare similar events across brands

3. **Pattern Recognition:**
   - Identify common themes
   - Spot unusual cases

4. **Paper Writing:**
   - Use vignettes as examples
   - Quote text samples (with attribution)

## Next Steps

1. **Code all samples** to populate theme/ideology
2. **Generate vignettes** using `build_event_vignettes.py`
3. **Review vignettes** to identify key cases
4. **Write case studies** for paper
5. **Use for analysis** to understand patterns

