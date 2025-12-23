# Tesla News-Only Boycott Test: Design & Implementation

## Conceptual Framework

**What Tesla Can Tell Us:**
- A news-only boycott test on a highly politicized, founder-centered brand
- Boundary condition check: Even in the most contentious setting, do boycott-framed news articles move the stock systematically?

**What Tesla Cannot Tell Us:**
- Social-media-only boycott story (no Brandwatch data)
- "Social-only vs news-acknowledged" contrast (requires Brandwatch)

## Implementation Status

### ✅ Completed

1. **RavenPack Integration**
   - Tesla entity ID: `228D42`
   - 15,837 Tesla events exported
   - 9,507 weekly events aggregated
   - Integrated into combined panel

2. **Script Updates**
   - `tesla_event_study.py` modified to load boycott events directly from RavenPack
   - Function: `load_tesla_boycott_events_from_ravenpack()`
   - Uses lexical rules on `EVENT_TEXT` field to identify boycott-framed news

### ⏳ Pending

1. **Tesla Returns**
   - Requires: `eikon` package + `REFINITIV_APP_KEY`
   - Run: `python scripts/fetch_refinitiv_prices.py`

2. **Boycott Event Detection**
   - Current keyword search found minimal matches in `EVENT_TEXT`
   - May need to refine keywords or use alternative approach
   - Alternative: Use sentiment + controversy categories

## Boycott Detection Logic

The script uses a two-pronged approach:

### Option A: Text-Based (EVENT_TEXT)
Keywords searched:
- "boycott", "boycotting", "boycotts"
- "call to boycott", "calls to boycott"
- "stop buying", "stop buying tesla"
- "cancel tesla"
- "divest from tesla", "divest tesla"
- "tesla boycott", "boycott tesla"
- "avoid tesla", "avoid buying tesla"
- "protest tesla", "tesla protest"

### Option B: Taxonomy-Based (if available)
Searches `CATEGORY`, `EVENT_GROUP`, `EVENT_CATEGORY`, `TOPIC` fields for:
- "boycott", "protest", "activism"

## Current Findings

**Initial Search Results:**
- Only 3 "divest" matches found (all false positives about Microsoft/Activision)
- No explicit boycott/protest/activism categories in RavenPack taxonomy
- Most common categories: partnership, stock-gain, stock-loss, product-release

**Interpretation:**
- Boycott calls around Tesla may not be making it into mainstream news coverage in a way RavenPack captures
- Or: Boycott framing is subtle/subtextual rather than explicit
- This itself is a finding: Even for Tesla, explicit boycott-framed news is rare

## Next Steps

1. **Fetch Tesla Returns:**
   ```bash
   pip install eikon
   # Set REFINITIV_APP_KEY in .env
   python scripts/fetch_refinitiv_prices.py
   ```

2. **Run Tesla Event Study:**
   ```bash
   python scripts/tesla_event_study.py
   ```

3. **Interpret Results:**
   - If no boycott events found → Document as boundary condition: Even Tesla doesn't generate enough boycott-framed news for systematic analysis
   - If boycott events found → Run event study and analyze CAAR patterns
   - Check `data/processed/tesla_car_summary.csv` for results

## Alternative Approaches (if needed)

If explicit boycott keywords yield too few events:

1. **Sentiment + Controversy Approach:**
   - Filter for negative sentiment events
   - Combine with controversy-related categories
   - Manually review sample to validate boycott framing

2. **Elon Musk Co-occurrence:**
   - Events where Tesla + Elon Musk + negative sentiment co-occur
   - May capture boycott-adjacent news

3. **Political/Controversy Categories:**
   - Use `TOPIC == 'politics'` or `TOPIC == 'society'`
   - Filter for negative sentiment
   - Review for boycott relevance

## Expected Output

Once returns are fetched and script runs:

- `data/processed/tesla_ar_panel.parquet` - Abnormal returns by day & event
- `data/processed/tesla_car_by_event.csv` - CAR by event & window
- `data/processed/tesla_car_summary.csv` - CAAR + t-stats by window

## Interpretation Framework

**If CAAR ≈ 0 and not significant:**
→ Main result holds even in "worst-case" politicized brand
→ "We looked where the effect should be strongest; it still isn't there"

**If large, negative, significant CAARs:**
→ Boundary condition identified
→ Tesla's unique mix (founder celebrity + politics + retail investors) makes boycott-framed news price-relevant
→ "It finally shows up here"

Either way, it's publishable as a boundary condition test.

