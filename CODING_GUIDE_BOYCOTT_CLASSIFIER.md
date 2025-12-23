# Coding Guide: Boycott Classifier Human Labels

## Purpose

This guide provides decision rules for manually labeling posts in `boycott_classifier_samples.csv` for classifier audit.

## Decision Rule

### Mark as `boycott` if:

1. **Explicit boycott calls:**
   - "I will boycott Starbucks"
   - "Boycott Starbucks for Palestine"
   - "Not buying anymore Starbucks until..."

2. **Boycott endorsements:**
   - "I join them in boycotting Wendy's"
   - "my aunt boycotted starbucks long ago for political reasons"

3. **Boycott mobilization/discourse:**
   - "Boycott fatigue you bitches are WEAK..."
   - Long-form explainers about boycott strategy
   - Meta-discussion about boycott phenomena

4. **Organized boycott campaigns:**
   - BDS lists naming the brand
   - Fair Food Program campaigns
   - Hashtags like `#BoycottStarbucks`, `#BoycottEthiopianCoffee`

5. **Boycott sustainability/discussion:**
   - "The boycott is still going on..."
   - "Keep in mind that Publix and Wendy's refuse to join..."

### Mark as `non_boycott` if:

1. **Regulatory/policy content:**
   - "governments are taking an initiative to ban the use of single-use plastic pods"
   - Generic policy discussions about bans/regulations

2. **Spam/marketplace posts:**
   - Product listings (e.g., "Wendys - $4" in account marketplace)
   - Hacked-account/service listings

3. **Generic criticism without boycott language:**
   - Wage/inequality arguments
   - Union content without boycott calls
   - Corporate greed/CEO pay discussions
   - General labor conditions criticism

4. **Positive news without boycott framing:**
   - "Starbucks workers vote to unionize" (good news, no boycott call)

5. **Jokes/memes:**
   - "I'm boycotting homework"
   - Generic jokes about brands

### Mark as `unclear` if:

- "Boycott" appears but brand is incidental
- Ambiguous context where you genuinely can't tell
- Edge cases that don't fit clearly into boycott/non-boycott

**Note:** In practice, `unclear` should be rare. Most posts are clearly one or the other.

## Examples from Audit

### Clear True Positives (boycott)

**Example 1: Direct boycott call**
- Text: "I hope you caffeine addicts are boycotting starbucks. It's not worth it on any aspect. Support your local coffee shops..."
- Rationale: Explicit call to boycott Starbucks
- Label: `boycott`

**Example 2: Campaign endorsement**
- Text: "They also shamed just about every fast food chain to source their tomatoes from Fair Food sources, and won them all over except Wendy's. Thus, I join them in boycotting Wendy's."
- Rationale: Explicit endorsement of Fair Food boycott campaign targeting Wendy's
- Label: `boycott`

**Example 3: BDS/Gaza campaign**
- Text: "#Starbucks market value has declined by $10.98 billion due to the ongoing boycott linked to the Israeli Occupation's actions in Gaza. If you believe in justice & human rights, consider boycotting their products..."
- Rationale: Discussion of ongoing boycott campaign with explicit call to action
- Label: `boycott`

**Example 4: Union boycott**
- Text: "Not buying anymore Starbucks until partners have their union! #BoycottStarbucks"
- Rationale: Explicit boycott call tied to unionization
- Label: `boycott`

**Example 5: Boycott mobilization**
- Text: "'Boycott fatigue' you bitches are WEAK... you can't go w/o a Starbucks or McDonald's..."
- Rationale: Normative pressure to maintain boycott (shaming for failing to boycott)
- Label: `boycott`

### Clear False Positives (non_boycott)

**Example 1: Regulatory ban**
- Title: "What are the Key Opportunities in Coffee Pods Market?"
- Content: "governments are taking an initiative to ban the use of single-use plastic pods"
- Rationale: Policy/regulation about plastics, not consumer boycott
- Label: `non_boycott`

**Example 2: Spam/marketplace**
- URL: Reddit marketplace listing
- Content: "Wendys - $4" in rewards/credit card list
- Rationale: Hacked-account/service listing, nothing to do with boycott
- Label: `non_boycott`

**Example 3: Positive union news**
- Text: "Starbucks workers vote to unionize in Buffalo, New York..."
- Rationale: Positive news about unionization, no boycott call or boycott framing
- Label: `non_boycott`

### Correctly Excluded (non_boycott)

**Example 1: Wage criticism**
- Text: Discussion of minimum wage, Starbucks wages, inequality
- Rationale: Criticism of wages/labor conditions but no boycott language
- Label: `non_boycott`

**Example 2: Union content without boycott**
- Text: Discussion of unionization, labor conditions, but no boycott call
- Rationale: Labor discourse but not boycott discourse
- Label: `non_boycott`

**Example 3: Corporate criticism**
- Text: CEO pay ratios, corporate greed discussions
- Rationale: Criticism but not boycott framing
- Label: `non_boycott`

## Borderline Cases

### Case 1: Meta-discussion about boycott phenomena

**Example:**
- Text: Long Tumblr/AO3 post about "WAR ON CHRISTMAS" using Starbucks red-cup boycott as example

**Rationale:**
- Not a direct boycott call
- But references boycott phenomenon around the brand
- For measuring "boycott salience", this counts as boycott discourse

**Label:** `boycott`

### Case 2: Boycott theory/strategy

**Example:**
- Text: Long explainer comparing Montgomery bus boycott to current Starbucks/McDonald's boycotts, discussing "how to do a long-run boycott"

**Rationale:**
- Not "I will boycott" but clearly about boycott strategy
- Anchored on Starbucks/McDonald's as examples
- Part of boycott discourse ecosystem

**Label:** `boycott`

### Case 3: Brand-adjacent products

**Example:**
- Text: "Boycott Nestlé" or "Starbucks Coffee at Home" in boycott context

**Rationale:**
- If closely branded (Starbucks Coffee at Home) → `boycott`
- If parent company (Nestlé) but Starbucks is named → `boycott`
- If completely unrelated brand → `non_boycott`

**Label:** Context-dependent, but usually `boycott` if brand is named

## Key Principles

1. **Focus on boycott vocabulary, not just criticism**
   - Criticism of wages ≠ boycott
   - "Stop buying" or "boycott" = boycott

2. **Boycott discourse is broader than individual actions**
   - Includes mobilization, theory, meta-discussion
   - Not just "I personally will boycott"

3. **Regulatory/policy "ban" ≠ consumer boycott**
   - "Government bans X" = `non_boycott`
   - "Boycott X" = `boycott`

4. **Spam/noise should be excluded**
   - Marketplace listings, hacked accounts = `non_boycott`

5. **When in doubt, ask:**
   - Is this about a consumer boycott of the brand?
   - Does it use boycott vocabulary or call for not buying?
   - If yes → `boycott`
   - If no → `non_boycott`

## Quality Checks

After labeling, check:
- Are boycott-labeled posts actually about boycotts?
- Are non-boycott posts correctly excluded?
- Are there systematic patterns in false positives/negatives?

## Next Steps

1. Label all 100 samples using this guide
2. Run `python scripts/analyze_classifier_accuracy.py`
3. Review precision/recall metrics
4. Identify patterns for further refinement

