# Starbucks Gaza/IDF Boycott Analysis

## Key Findings

### Overall Boycott Rates
- **Global**: 4.22% boycott rate (21,555 boycott mentions out of 511,345 total)
- **MENA**: 10.22% boycott rate (84 boycott mentions out of 822 total)
- **MENA boycott rate is 2.4x higher than global average**

### Post-October 2023 (Gaza Escalation)
- **10 weeks analyzed** (Oct 7, 2023 onwards)
- **Global boycott mentions**: 11,193 (52% of all-time boycott mentions occurred in this period)
- **MENA boycott mentions**: 68 (81% of all-time MENA boycott mentions)
- **MENA boycott rate**: 55.28% (vs 10.22% overall)

### Top Boycott Episodes

#### Global Top Week: October 30, 2023
- **5,787 boycott mentions** (83% of all mentions that week)
- This is the single largest boycott spike in the dataset
- Coincides with peak Gaza conflict escalation

#### MENA Top Week: October 30, 2023
- **38 boycott mentions out of 42 total** (90.48% boycott rate)
- Nearly all MENA Starbucks mentions that week were boycott-related

### Temporal Pattern
The data shows a clear shift:
- **Pre-October 2023**: Scattered boycott activity, mostly US culture-war related
- **Post-October 2023**: Massive, sustained boycott wave, heavily concentrated in MENA region

## Interpretation

1. **Geographic Concentration**: MENA region shows dramatically higher boycott intensity, suggesting region-specific boycott campaigns (likely Gaza/Palestine-related)

2. **Temporal Clustering**: The October 2023 spike is unprecedented and aligns with:
   - October 7, 2023 Gaza escalation
   - BDS (Boycott, Divestment, Sanctions) campaign targeting Starbucks
   - Viral social media campaigns claiming Starbucks supports IDF

3. **Volume vs. Intensity**: 
   - Global: High volume (5,787 mentions) but lower share (83%)
   - MENA: Lower volume (38 mentions) but extremely high share (90.48%)
   - This suggests MENA boycott is more concentrated/coordinated

## Next Steps for Paper

1. **Event Definition**: 
   - Define "Gaza boycott event" as weeks with:
     - ≥ 1000 global boycott mentions OR
     - ≥ 10 MENA boycott mentions with ≥ 50% MENA boycott rate
   - Primary event: Week of October 30, 2023

2. **RavenPack Linkage**:
   - Query RavenPack for Starbucks boycott/activism news events in Q4 2023
   - Check for novelty ≥ 80, relevance ≥ 80
   - See if news coverage preceded or followed social media spike

3. **Price Data**:
   - Pull Starbucks (SBUX) returns/volatility for:
     - Event window: [-5, +5] days around Oct 30, 2023
     - Control period: Pre-October 2023 baseline
   - Compare MENA-heavy boycott weeks vs. global-only weeks

4. **Comparative Cases**:
   - Deliveroo (Sept 2021 spike - labor-related)
   - Wendy's (various spikes - likely US politics)
   - These provide contrast to Gaza-related boycotts

## Questions for Jan

1. **Content Validation**: 
   - Can we get full-text samples of Starbucks boycott posts from Oct 2023?
   - Do they contain Gaza/Palestine/IDF language?

2. **Coverage**:
   - Is MENA coverage complete, or are there language/region filters?
   - Should we add Arabic-language queries?

3. **McDonald's**:
   - Can we get McDonald's Brandwatch export for 2023-2024?
   - Would provide second Gaza boycott case study

## Files Generated

- `data/processed/starbucks_boycott_global_vs_mena.parquet` - Full panel data
- `data/processed/starbucks_boycott_global_vs_mena.csv` - CSV version
- Run `python scripts/starbucks_mena_report.py` to regenerate

