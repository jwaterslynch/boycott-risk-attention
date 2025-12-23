#!/usr/bin/env python3
"""
Guide script for exporting RavenPack events.

This script shows you exactly what to export from RavenPack Edge
and provides a template for the API call if you want to use the API.
"""

from pathlib import Path
import json

# Entity IDs from dim_brand_company.csv
ENTITY_IDS = {
    "chipotle": "A63820",
    "starbucks": "3CBA2A",
    "wendy": "71E2EF",
    "krispy kreme": "88B4EB",
    "deliveroo": "0CEEE2",
}

def print_export_guide():
    """Print step-by-step export guide."""
    print("=" * 70)
    print("RAVENPACK EVENTS EXPORT GUIDE")
    print("=" * 70)
    print()
    
    print("Entity IDs to export:")
    for brand, eid in ENTITY_IDS.items():
        print(f"  {brand:15} → {eid}")
    print()
    
    print("=" * 70)
    print("OPTION 1: RavenPack Edge UI (Recommended)")
    print("=" * 70)
    print()
    print("1. Go to RavenPack Edge UI")
    print("2. Create a new dataset or query")
    print("3. Select entities:")
    for brand, eid in ENTITY_IDS.items():
        print(f"   - {brand} (Entity ID: {eid})")
    print()
    print("4. Set date range: 2019-01-01 to 2024-12-31")
    print()
    print("5. Select fields to export:")
    print("   REQUIRED:")
    print("   - TIMESTAMP_UTC")
    print("   - RP_ENTITY_ID")
    print("   - ENTITY_RELEVANCE")
    print("   - EVENT_SIMILARITY_DAYS")
    print("   - EVENT_SENTIMENT")
    print()
    print("   RECOMMENDED:")
    print("   - EVENT_RELEVANCE")
    print("   - CATEGORY")
    print("   - HEADLINE")
    print("   - RP_SOURCE_ID")
    print()
    print("6. Apply filters (optional but recommended):")
    print("   - ENTITY_RELEVANCE >= 90")
    print("   - EVENT_RELEVANCE >= 70")
    print("   - RP_PROVIDER_ID IN premium providers")
    print()
    print("7. Export as CSV")
    print("8. Save to: data/raw/ravenpack/events_5brands_2019_2024.csv")
    print()
    
    print("=" * 70)
    print("OPTION 2: RavenPack API")
    print("=" * 70)
    print()
    print("Example API request structure:")
    print()
    print("POST /datasets")
    print("Headers:")
    print("  Authorization: Bearer YOUR_API_KEY")
    print()
    print("Body:")
    body = {
        "name": "Boycott Project Events 2019-2024",
        "entities": list(ENTITY_IDS.values()),
        "start_date": "2019-01-01",
        "end_date": "2024-12-31",
        "fields": [
            "TIMESTAMP_UTC",
            "RP_ENTITY_ID",
            "ENTITY_RELEVANCE",
            "EVENT_RELEVANCE",
            "EVENT_SIMILARITY_DAYS",
            "EVENT_SENTIMENT",
            "CATEGORY",
            "HEADLINE"
        ],
        "filters": {
            "entity_relevance": {"min": 90},
            "event_relevance": {"min": 70}
        }
    }
    print(json.dumps(body, indent=2))
    print()
    print("Then download the dataset as CSV when ready.")
    print()
    
    print("=" * 70)
    print("NEXT STEPS AFTER EXPORT")
    print("=" * 70)
    print()
    print("1. Verify CSV:")
    print("   python scripts/check_events_csv.py")
    print()
    print("2. Load into database:")
    print("   python scripts/load_ravenpack_events_from_csv.py")
    print()
    print("3. Build weekly panel:")
    print("   python scripts/build_ravenpack_weekly_events.py")
    print()
    print("4. Create combined panel:")
    print("   python scripts/build_combined_boycott_news_panel.py")
    print()

if __name__ == "__main__":
    print_export_guide()

