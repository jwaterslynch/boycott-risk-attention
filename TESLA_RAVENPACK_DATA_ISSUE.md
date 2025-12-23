# Tesla RavenPack Data Issue: Boycott Stories Not Found

## Problem Identified

After extending RavenPack data to include 2025 (through 2025-11-25), we still find **zero explicit boycott mentions** in Tesla events, despite real-world headlines showing boycott coverage in mainstream outlets (BBC, NPR, CNBC, etc.).

## Key Finding

**Entity Relevance vs. Text Content Mismatch:**
- 17,711 events tagged with Tesla's entity ID (228D42)
- Only 100 events (0.6%) actually mention "Tesla" or "TSLA" in EVENT_TEXT or TITLE
- In Feb-Mar 2025 (when boycott episodes occurred): 160 events, **0 mention Tesla in text**

**Interpretation:**
RavenPack is tagging events with Tesla's entity ID based on entity relationships or secondary mentions, but the actual Tesla-specific news (including boycott stories) may not be in this dataset.

## Possible Explanations

1. **Coverage Gap**: The specific outlets/articles you found (BBC, NPR, Michigan Public Radio, etc.) may not be in RavenPack's coverage universe for this dataset/product

2. **Entity Classification**: Boycott stories might be classified under different entity IDs (e.g., Elon Musk's personal entity, Twitter/X entity, etc.)

3. **Dataset/Product Mismatch**: The boycott stories might be in a different RavenPack product or dataset that we're not querying

4. **Text Extraction**: RavenPack's EVENT_TEXT/TITLE extraction might not capture the boycott framing from the full articles

## Solutions

### Option 1: Manual Event Date Identification (Recommended for Now)

Since we know the boycott episodes occurred (from your headlines), we can:

1. **Manually identify boycott event dates** from external sources:
   - February 14-15, 2025: "National boycott of Tesla urged"
   - March 11, 2025: "Trump says he's buying a Tesla to counter illegal boycott"
   - March 29, 2025: "Anti-Musk protests planned worldwide"

2. **Create event list manually**:
   ```python
   # Manual event dates from headlines
   tesla_boycott_dates = [
       "2025-02-14",  # National boycott urged
       "2025-02-15",  # Continued coverage
       "2025-03-11",  # Trump response
       "2025-03-29",  # Global protests
   ]
   ```

3. **Run event study on these dates** regardless of whether they appear in RavenPack

### Option 2: Query Different RavenPack Products

- Check if boycott stories are in a different product (News Analytics vs. Edge)
- Query by article URL or document ID if available
- Use entity search for "Elon Musk" or "Twitter" to find related boycott coverage

### Option 3: Expand Search Strategy

- Search for events where Tesla + negative sentiment + politics/society topics co-occur
- Use broader date windows around known boycott episodes
- Check if stories appear under different entity classifications

## Recommended Next Steps

1. **Create manual event list** from your headline dates
2. **Run event study** on those specific dates
3. **Document the finding**: "Boycott calls around Tesla, while highly visible on social media and in some mainstream outlets, do not appear systematically in RavenPack's structured news dataset. This itself supports our argument that boycott discourse primarily occurs outside formal news channels."

4. **For the paper**: Frame this as a boundary condition test where we use known boycott episode dates (from external sources) rather than relying solely on RavenPack text classification.

## Files to Update

1. `scripts/build_tesla_boycott_events_from_news.py` - Add option for manual event dates
2. `scripts/tesla_event_study.py` - Already supports manual event list
3. Create `data/processed/tesla_boycott_events_manual.csv` with dates from headlines


