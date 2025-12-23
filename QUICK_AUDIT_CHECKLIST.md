# Quick Audit Checklist

## What You Asked For

### From Your Message:
1. **Show join keys for Wendy's** - brand_id/brand_name → ticker/permid → return series
2. **Wendy's event audit block** - event_date, CAR window, daily abnormal returns, which days drive CAR
3. **Top 10 most negative CAR events** - with confound flags (earnings/guidance in window)
4. **Distribution analysis** - medians, quantiles, winsorizing (not just means)

## What I've Built

### Scripts Created:
1. **`scripts/audit_event_study_plumbing.py`** - Comprehensive event study audit
2. **`scripts/stress_test_findings.py`** - Classifier validation and data quality checks

### Documents Created:
1. **`AUDIT_FINDINGS_SUMMARY.md`** - Summary of issues and next steps
2. **`STRESS_TEST_GUIDE.md`** - Guide to interpreting stress test results
3. **`REFRAMING_OPPORTUNITY.md`** - Theoretical reframing discussion

## Running the Audits

### 1. Event Study Plumbing Audit
```bash
cd "/Volumes/Jules Hardrive/active_projects/boycott-risk-attention"
python scripts/audit_event_study_plumbing.py
```

**This will show:**
- ✅ Join keys for Wendy's (brand → ticker → returns)
- ✅ Wendy's event audit block (daily returns in window, which days drive CAR)
- ✅ Top 10 most negative events with confound flags
- ✅ Distribution analysis (medians, quantiles, winsorized means)

### 2. Stress Test (Classifier & Data Quality)
```bash
python scripts/stress_test_findings.py
```

**This will:**
- Sample raw posts from outlier events
- Check Wendy's RavenPack events for confounds
- Test classifier recall (false negatives)
- Analyze temporal sequence (social vs. news)
- Check geographic coding reliability
- Analyze what those 52 RavenPack events are actually about

## Key Questions to Answer

### Data QA:
1. **Is Wendy's -22.3% a data bug?** (External verification says Wendy's went UP on June 14)
2. **Are join keys correct?** (Brand → Ticker → Returns)
3. **Is CAR calculation correct?** (Daily returns sum, not compounding)
4. **Are top negatives confounded?** (Earnings/guidance in window)

### Distribution:
1. **Is mean misleading?** (Median is positive, mean is negative - highly skewed)
2. **Do winsorized means change the story?** (Trim top/bottom 5%)
3. **Are effects driven by 2-3 outliers?** (Wendy's, Chipotle events)

### Theory:
1. **Is Starbucks/Gaza +8.1% real?** (After confound screening)
2. **Which "gateway" mechanism?** (Attention, credibility, or coordination)
3. **Should H2 avoid "negative" commitment?** (Sign depends on materiality)

## Expected Findings

### If Wendy's is a Data Bug:
- Fix join keys or CAR calculation
- Recalculate: News-backed mean likely becomes positive or near-zero
- Story flips: "Markets dismiss boycott risk" instead of "news-backed is negative"

### If Top Negatives are Confounded:
- Create exclusion rules (drop events with earnings in window)
- Recalculate after exclusions
- May eliminate most/all negative effects

### If Distribution is Skewed:
- Use medians/quantiles instead of means
- Winsorize outliers
- Run quantile regression
- "News-backed is negative" story may disappear

### If Starbucks/Gaza is Real (After Confounds):
- Strong evidence for "markets are skeptical" story
- Supports geographic misalignment pricing
- Much more interesting paper than "boundary conditions"

## Next Steps After Audits

1. **Fix data QA issues** (if any found)
2. **Recalculate all statistics** (after fixes/exclusions)
3. **Rewrite H2** (avoid "negative" commitment, specify materiality conditions)
4. **Specify gateway mechanism** (attention, credibility, or coordination)
5. **Build "markets price materiality" story** (if Starbucks/Gaza holds)

## Critical Insight

**Don't rewrite theory until plumbing is verified.**

If Wendy's -22.3% is a data bug and top negatives are confounded:
- The entire "news-backed is negative" story may be an artifact
- Starbucks/Gaza +8.1% might be the real signal
- "Markets are skeptical" reframing is much stronger

But we need to verify the plumbing first.

