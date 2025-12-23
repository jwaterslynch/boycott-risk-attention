# RavenPack: Events vs Source Metadata

## Quick Distinction

### Events CSV (What You Need) ✅
Contains actual news/event items about companies:
- `TIMESTAMP_UTC` - When the event occurred
- `RP_ENTITY_ID` - Which company (e.g., Starbucks entity ID)
- `ENTITY_RELEVANCE` - How relevant to the entity (0-100)
- `EVENT_SENTIMENT` - Sentiment score
- `EVENT_SIMILARITY_DAYS` - Novelty measure
- `EVENT_RELEVANCE` - Event-level relevance
- `CATEGORY` - Event category

**Example row:**
```
TIMESTAMP_UTC,RP_ENTITY_ID,ENTITY_RELEVANCE,EVENT_SENTIMENT,EVENT_SIMILARITY_DAYS
2023-10-30 14:23:00,RP_STARBUCKS_ID,95,-0.45,2.5
```

### Source Metadata CSV (Not What You Need) ❌
Contains properties of news sources/publications:
- `RP_ENTITY_ID` - Source ID (not company ID)
- `ENTITY_TYPE` - Usually "SRCE" (source)
- `DATA_TYPE` - Property type (COUNTRY_CODE, LANGUAGE, SOURCE_RANK, etc.)
- `DATA_VALUE` - The actual value
- `RANGE_START/RANGE_END` - Validity period

**Example row:**
```
RP_ENTITY_ID,ENTITY_TYPE,DATA_TYPE,DATA_VALUE,RANGE_START
000515,SRCE,COUNTRY_CODE,UA,2021-05-19
000515,SRCE,ENTITY_NAME,MilkUA.info,2021-05-19
000515,SRCE,SOURCE_RANK,3,2021-05-19
```

## What You Need for Boycott Project

1. **Events CSV** with company events (2019-2024)
   - Save as: `data/raw/ravenpack/events_5brands_2019_2024.csv`
   - This is what `load_ravenpack_events_from_csv.py` expects

2. **Source metadata CSV** (optional, for later filtering)
   - Can be loaded separately if you want to filter by:
     - Source quality (SOURCE_RANK)
     - Language (LANGUAGE)
     - Publication type (PUBLICATION_TYPE)
     - Country (COUNTRY_CODE)

## How to Export Events from RavenPack

In RavenPack Edge:
1. Select your 5 company entities (using RP entity IDs)
2. Date range: 2019-01-01 to 2024-12-31
3. Export fields:
   - TIMESTAMP_UTC
   - RP_ENTITY_ID
   - ENTITY_RELEVANCE
   - EVENT_SIMILARITY_DAYS
   - EVENT_SENTIMENT
   - EVENT_RELEVANCE (optional)
   - CATEGORY (optional)

4. Save as: `events_5brands_2019_2024.csv`

## Sanity Check (Once You Have Events CSV)

Before running the loader, you can verify:

```python
import pandas as pd

df = pd.read_csv('data/raw/ravenpack/events_5brands_2019_2024.csv', nrows=1000)

# Check required columns
required = ['TIMESTAMP_UTC', 'RP_ENTITY_ID', 'ENTITY_RELEVANCE', 
           'EVENT_SIMILARITY_DAYS', 'EVENT_SENTIMENT']
missing = [col for col in required if col not in df.columns]
if missing:
    print(f"⚠️ Missing columns: {missing}")
else:
    print("✅ All required columns present")

# Check date range
df['TIMESTAMP_UTC'] = pd.to_datetime(df['TIMESTAMP_UTC'])
print(f"Date range: {df['TIMESTAMP_UTC'].min()} to {df['TIMESTAMP_UTC'].max()}")

# Check entity IDs
print(f"Unique entities: {df['RP_ENTITY_ID'].nunique()}")
print(f"Entity IDs: {df['RP_ENTITY_ID'].unique()[:10]}")
```

