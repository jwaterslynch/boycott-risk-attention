# Methods Section: Classifier Validation

## Suggested Wording for Paper

### Classifier Description

We identified boycott-related social media mentions using a simple keyword-based classifier applied to the combined text fields of each post (title, body, snippet). A post was flagged as `is_boycott = 1` if it contained "boycott", "boycotting", "boycotted", boycott-related hashtags (e.g. `#BoycottStarbucks`), or explicit consumer-action phrases such as "don't buy [brand]" or "do not buy [brand]". We initially also included the term "ban", but a manual audit showed this pulled in regulatory and policy content (e.g. plastic-pod bans) that was not consumer boycott discourse, so "ban" was dropped in the final v2 classifier.

### Validation

To validate the classifier, we drew a stratified random sample of 100 posts from `silver.brandwatch_mentions` (50 flagged as boycott, 50 flagged as non-boycott) and hand-labelled them using a coding guide that defined boycott discourse as explicit calls to boycott, endorsements of ongoing boycotts, mobilisation around boycotts, or extended argumentation about whether/why to boycott a named brand. Of the 86 posts with clear human labels, the v2 classifier showed no discrepancies (36/36 boycott posts and 50/50 non-boycott posts correctly classified), indicating high precision and recall for the construct of "boycott discourse" as operationalised here.

### Results Section (One Line)

In our 100-post audit (86 clearly labelable), the text-based boycott classifier showed no misclassifications relative to human labels, suggesting that the v2 keyword rules accurately capture boycott discourse in this corpus.

## Key Points

1. **Transparent description** of how the flag is computed
2. **Clearly bounded validation** (sample size, procedure)
3. **Defensible claim** (high precision/recall; zero observed errors in audit)
4. **No over-claiming** (doesn't claim mathematical perfection, just good performance on validation sample)

## Conceptual Framework

The classifier captures **"boycott discourse"** or **"boycott vocabulary prevalence"** rather than confirmed individual boycott behavior. This includes:
- Direct boycott calls
- Boycott mobilization
- Boycott theory/discourse
- Meta-discussion about boycott phenomena

This framing is appropriate for measuring weeks where boycott rhetoric is **salient** around the brand.

