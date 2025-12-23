# Methods Appendix: Coding Rationale for Boycott Classifier

## Overview

This appendix provides detailed coding rationale for borderline cases in the boycott classifier audit, suitable for inclusion in a Methods section or supplementary materials.

## Conceptual Framework

We define "boycott discourse" as social media content that:
1. Uses explicit boycott vocabulary ("boycott", "boycotting", "don't buy", etc.)
2. Calls for, endorses, or discusses consumer boycotts of the focal brand
3. Includes mobilization, theory, or meta-discussion about boycott phenomena

This is broader than "confirmed individual boycott behavior" but appropriate for measuring weeks where boycott rhetoric is salient around the brand.

## Borderline Cases: Coding Rationale

### Case 1: Meta-Discussion About Boycott Phenomena

**Example:**
> Long Tumblr/AO3 post discussing "WAR ON CHRISTMAS" and using the Starbucks red-cup boycott as a canonical example of right-wing outrage.

**Coding Decision:** `boycott`

**Rationale:**
- Not a direct call to boycott Starbucks
- But explicitly references and discusses the boycott phenomenon around Starbucks
- For measuring "boycott salience" (our construct of interest), this counts as boycott discourse
- The brand is framed in boycott vocabulary context, even if the post is meta-commentary

**General Rule:** If the post references a boycott phenomenon involving the brand, even if not calling for boycott, it contributes to boycott salience and is coded as `boycott`.

---

### Case 2: Boycott Theory and Strategy

**Example:**
> Long-form explainer comparing the Montgomery bus boycott to current Starbucks/McDonald's boycotts, discussing "how to do a long-run boycott," sustainability, organizing, mutual aid, and "replace rather than just remove."

**Coding Decision:** `boycott`

**Rationale:**
- Not "I, author, will boycott Starbucks"
- But clearly about boycott strategy and theory
- Anchored on Starbucks/McDonald's as concrete examples
- Part of the boycott discourse ecosystem around these brands
- Contributes to boycott salience even if not a direct call

**General Rule:** Theoretical or strategic discussion of boycotts that uses the focal brand as an example counts as boycott discourse.

---

### Case 3: Boycott Mobilization and Shaming

**Example:**
> "'Boycott fatigue' you bitches are WEAK... you can't go w/o a Starbucks or McDonald's..." (retweeted many times)

**Coding Decision:** `boycott`

**Rationale:**
- Not a direct boycott call
- But normative pressure to maintain boycott
- Shaming people for failing to boycott
- Clearly about "the Starbucks/McDonald's boycott" as an ongoing phenomenon
- Contributes to boycott salience through mobilization

**General Rule:** Posts that pressure others to maintain or join boycotts, even if not direct calls, count as boycott discourse.

---

### Case 4: Brand-Adjacent Products

**Example:**
> Discussion of "Starbucks Coffee at Home" or parent company (Nestlé) in boycott context

**Coding Decision:** `boycott` (if brand is named)

**Rationale:**
- Closely branded products (Starbucks Coffee at Home) are extensions of the brand
- If the focal brand is explicitly named in boycott context, it counts
- Parent company mentions are more ambiguous but usually count if focal brand is named

**General Rule:** If the focal brand is explicitly named in boycott context, even if discussing related products, code as `boycott`.

---

### Case 5: Regulatory/Policy "Ban" vs. Consumer Boycott

**Example:**
> "governments are taking an initiative to ban the use of single-use plastic pods. This will directly result in a huge rise in demand for hard coffee pods..."

**Coding Decision:** `non_boycott`

**Rationale:**
- Regulatory ban, not consumer boycott
- Brand mentioned as market actor, not boycott target
- No boycott vocabulary or consumer action language
- This is why we removed "ban" from the classifier lexicon

**General Rule:** Regulatory/policy bans are not consumer boycotts and should be excluded.

---

### Case 6: Spam/Marketplace Posts

**Example:**
> Reddit marketplace listing: "Wendys - $4" in rewards/credit card list

**Coding Decision:** `non_boycott`

**Rationale:**
- Hacked-account/service listing
- Brand name appears but no boycott context
- Pure noise/spam
- Should be excluded

**General Rule:** Spam/marketplace posts where brand appears incidentally should be excluded.

---

### Case 7: Positive Union News Without Boycott Framing

**Example:**
> "Starbucks workers vote to unionize in Buffalo, New York..." (positive news summary)

**Coding Decision:** `non_boycott`

**Rationale:**
- Positive news about unionization
- No boycott call or boycott framing
- Just reporting union wins
- Criticism or labor discourse ≠ boycott discourse

**General Rule:** Labor/union content without boycott language should be excluded.

---

### Case 8: Generic Criticism Without Boycott Language

**Example:**
> Discussion of minimum wage, Starbucks wages, inequality, CEO pay ratios

**Coding Decision:** `non_boycott`

**Rationale:**
- Criticism of wages/labor conditions but no boycott language
- No call to "not buy" or "boycott"
- General corporate criticism ≠ boycott discourse

**General Rule:** Criticism without boycott vocabulary should be excluded.

---

## Summary of Coding Principles

1. **Boycott vocabulary is key:** Posts must use explicit boycott language or call for not buying
2. **Discourse is broader than action:** Includes mobilization, theory, meta-discussion
3. **Regulatory ≠ consumer:** Policy bans are not consumer boycotts
4. **Spam is noise:** Marketplace/spam posts should be excluded
5. **Criticism ≠ boycott:** Generic criticism without boycott language should be excluded

## Inter-Coder Reliability

For future work, consider:
- Multiple coders labeling the same sample
- Computing inter-coder agreement (Cohen's kappa)
- Resolving disagreements through discussion
- Documenting edge cases and decisions

## Use in Methods Section

This rationale can be included in Methods as:

> "We manually audited 100 randomly sampled posts to validate the classifier. Posts were coded as 'boycott' if they explicitly called for, endorsed, or discussed consumer boycotts of the focal brand, including mobilization and meta-discussion about boycott phenomena. Posts were coded as 'non-boycott' if they contained generic criticism, regulatory/policy content, or spam without boycott vocabulary. Inter-coder reliability was [X] (Cohen's kappa). See Appendix [X] for detailed coding rationale for borderline cases."

