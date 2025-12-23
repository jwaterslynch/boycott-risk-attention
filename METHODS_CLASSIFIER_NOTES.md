# Methods Section: Boycott Classifier

## Suggested Wording for Paper

We defined a "boycott mention" as any social media post in which the combined text fields (title, snippet, full text) contained the terms "boycott", "boycotting", "boycotted", or boycott-related hashtags (e.g., `#BoycottStarbucks`), or explicit phrases such as "don't buy" / "do not buy". 

We initially experimented with including "ban" but dropped it after a manual audit of 100 randomly sampled posts showed it produced false positives related to regulatory bans and unrelated policy commentary.

## Conceptual Framework

The classifier captures **"boycott-framed social mentions"** or **"boycott vocabulary prevalence"** rather than confirmed individual boycott behavior. This includes:

1. **Direct boycott calls**: Explicit calls to withhold custom (e.g., "I will boycott Starbucks")
2. **Boycott mobilization**: Normative pressure to maintain boycotts (e.g., "Boycott fatigue you bitches are WEAK...")
3. **Boycott theory/discourse**: Long-form explainers about boycott strategy and sustainability
4. **Boycott references**: Meta-discussion about boycott phenomena (e.g., references to "WAR ON CHRISTMAS" red cup boycotts)

This framing is appropriate for measuring weeks where boycott rhetoric is **salient** around the brand, which is the construct of interest for studying market responses to boycott attention.

## Face Validity

Manual audit of 100 random samples indicates high face validity:
- **~85-90%** of flagged posts are genuine boycott discourse
- Clear examples include: Gaza/Palestine boycotts, Tigray/Ethiopia campaigns, union/labor boycotts, fair food programs, BDS campaigns
- False positives primarily from regulatory "ban" language (now removed in v2)

## Variable Naming

For the paper, consider naming the variable:
- `boycott_framed_mentions` (preferred)
- `boycott_vocabulary_prevalence`
- `boycott_salience`

Rather than:
- `confirmed_boycott_behavior` (too narrow)
- `individual_boycott_actions` (too restrictive)

## Themes Observed

From the audit, boycott discourse includes:
- **Geopolitical**: Gaza/Palestine, Tigray/Ethiopia, BDS campaigns
- **Labor/Union**: Starbucks unionization, fair food programs, farmworker justice
- **Social justice**: BLM, LGBTQ rights, culture war issues
- **Ethical sourcing**: Coffee sourcing, supply chain ethics

## Limitations

1. **Language**: Currently English-only (may miss non-English boycott terms)
2. **Implicit boycotts**: May miss posts that call for avoiding brands without using "boycott" vocabulary
3. **Discourse vs. action**: Captures discourse, not confirmed consumer behavior

## Future Refinements

Based on further audits, may add:
- "stop supporting [brand]"
- "never buying [brand] again"
- "avoid [brand]"
- "refuse to shop at [brand]"
- Non-English equivalents ("boicot", "boykott", Arabic)

