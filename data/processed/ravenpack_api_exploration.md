# RavenPack API Exploration - Boycott Coverage

**Date:** 2025-12-22 19:04:39
**API Base URL:** https://api-edge.ravenpack.com/1.0

## Overview

This exploration tests whether RavenPack has boycott-related news coverage
that we missed in our entity-based export. We test multiple query approaches:

1. **Entity-based** (baseline - what we currently use)
2. **Text search** (boycott keywords in document)
3. **Text search** (broader backlash terms)
4. **Taxonomy-based** (event categories, if supported)
5. **Brand-specific** (Starbucks Gaza period)

---

## Test Results

### Test 1: Baseline: Entity-based (all news about our brands)

**Description:** Gaza boycott period - entity-filtered query (what we currently use)

**Date Range:** 2023-10-01 to 2024-06-30

**Filters:**
```json
{
  "and": [
    {
      "rp_entity_id": {
        "in": [
          "A63820",
          "3CBA2A",
          "71E2EF",
          "88B4EB",
          "0CEEE2",
          "DD3BB1"
        ]
      }
    },
    {
      "entity_relevance": {
        "gte": 90
      }
    },
    {
      "event_relevance": {
        "gte": 70
      }
    },
    {
      "entity_type": {
        "eq": "COMP"
      }
    }
  ]
}
```

**Status:** ✅ Success
**Dataset UUID:** 5DA41A153BAD02FFF5689BF5C5F5B316
**Estimated Event Count:** Unknown (job may still be processing)

---

### Test 2: Text Search: Boycott keywords in document

**Description:** Search for: boycott, consumer backlash, social media backlash, brand protest, consumer boycott...

**Date Range:** 2023-10-01 to 2024-06-30

**Filters:**
```json
{
  "and": [
    {
      "rp_entity_id": {
        "in": [
          "A63820",
          "3CBA2A",
          "71E2EF",
          "88B4EB",
          "0CEEE2",
          "DD3BB1"
        ]
      }
    },
    {
      "entity_relevance": {
        "gte": 90
      }
    },
    {
      "event_relevance": {
        "gte": 70
      }
    },
    {
      "document": {
        "$search": "\"boycott\" OR \"consumer backlash\" OR \"social media backlash\" OR \"brand protest\" OR \"consumer boycott\" OR \"BDS\" OR \"fair food\" OR \"gaza boycott\" OR \"palestine boycott\""
      }
    }
  ]
}
```

**Status:** ✅ Success
**Dataset UUID:** FF16B78656096763AD86DF0E082630AA
**Estimated Event Count:** ~30

---

### Test 3: Text Search: Backlash/protest terms

**Description:** Broader search for consumer backlash and reputation issues

**Date Range:** 2023-10-01 to 2024-06-30

**Filters:**
```json
{
  "and": [
    {
      "rp_entity_id": {
        "in": [
          "A63820",
          "3CBA2A",
          "71E2EF",
          "88B4EB",
          "0CEEE2",
          "DD3BB1"
        ]
      }
    },
    {
      "entity_relevance": {
        "gte": 90
      }
    },
    {
      "event_relevance": {
        "gte": 70
      }
    },
    {
      "document": {
        "$search": "\"consumer backlash\" OR \"social media backlash\" OR \"brand protest\" OR \"reputation\" OR \"controversy\""
      }
    }
  ]
}
```

**Status:** ✅ Success
**Dataset UUID:** 02008AAF9BD15A77FEBA1D6614AF25BF
**Estimated Event Count:** Unknown (job may still be processing)

---

### Test 4: Taxonomy: Boycott/protest categories

**Description:** Filter by event category/taxonomy (may not be supported)

**Date Range:** 2023-10-01 to 2024-06-30

**Filters:**
```json
{
  "and": [
    {
      "rp_entity_id": {
        "in": [
          "A63820",
          "3CBA2A",
          "71E2EF",
          "88B4EB",
          "0CEEE2",
          "DD3BB1"
        ]
      }
    },
    {
      "entity_relevance": {
        "gte": 90
      }
    },
    {
      "event_relevance": {
        "gte": 70
      }
    },
    {
      "category": {
        "in": [
          "boycott",
          "consumer-boycott",
          "protest"
        ]
      }
    }
  ]
}
```

**Status:** ❌ Failed
**Error:** Failed to request datafile

---

### Test 5: Starbucks: Gaza boycott period (text search)

**Description:** Starbucks-specific search for Gaza boycott coverage

**Date Range:** 2023-10-01 to 2024-01-31

**Filters:**
```json
{
  "and": [
    {
      "rp_entity_id": {
        "in": [
          "3CBA2A"
        ]
      }
    },
    {
      "entity_relevance": {
        "gte": 90
      }
    },
    {
      "event_relevance": {
        "gte": 70
      }
    },
    {
      "document": {
        "$search": "\"boycott\" OR \"gaza\" OR \"palestine\" OR \"BDS\""
      }
    }
  ]
}
```

**Status:** ✅ Success
**Dataset UUID:** 03F3FF6CA615B45867E1D48C087E558B
**Estimated Event Count:** ~27

---

## Summary

### Key Findings

- **Successful queries:** 4/5
- **Failed queries:** 1/5

### Successful Queries:

- **Baseline: Entity-based (all news about our brands)**: count unknown
- **Text Search: Boycott keywords in document**: ~30 events
- **Text Search: Backlash/protest terms**: count unknown
- **Starbucks: Gaza boycott period (text search)**: ~27 events

### Failed Queries:

- **Taxonomy: Boycott/protest categories**: Failed to request datafile

## Recommendations

Based on these results:

1. **If text search finds more events:** Consider using text search in addition to entity filtering
2. **If taxonomy works:** Use taxonomy categories for more precise filtering
3. **If no additional events found:** This confirms that professional financial news rarely covers consumer boycotts (publishable finding)

## Next Steps

1. Review successful queries and their event counts
2. If text search finds boycott coverage, create a combined export (entity + text search)
3. If no additional coverage found, document this as a key finding
