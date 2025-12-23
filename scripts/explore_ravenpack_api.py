#!/usr/bin/env python3
"""
RavenPack API Exploration - Finding Boycott Coverage

Goal: Test whether RavenPack has boycott-related news we missed in the entity-based export.

This script explores:
1. Available event types/categories
2. Text search queries for boycott-related content
3. Taxonomy-based queries
4. Entity + date range queries for Gaza boycott period
"""

from __future__ import annotations

import sys
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import requests
from boycott_risk.config import get_secrets
from boycott_risk.features.merge_panels import load_dim_brand_company

BASE_URL = "https://api-edge.ravenpack.com/1.0"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "ravenpack_api_exploration.md"

# Entity IDs for our brands
ENTITY_IDS = {
    "chipotle": "A63820",
    "starbucks": "3CBA2A",
    "wendy": "71E2EF",
    "krispykreme": "88B4EB",
    "deliveroo": "0CEEE2",
}

# Boycott-related keywords to test
BOYCOTT_KEYWORDS = [
    "boycott",
    "consumer backlash",
    "social media backlash",
    "brand protest",
    "consumer boycott",
    "BDS",
    "fair food",
    "gaza boycott",
    "palestine boycott",
]

# Taxonomy categories to test (from Tesla script)
TAXONOMY_CATEGORIES = [
    "boycott",
    "consumer-boycott",
    "protest",
    "demonstration",
    "boycott-threat-target",
    "reputation",
    "consumer-sentiment",
    "brand-risk",
    "ESG",
    "social",
]


def get_api_key() -> str:
    """Get RavenPack API key from environment."""
    secrets = get_secrets()
    api_key = secrets.get("rp_api_key") or ""
    if not api_key:
        raise RuntimeError("RP_API_KEY not found in .env")
    return api_key


def build_search_query(terms: List[str]) -> str:
    """Build OR query for text search."""
    quoted_terms = [f'"{term}"' for term in terms]
    return " OR ".join(quoted_terms)


def create_dataset(
    api_key: str,
    name: str,
    filters: Dict[str, Any],
    start_date: str = "2019-01-01",
    end_date: str = None,
) -> Optional[str]:
    """Create a RavenPack dataset and return UUID."""
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    url = f"{BASE_URL}/datasets"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "name": name,
        "product": "EDGE",
        "frequency": "granular",
        "filters": filters
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        dataset_uuid = result.get("dataset_uuid") or result.get("uuid")
        return dataset_uuid
    except Exception as e:
        print(f"  ❌ Error creating dataset: {e}")
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_detail = e.response.json()
                print(f"  Response: {json.dumps(error_detail, indent=2)}")
            except:
                print(f"  Response text: {e.response.text[:500]}")
        return None


def request_datafile(api_key: str, dataset_uuid: str, start_date: str, end_date: str) -> Optional[str]:
    """Request a datafile for the dataset."""
    url = f"{BASE_URL}/datafile/{dataset_uuid}"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "start_date": f"{start_date} 00:00:00",
        "end_date": f"{end_date} 23:59:59",
        "time_zone": "UTC"
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        job_token = result.get("token")
        return job_token
    except Exception as e:
        print(f"  ❌ Error requesting datafile: {e}")
        return None


def poll_job_status(api_key: str, job_token: str, max_wait: int = 60) -> Optional[Dict]:
    """Poll job status until complete (quick check only)."""
    url = f"{BASE_URL}/jobs/{job_token}"
    headers = {"API_KEY": api_key}
    
    start_time = time.time()
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(url, headers=headers, timeout=60)
            response.raise_for_status()
            status = response.json()
            state = status.get("state", status.get("status", "")).lower()
            
            if state == "completed":
                return status
            elif state in ("failed", "error"):
                print(f"  ⚠️  Job failed: {state}")
                return None
            
            time.sleep(2)
        except Exception as e:
            print(f"  ⚠️  Error polling: {e}")
            return None
    
    return None


def get_dataset_info(api_key: str, dataset_uuid: str) -> Optional[Dict]:
    """Get dataset metadata to understand available fields."""
    url = f"{BASE_URL}/datasets/{dataset_uuid}"
    headers = {"API_KEY": api_key}
    
    try:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"  ❌ Error getting dataset info: {e}")
        return None


def test_query(
    api_key: str,
    name: str,
    filters: Dict[str, Any],
    start_date: str,
    end_date: str,
    description: str = "",
) -> Dict[str, Any]:
    """Test a query and return results summary."""
    print(f"\n{'='*70}")
    print(f"TEST: {name}")
    if description:
        print(f"Description: {description}")
    print(f"{'='*70}")
    
    result = {
        "name": name,
        "description": description,
        "filters": filters,
        "start_date": start_date,
        "end_date": end_date,
        "success": False,
        "dataset_uuid": None,
        "event_count": None,
        "sample_events": [],
        "error": None,
    }
    
    # Create dataset
    print("  Creating dataset...", end=" ", flush=True)
    dataset_uuid = create_dataset(api_key, name, filters, start_date, end_date)
    if not dataset_uuid:
        result["error"] = "Failed to create dataset"
        return result
    
    result["dataset_uuid"] = dataset_uuid
    print(f"✓ {dataset_uuid}")
    
    # Get dataset info (to see available fields)
    print("  Getting dataset info...", end=" ", flush=True)
    dataset_info = get_dataset_info(api_key, dataset_uuid)
    if dataset_info:
        print("✓")
        # Extract useful info
        if "fields" in dataset_info:
            result["available_fields"] = dataset_info["fields"]
    else:
        print("⚠️  Could not get dataset info")
    
    # Request datafile (just to get count, not full download)
    print("  Requesting datafile...", end=" ", flush=True)
    job_token = request_datafile(api_key, dataset_uuid, start_date, end_date)
    if not job_token:
        result["error"] = "Failed to request datafile"
        return result
    
    print(f"✓ {job_token}")
    
    # Quick poll (don't wait too long)
    print("  Polling job status (quick check)...", end=" ", flush=True)
    job_status = poll_job_status(api_key, job_token, max_wait=30)
    if job_status:
        size = job_status.get("size", 0)
        if size:
            try:
                # Convert to int if string
                size_int = int(size) if isinstance(size, str) else size
                # Rough estimate: ~500 bytes per event
                estimated_count = size_int // 500
                result["event_count"] = estimated_count
                print(f"✓ Estimated ~{estimated_count:,} events")
            except (ValueError, TypeError):
                print("⚠️  Could not parse size")
        else:
            print("⚠️  No size info")
    else:
        print("⚠️  Job not ready yet (may take longer)")
    
    result["success"] = True
    return result


def main():
    """Run API exploration."""
    print("=" * 70)
    print("RAVENPACK API EXPLORATION - BOYCOTT COVERAGE")
    print("=" * 70)
    print()
    
    api_key = get_api_key()
    print(f"✓ API key loaded")
    print()
    
    # Load entity IDs
    dim = load_dim_brand_company()
    entity_ids = []
    for _, row in dim.iterrows():
        if pd.notna(row.get("rp_entity_id")) and str(row["rp_entity_id"]).strip() not in ("", "TBD", "nan"):
            entity_ids.append(str(row["rp_entity_id"]).strip())
            print(f"  {row['brand']}: {row['rp_entity_id']}")
    
    if not entity_ids:
        print("⚠️  No entity IDs found in dim_brand_company.csv")
        return
    
    print(f"\n✓ Loaded {len(entity_ids)} entity IDs")
    print()
    
    results = []
    
    # ========================================================================
    # TEST 1: Entity-based query (baseline - what we already have)
    # ========================================================================
    filters = {
        "and": [
            {"rp_entity_id": {"in": entity_ids}},
            {"entity_relevance": {"gte": 90}},
            {"event_relevance": {"gte": 70}},
            {"entity_type": {"eq": "COMP"}}
        ]
    }
    
    result = test_query(
        api_key=api_key,
        name="Baseline: Entity-based (all news about our brands)",
        filters=filters,
        start_date="2023-10-01",
        end_date="2024-06-30",
        description="Gaza boycott period - entity-filtered query (what we currently use)"
    )
    results.append(result)
    
    # ========================================================================
    # TEST 2: Text search - boycott keywords
    # ========================================================================
    search_query = build_search_query(BOYCOTT_KEYWORDS)
    filters = {
        "and": [
            {"rp_entity_id": {"in": entity_ids}},
            {"entity_relevance": {"gte": 90}},
            {"event_relevance": {"gte": 70}},
            {"document": {"$search": search_query}},
        ]
    }
    
    result = test_query(
        api_key=api_key,
        name="Text Search: Boycott keywords in document",
        filters=filters,
        start_date="2023-10-01",
        end_date="2024-06-30",
        description=f"Search for: {', '.join(BOYCOTT_KEYWORDS[:5])}..."
    )
    results.append(result)
    
    # ========================================================================
    # TEST 3: Text search - broader backlash terms
    # ========================================================================
    backlash_terms = [
        "consumer backlash",
        "social media backlash",
        "brand protest",
        "reputation",
        "controversy",
    ]
    search_query = build_search_query(backlash_terms)
    filters = {
        "and": [
            {"rp_entity_id": {"in": entity_ids}},
            {"entity_relevance": {"gte": 90}},
            {"event_relevance": {"gte": 70}},
            {"document": {"$search": search_query}},
        ]
    }
    
    result = test_query(
        api_key=api_key,
        name="Text Search: Backlash/protest terms",
        filters=filters,
        start_date="2023-10-01",
        end_date="2024-06-30",
        description="Broader search for consumer backlash and reputation issues"
    )
    results.append(result)
    
    # ========================================================================
    # TEST 4: Taxonomy-based query (if supported)
    # ========================================================================
    # Note: This may not work - taxonomy filtering might require different API
    taxonomy_terms = ["boycott", "consumer-boycott", "protest"]
    filters = {
        "and": [
            {"rp_entity_id": {"in": entity_ids}},
            {"entity_relevance": {"gte": 90}},
            {"event_relevance": {"gte": 70}},
            # Try taxonomy filter (may not be supported in this format)
            {"category": {"in": taxonomy_terms}},
        ]
    }
    
    result = test_query(
        api_key=api_key,
        name="Taxonomy: Boycott/protest categories",
        filters=filters,
        start_date="2023-10-01",
        end_date="2024-06-30",
        description="Filter by event category/taxonomy (may not be supported)"
    )
    results.append(result)
    
    # ========================================================================
    # TEST 5: Starbucks-specific Gaza period
    # ========================================================================
    starbucks_id = "3CBA2A"
    search_query = build_search_query(["boycott", "gaza", "palestine", "BDS"])
    filters = {
        "and": [
            {"rp_entity_id": {"in": [starbucks_id]}},
            {"entity_relevance": {"gte": 90}},
            {"event_relevance": {"gte": 70}},
            {"document": {"$search": search_query}},
        ]
    }
    
    result = test_query(
        api_key=api_key,
        name="Starbucks: Gaza boycott period (text search)",
        filters=filters,
        start_date="2023-10-01",
        end_date="2024-01-31",
        description="Starbucks-specific search for Gaza boycott coverage"
    )
    results.append(result)
    
    # ========================================================================
    # Generate Report
    # ========================================================================
    print("\n" + "=" * 70)
    print("GENERATING REPORT")
    print("=" * 70)
    print()
    
    report_lines = [
        "# RavenPack API Exploration - Boycott Coverage",
        "",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**API Base URL:** {BASE_URL}",
        "",
        "## Overview",
        "",
        "This exploration tests whether RavenPack has boycott-related news coverage",
        "that we missed in our entity-based export. We test multiple query approaches:",
        "",
        "1. **Entity-based** (baseline - what we currently use)",
        "2. **Text search** (boycott keywords in document)",
        "3. **Text search** (broader backlash terms)",
        "4. **Taxonomy-based** (event categories, if supported)",
        "5. **Brand-specific** (Starbucks Gaza period)",
        "",
        "---",
        "",
        "## Test Results",
        "",
    ]
    
    for i, result in enumerate(results, 1):
        report_lines.extend([
            f"### Test {i}: {result['name']}",
            "",
            f"**Description:** {result['description']}",
            "",
            f"**Date Range:** {result['start_date']} to {result['end_date']}",
            "",
            f"**Filters:**",
            "```json",
            json.dumps(result['filters'], indent=2),
            "```",
            "",
        ])
        
        if result['success']:
            report_lines.extend([
                f"**Status:** ✅ Success",
                f"**Dataset UUID:** {result['dataset_uuid']}",
            ])
            
            if result.get('event_count'):
                report_lines.append(f"**Estimated Event Count:** ~{result['event_count']:,}")
            else:
                report_lines.append("**Estimated Event Count:** Unknown (job may still be processing)")
            
            if result.get('available_fields'):
                report_lines.extend([
                    "",
                    "**Available Fields:**",
                    "- " + "\n- ".join(result['available_fields'][:20]),
                ])
        else:
            report_lines.extend([
                f"**Status:** ❌ Failed",
                f"**Error:** {result.get('error', 'Unknown error')}",
            ])
        
        report_lines.extend(["", "---", ""])
    
    # Summary
    report_lines.extend([
        "## Summary",
        "",
        "### Key Findings",
        "",
    ])
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    report_lines.extend([
        f"- **Successful queries:** {len(successful)}/{len(results)}",
        f"- **Failed queries:** {len(failed)}/{len(results)}",
        "",
    ])
    
    if successful:
        report_lines.extend([
            "### Successful Queries:",
            "",
        ])
        for result in successful:
            count_str = f"~{result['event_count']:,} events" if result.get('event_count') else "count unknown"
            report_lines.append(f"- **{result['name']}**: {count_str}")
        report_lines.append("")
    
    if failed:
        report_lines.extend([
            "### Failed Queries:",
            "",
        ])
        for result in failed:
            report_lines.append(f"- **{result['name']}**: {result.get('error', 'Unknown error')}")
        report_lines.append("")
    
    report_lines.extend([
        "## Recommendations",
        "",
        "Based on these results:",
        "",
        "1. **If text search finds more events:** Consider using text search in addition to entity filtering",
        "2. **If taxonomy works:** Use taxonomy categories for more precise filtering",
        "3. **If no additional events found:** This confirms that professional financial news rarely covers consumer boycotts (publishable finding)",
        "",
        "## Next Steps",
        "",
        "1. Review successful queries and their event counts",
        "2. If text search finds boycott coverage, create a combined export (entity + text search)",
        "3. If no additional coverage found, document this as a key finding",
        "",
    ])
    
    # Write report
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, 'w') as f:
        f.write('\n'.join(report_lines))
    
    print(f"✓ Report saved to: {OUTPUT_FILE}")
    print()
    print("=" * 70)
    print("EXPLORATION COMPLETE")
    print("=" * 70)
    print()
    print(f"Review results in: {OUTPUT_FILE}")
    print()


if __name__ == "__main__":
    main()

