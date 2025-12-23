# Event Study Plumbing Audit: Findings Summary

## Critical Issue: Wendy's -22.3% CAR

**External Verification:**
- Wendy's stock did NOT drop ~22% on June 14, 2021
- Historical data shows Wendy's closed **UP** on June 14, 2021 (+1.08%)
- Around that period, Wendy's had a meme-stock spike and reversal:
  - June 8: +25.85%
  - June 9: -12.68%

**This suggests one of these failure modes:**

1. **Event date/window mismatch**
   - CAR window might be anchored on June 14 but spanning days where the big reversal happened
   - [-5,+5] window picks up June 8/9 whipsaw
   - Abnormal return model doing something odd with volatility

2. **Brand→ticker mis-join**
   - Wrong return series attached to Wendy's boycott event
   - Wrong identifier, ADR confusion, or merge key issue

3. **CAR calculation bug**
   - Mixing percent vs decimal returns
   - Compounding incorrectly
   - Summing log returns but interpreting as arithmetic percent

4. **Not actually a boycott shock**
   - Meme-stock social spike labeled as boycott discourse
   - Price movement driven by speculative flows, not boycott

**Action Required:**
- Run `audit_event_study_plumbing.py` to identify which failure mode
- Fix data QA issue before proceeding
- If Wendy's is driving the negative mean, excluding it could flip the story

## Distribution Analysis (Not Just Means)

### Current Findings (from CAR_ANALYSIS_SUMMARY.md):
- **News-backed mean:** -0.19% (negative)
- **News-backed median:** +0.16% (positive!)
- **News-backed std:** 5.96% (high variance)

**This is a red flag:**
- Mean and median have opposite signs
- Distribution is highly skewed
- Mean is being dragged by extreme outliers (Wendy's -22.3%, Chipotle -12.5%, etc.)

### What We Need:
1. **Quantiles (10/25/75/90)** - not just mean/median
2. **Winsorized/trimmed means** - exclude top/bottom 5%
3. **Median/quantile regression** - robust to outliers
4. **Distribution shape** - skewness, kurtosis

**Hypothesis:** If we winsorize or use medians, the "news-backed is negative" story disappears.

## Top 10 Negatives Confound Check

**Critical Question:** Are the most negative CARs actually boycott-driven, or confounded?

**Need to check for:**
- Earnings announcements in [-2,+2] window
- Guidance updates
- M&A activity
- Major corporate announcements
- Macro shocks
- Meme-stock reversals (like Wendy's)

**If 6-8 of top 10 are confounded:**
- Need confound screen (RavenPack event categories, earnings calendar)
- Exclusion rules (drop events with earnings in window, or high-relevance "earnings"/"guidance"/"M&A" flags)
- Recalculate all statistics after exclusions

## Revised H2 (Avoid Committing to "Negative")

### Current H2 (Problematic):
> "News-backed boycotts have more negative CAR than social-only boycotts"

**Problem:** Assumes negative sign. Starbucks Gaza (+8.1%) contradicts this.

### Revised H2 (Directional):
> "News acknowledgement increases price-relevance (absolute CAR / variance), while sign depends on materiality conditions"

**Materiality conditions:**
- Geographic alignment (boycott in core revenue markets → negative)
- Revenue exposure (high exposure → negative)
- Operational spillovers (supply chain/labor disruption → negative)
- Geographic misalignment (boycott in non-core markets → positive/neutral)

### Alternative H2 (Mechanism):
> "News coverage provides information about boycott materiality. Markets react:
> - Negatively when news reveals operational impact or geographic alignment with core markets
> - Positively/neutrally when news reveals geographic misalignment or limited cashflow impact"

## "News as Gateway" - Which Gateway?

### Current Framing (Vague):
> "News acts as a gateway/amplifier"

**Need to specify:**

1. **Attention Gateway**
   - Investors literally didn't see social media chatter
   - News brings it to their attention
   - Test: Compare events with high social volume but no news vs. same volume with news

2. **Credibility/Verification Gateway**
   - Investors saw social but discounted it as noise
   - News provides credibility/verification
   - Test: Compare sentiment patterns in news vs. social for same events

3. **Coordination Gateway**
   - News triggers broader stakeholder responses (regulators, suppliers, etc.)
   - Not just investor attention, but systemic response
   - Test: Compare events with regulatory/operational news vs. pure discourse

**For Starbucks Gaza:**
- If news revealed geographic misalignment → credibility gateway (markets verified "won't hurt")
- If news triggered counter-mobilization → coordination gateway (buycott expectations)
- If news resolved uncertainty → attention gateway (markets priced "noise")

## Starbucks/Gaza as Mechanism Probe

**If positive CAR holds after confound screening, it's evidence for:**

1. **Markets discount expressive boycotts**
   - Boycott discourse is primarily expressive (signaling values)
   - Markets correctly infer limited cashflow impact

2. **Geographic misalignment pricing**
   - Boycott concentrated in MENA (limited Starbucks operations)
   - US/Europe markets (core revenue) unaffected
   - Markets price this misalignment positively

3. **Offsetting demand expectations**
   - Polarized attention can cut both ways
   - Counter-mobilization ("buycott") expectations
   - Some consumers increase purchases to signal support

4. **Uncertainty resolution**
   - Boycott narrative resolves uncertainty
   - Markets price relief (better than unknown risk)

**Test:** After confound screening, if Starbucks Gaza still shows +8.1%, this is strong evidence for "markets are skeptical" story.

## Next Steps

### Immediate (Data QA):
1. Run `audit_event_study_plumbing.py`
2. Identify Wendy's failure mode
3. Fix data issue
4. Recalculate all statistics

### Short-Term (Confound Screening):
1. Check top 10 negatives for earnings/guidance/M&A
2. Create exclusion rules
3. Recalculate after exclusions
4. Compare winsorized/trimmed means

### Medium-Term (Distribution Analysis):
1. Calculate quantiles (10/25/75/90)
2. Winsorize top/bottom 5%
3. Run median/quantile regression
4. Check distribution shape (skewness, kurtosis)

### Long-Term (Theory Refinement):
1. Rewrite H2 to avoid "negative" commitment
2. Specify which "gateway" mechanism
3. Treat Starbucks/Gaza as mechanism probe
4. Build "markets price materiality" story

## Key Insight

**Before rewriting theory around Starbucks/Gaza sign, confirm:**
- Event-study plumbing is correct (join keys, CAR calculation, window definition)
- Top negatives aren't confounded
- Distribution isn't just skewed by outliers

**If plumbing is correct and confounds are excluded:**
- Starbucks/Gaza positive result is a genuine mechanism probe
- Supports "markets are skeptical" reframing
- Much more interesting paper than "boundary conditions"

**If plumbing has issues:**
- Fix data QA first
- Then reassess theory
- Don't build on shaky foundations

