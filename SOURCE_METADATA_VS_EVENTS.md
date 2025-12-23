# Source Metadata vs. Events

## What you have: `source_2025-10-13.csv` (source metadata)

This file describes news sources/publications (SRCE entities), not events.

- Each row is a source (e.g., "MilkUA.info", "Western Herald")
- `ENTITY_TYPE = SRCE` means it's a source entity
- Fields describe the source:
  - `COUNTRY_CODE` (UA, US, AU, etc.)
  - `ENTITY_NAME` (name of the publication)
  - `LANGUAGE` (ENGLISH, etc.)
  - `PUBLICATION_TYPE` (NEWS, BLOG, JOURNAL, etc.)
  - `SOURCE_RANK` (quality score 1-10)
  - `RP_PROVIDER_ID` (DJTP, MRVR, etc.)

Useful for filtering later (by country, quality, type), but **not events**.

## What you need: events CSV (company events)

You need a CSV of actual news stories/events about companies (COMP entities).

**Required structure:**
```
TIMESTAMP_UTC,RP_ENTITY_ID,ENTITY_RELEVANCE,EVENT_RELEVANCE,EVENT_SIMILARITY_DAYS,EVENT_SENTIMENT,CATEGORY,HEADLINE,...
2019-06-12 14:03:00,4A2457,100,95,365,-0.72,product-recall,"Company X recalls product",...
2019-07-15 09:30:00,4A2457,98,92,180,0.45,product-launch,"Company X launches new product",...
```

**Key differences:**
- `ENTITY_TYPE = COMP` (company, not source)
- `TIMESTAMP_UTC` = when the event/news happened
- `RP_ENTITY_ID` = the company (not the source)
- `EVENT_SENTIMENT` = sentiment of the news
- `EVENT_SIMILARITY_DAYS` = novelty/recency
- `HEADLINE` = the actual news story

## How to get events

1. **Identify company `RP_ENTITY_ID`s** for your brands (look up in RavenPack Edge/API or entity reference data).

2. **Export events for those company IDs** from RavenPack:
   - Use RavenPack Edge API or dataset creation
   - Filter by `ENTITY_TYPE = COMP`
   - Include fields: `TIMESTAMP_UTC`, `RP_ENTITY_ID`, `ENTITY_RELEVANCE`, `EVENT_RELEVANCE`, `EVENT_SIMILARITY_DAYS`, `EVENT_SENTIMENT`, `CATEGORY`, `HEADLINE`, etc.
   - Date range: your study period (e.g., 2019-2024)

3. **Save as:** `events_5brands_2019_2024.csv` (or similar)

## Analogy

- **Source metadata** = the phone book (who publishes news)
- **Events CSV** = the actual news stories (what happened, when, about which company)

## Summary

- `source_2025-10-13.csv` = metadata about news sources (useful for filtering later)
- **Events CSV** = actual news stories about companies (what you need for analysis)

You need to export events from RavenPack for your specific company `RP_ENTITY_ID`s. The source metadata file doesn't contain events; it describes the sources that publish them.

