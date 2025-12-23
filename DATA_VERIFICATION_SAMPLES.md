# Data Verification Samples

**Date:** 2025-01-XX  
**Purpose:** Ground truth verification of data quality before fixing calculations

---

## 1. BRANDWATCH BOYCOTT-FLAGGED POSTS

**Sample:** 12 posts (stratified by brand)

### Starbucks (5 posts, including Gaza period)
- **2023-11-12** | Twitter | Negative | `http://twitter.com/vamp1rekid/statuses/1723710747677503923`
- **2023-10-30** | Twitter | Negative | `http://twitter.com/ggreeencake/statuses/1718800463317844416` ⭐ Gaza period
- **2023-10-30** | Twitter | Negative | `http://twitter.com/juliesanchez720/statuses/1719080230566977765` ⭐ Gaza period
- **2021-05-05** | Twitter | Neutral | `http://twitter.com/Rumela201/statuses/1390071579837665283`
- **2021-11-22** | Tumblr | Negative | `http://illustriousellarious.tumblr.com/post/668563204630347776`

### Chipotle (2 posts)
- **2021-05-11** | Reddit | Negative | `https://www.reddit.com/r/OutOfTheLoop/comments/n978iq/whats_the_deal_with_chipotle_employees_boycotting/gxscl4v/`
- **2022-09-13** | Twitter | Negative | `http://twitter.com/kozmyk/statuses/1569670470122831872`

### Wendy's (5 posts)
- **2020-11-12** | Tumblr | Neutral | `http://thenextgirlwaiting.tumblr.com/post/634565203068108800`
- **2021-02-19** | Tumblr | Neutral | `http://m0thrage.tumblr.com/post/643579687135739904`
- **2021-02-27** | Twitter | Negative | `http://twitter.com/pytmerc/statuses/1365477831782891520`
- **2021-12-01** | Tumblr | Neutral | `http://breathedeep-withpurpose.tumblr.com/post/669363202842378240`
- **2022-06-29** | Reddit | Neutral | `https://www.reddit.com/r/wallstreetbets/comments/vntx9z/es_supportresistance_by_adam_mancini/`

**⚠️ ISSUE:** Full text is NOT in the database (`silver.brandwatch_mentions`).  
**Action Required:** Access raw Brandwatch CSV files to verify actual post content.

---

## 2. BRANDWATCH NON-BOYCOTT POSTS (FROM BOYCOTT WEEKS)

**Sample:** 10 posts from high-boycott weeks that were NOT flagged

- **Starbucks** | 2023-12-04 | Blog | `https://nola_racing.blogspot.com/2023/12/better-judgement.html`
- **Starbucks** | 2023-12-09 | Twitter | `http://twitter.com/jjsellmyhouse/statuses/1733571415616749609`
- **Starbucks** | 2021-12-07 | Twitter | `http://twitter.com/kierlovely/statuses/1468052068543967234`
- **Starbucks** | 2021-12-07 | Twitter | `http://twitter.com/_robella/statuses/1468022450625593346`
- **Wendy's** | 2021-02-16 | Twitter | `http://twitter.com/ennuionus/statuses/1361772645214085122`

**Purpose:** Test classifier recall - are these false negatives?

**⚠️ ISSUE:** Full text not available in database. Need raw CSVs to verify.

---

## 3. RAVENPACK EVENTS

**Sample:** 15 events (5 per brand)

### Starbucks (5 events)
1. **2021-03-19** | `price-target` | "MW Starbucks stock price target raised to $124 from $108 at Wedbush"
2. **2024-05-01** | `stock-price` | "Starbucks Down Nearly 16%, on Pace for Largest Percent Decrease Since March 2020"
3. **2020-02-27** | `facility` | "Starbucks Reopens China Stores"
4. **2020-04-28** | `earnings-expectations` | "MW UPDATE: Starbucks stock falls after earnings miss"
5. **2022-05-03** | `earnings` | "Starbucks 2Q Net $674.5M"

### Chipotle (5 events)
1. **2022-06-02** | `stock-price` | "Chipotle Mexican Grill Inc. Stock Rises Thursday"
2. **2020-11-30** | `stock-price` | "Chipotle Testing Smoked Brisket At 64 Restaurants"
3. **2019-04-01** | `stock-pick` | "Stocks to Watch: Apple, Chipotle, Tesla..."
4. **2019-07-24** | `stock-price` | "Chipotle Stock Keeps Rising"
5. **2021-07-21** | `analyst-ratings-change` | "Chipotle Mexican Is Maintained at Buy by UBS"

### Wendy's (5 events)
1. **2022-03-01** | `earnings-per-share` | "Wendy's 4Q Adj EPS 16c"
2. **2024-02-21** | `insider-buy` | "Officer Loredo Acquires 3,439 Of Wendy's Company"
3. **2020-11-04** | `same-store-sales` | "Wendy's Q3 global same-store sales up 6.7%"
4. **2024-10-31** | `stock-price` | "Wendy's stock gains after revenue tops expectations"
5. **2019-05-08** | `revenue` | "The Wendy's Company Reports First Quarter 2019 Results"

**OBSERVATIONS:**
- ✅ Events look legitimate (earnings, stock prices, analyst ratings)
- ⚠️ **NO boycott-related events in sample** - confirms audit finding
- ⚠️ Events are mostly routine corporate news (earnings, stock performance)
- ⚠️ Event types: `earnings`, `stock-price`, `analyst-ratings-change`, `revenue`, etc.

---

## 4. STOCK RETURNS (RANDOM SAMPLE)

**Sample:** 10 random trading days

| Brand | Date | RIC | Close Price | Log Return | Simple Return |
|-------|------|-----|-------------|------------|---------------|
| Starbucks | 2021-05-13 | SBUX.OQ | 110.49 | 0.006356 | 0.006376 |
| Wendy's | 2023-10-09 | WEN.OQ | 19.25 | 0.012546 | 0.012625 |
| Wendy's | 2019-06-24 | WEN.OQ | 19.15 | -0.011423 | -0.011358 |
| Krispy Kreme | 2023-06-08 | DNUT.OQ | 15.31 | -0.008455 | -0.008420 |
| Chipotle | 2025-03-03 | CMG.N | 54.33 | 0.006648 | 0.006670 |
| Wendy's | 2021-10-28 | WEN.OQ | 22.27 | 0.011744 | 0.011813 |
| Chipotle | 2022-10-19 | CMG.N | 30.5442 | -0.010927 | -0.010868 |
| Wendy's | 2024-05-29 | WEN.OQ | 16.99 | -0.015187 | -0.015072 |
| Chipotle | 2021-08-26 | CMG.N | 38.1306 | -0.009381 | -0.009337 |
| Wendy's | 2020-03-25 | WEN.OQ | 14.42 | 0.025282 | 0.025605 |

**⚠️ VERIFICATION NEEDED:** Cross-check 2-3 of these against Yahoo Finance:
- SBUX on 2021-05-13: Close = $110.49
- WEN on 2023-10-09: Close = $19.25
- CMG on 2022-10-19: Close = $30.54

---

## 5. STARBUCKS GAZA WEEK DEEP DIVE

**Period:** October 29 - November 5, 2023

### Brandwatch Boycott Posts
- **Total:** 20 boycott-flagged posts
- **Sample URLs:**
  - Reddit: `https://www.reddit.com/r/Morocco/comments/17icj24/the_boycott_of_starbucks_and_macdonald/k6w60rd/`
  - Twitter: `http://twitter.com/jnoelmanuel/statuses/1718425224100692460`
  - Twitter: `http://twitter.com/quantumsapphx/statuses/1718428413201883616`
  - Twitter: `http://twitter.com/Moonweaver101/statuses/1718428718610186290`
  - Twitter: `http://twitter.com/Meg_Yeager_/statuses/1718442637844205622`

### Non-Boycott Posts (Same Week)
- **Total:** 10+ non-boycott posts sampled
- These mention Starbucks but were NOT flagged by classifier

### RavenPack Events (Oct 25 - Nov 5)
- **Total:** 100 events
- **Sample headlines:**
  - "Starbucks Corp. Stock Underperforms Wednesday When Compared To Competitors"
  - "Starbucks Corp. Stock Underperforms Thursday When Compared To Competitors"
  - "Starbucks Corp. Stock Falls Friday, Underperforms Market"
  - "Starbucks Corp. Stock Underperforms Monday When Compared To Competitors Despite..."
  - "Starbucks Corp. Stock Underperforms Tuesday When Compared To Competitors"

**⚠️ CRITICAL FINDING:** All RavenPack events are routine stock performance updates - **NO boycott mentions** in sample headlines.

### Stock Returns (Oct 25 - Nov 10)

| Date | Close Price | Log Return | Simple Return | Notes |
|------|-------------|------------|---------------|-------|
| 2023-10-25 | 94.00 | -0.006574 | -0.006553 | |
| 2023-10-26 | 92.67 | -0.014250 | -0.014149 | |
| 2023-10-27 | 92.02 | -0.007039 | -0.007014 | |
| 2023-10-30 | 93.15 | 0.012205 | 0.012280 | |
| 2023-10-31 | 92.24 | -0.009817 | -0.009769 | |
| 2023-11-01 | 91.35 | -0.009696 | -0.009649 | |
| **2023-11-02** | **100.01** | **0.090572** | **0.094800** | ⭐ **EARNINGS DAY - +9.5%** |
| 2023-11-03 | 102.65 | 0.026055 | 0.026397 | |
| 2023-11-06 | 104.03 | 0.013354 | 0.013444 | |
| 2023-11-07 | 103.68 | -0.003370 | -0.003364 | |
| 2023-11-08 | 104.30 | 0.005962 | 0.005980 | |
| 2023-11-09 | 102.23 | -0.020046 | -0.019847 | |
| 2023-11-10 | 104.33 | 0.020334 | 0.020542 | |

**⚠️ CRITICAL FINDING:** 
- **Nov 2, 2023: +9.5% return** (earnings day)
- This is the day Starbucks reported Q4 earnings
- The positive CAR (+8.1%) is driven by earnings beat, NOT boycott discourse
- Confirms audit finding that Starbucks Gaza "news-backed" event is confounded

---

## KEY FINDINGS

### ✅ Data Quality - Good
1. **Returns data:** Prices and returns look reasonable
2. **RavenPack events:** Legitimate news events (earnings, stock prices, analyst ratings)
3. **Brandwatch structure:** URLs and metadata available

### ⚠️ Data Quality - Issues
1. **Brandwatch full text:** NOT in database - need raw CSVs to verify classifier accuracy
2. **RavenPack boycott coverage:** NO boycott-related events in sample (confirms audit)
3. **Starbucks Gaza confound:** Nov 2 earnings beat explains positive CAR, not boycott

### 🔴 Critical Issues Confirmed
1. **"News-backed" definition invalid:** RavenPack events are routine corporate news, not boycott coverage
2. **Starbucks Gaza confounded:** +8.1% CAR is earnings effect, not boycott effect
3. **Classifier validation incomplete:** Cannot verify without full text access

---

## NEXT STEPS

### Immediate
1. **Access raw Brandwatch CSVs** to verify:
   - Are boycott-flagged posts actually boycott discourse?
   - Are non-flagged posts false negatives?
   - Is classifier working correctly?

2. **Cross-check returns** against Yahoo Finance:
   - Verify 2-3 sample prices match
   - Confirm calculation method (log vs simple returns)

3. **Text-filter RavenPack events:**
   - Search for boycott-related terms in full event text
   - Verify audit finding that 0% are boycott-related

### Before Fixing Calculations
- ✅ Data structure looks sound
- ⚠️ Need full text access to verify classifier
- ⚠️ Need to confirm returns accuracy
- ✅ RavenPack structure confirmed (but content not boycott-related)

---

**END OF DATA VERIFICATION SAMPLES**

