#!/usr/bin/env python3
"""
Pull Tesla boycott-related events from RavenPack Edge API.

NOTE: This script uses the dataset/datafile API approach (not /json endpoint)
for better compatibility. See rp_pull_tesla_boycott_events_v2.py for the
working implementation.

This file is kept for reference but rp_pull_tesla_boycott_events_v2.py should
be used instead.
"""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Set

import pandas as pd
import yaml

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Import from parent directory
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from rp_utils import RavenPackClient


def load_search_terms(config_path: Path = None) -> Dict[str, Any]:
    """Load search terms from YAML config."""
    if config_path is None:
        config_path = PROJECT_ROOT / "config" / "search_terms_tesla_boycott.yaml"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Search terms config not found: {config_path}")
    
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def build_search_query(terms: List[str]) -> str:
    """
    Build a RavenPack $SEARCH query from a list of terms.
    
    Joins terms with OR, quotes terms containing spaces.
    
    Args:
        terms: List of search terms.
    
    Returns:
        Search query string.
    """
    quoted_terms = []
    for term in terms:
        if " " in term:
            quoted_terms.append(f'"{term}"')
        else:
            quoted_terms.append(term)
    
    return " OR ".join(quoted_terms)


def build_text_search_payload(
    entity_id: str,
    search_query: str,
    start_date: str = "2024-01-01 00:00:00",
    end_date: str = "2026-01-01 00:00:00",
    limit: int = 5000,
) -> Dict[str, Any]:
    """
    Build RavenPack JSON query payload for text search.
    
    Note: Using dataset API approach instead of /json endpoint for compatibility.
    """
    """
    Build RavenPack JSON query payload for text search.
    
    Args:
        entity_id: Tesla RP_ENTITY_ID.
        search_query: Search query string (from build_search_query).
        start_date: Start date (YYYY-MM-DD HH:MM:SS).
        end_date: End date (YYYY-MM-DD HH:MM:SS).
        limit: Maximum number of results.
    
    Returns:
        JSON payload dict.
    """
    # Use dataset API format (compatible with existing export script)
    return {
        "name": f"Tesla Boycott Text Search {start_date[:10]}",
        "product": "EDGE",
        "frequency": "granular",
        "filters": {
            "and": [
                {"rp_entity_id": {"in": [entity_id]}},
                {"document": {"$search": search_query}},
            ]
        },
    }


def build_taxonomy_payload(
    entity_id: str,
    categories: List[str],
    start_date: str = "2024-01-01 00:00:00",
    end_date: str = "2026-01-01 00:00:00",
    limit: int = 5000,
) -> Dict[str, Any]:
    """
    Build RavenPack dataset payload for taxonomy-based search.
    
    Note: Using dataset API approach for compatibility.
    """
    """
    Build RavenPack JSON query payload for taxonomy-based search.
    
    Args:
        entity_id: Tesla RP_ENTITY_ID.
        categories: List of category names to filter by.
        start_date: Start date (YYYY-MM-DD HH:MM:SS).
        end_date: End date (YYYY-MM-DD HH:MM:SS).
        limit: Maximum number of results.
    
    Returns:
        JSON payload dict.
    """
    # Use dataset API format
    return {
        "name": f"Tesla Boycott Taxonomy {start_date[:10]}",
        "product": "EDGE",
        "frequency": "granular",
        "filters": {
            "and": [
                {"rp_entity_id": {"in": [entity_id]}},
                {"category": {"in": categories}},
            ]
        },
    }


def normalize_result(result: Dict[str, Any], entity_id: str) -> List[Dict[str, Any]]:
    """
    Normalize RavenPack API response into a list of dicts.
    
    Args:
        result: API response JSON.
        entity_id: Tesla entity ID (to ensure it's set).
    
    Returns:
        List of normalized event dicts.
    """
    events = []
    
    # Handle different response formats
    if "data" in result:
        rows = result["data"]
    elif isinstance(result, list):
        rows = result
    else:
        rows = []
    
    for row in rows:
        # Handle field name variations (quoted vs unquoted)
        group_val = row.get("GROUP") or row.get('"GROUP"') or row.get("group")
        type_val = row.get("TYPE") or row.get('"TYPE"') or row.get("type")
        
        event = {
            "timestamp_utc": row.get("TIMESTAMP_UTC"),
            "rp_document_id": row.get("RP_DOCUMENT_ID"),
            "rp_source_id": row.get("RP_SOURCE_ID"),
            "rp_provider_id": row.get("RP_PROVIDER_ID"),
            "rp_entity_id": entity_id,  # Ensure it's set
            "entity_relevance": row.get("ENTITY_RELEVANCE"),
            "event_relevance": row.get("EVENT_RELEVANCE"),
            "event_similarity_days": row.get("EVENT_SIMILARITY_DAYS"),
            "event_sentiment": row.get("EVENT_SENTIMENT"),
            "document_sentiment": row.get("DOCUMENT_SENTIMENT"),
            "category": row.get("CATEGORY"),
            "topic": row.get("TOPIC"),
            "group": group_val,
            "type": type_val,
            "sub_type": row.get("SUB_TYPE"),
            "title": row.get("TITLE"),
            "event_text": row.get("EVENT_TEXT"),
        }
        events.append(event)
    
    return events


def pull_tesla_boycott_events(
    use_taxonomy: bool = True,
    taxonomy_categories: List[str] = None,
) -> pd.DataFrame:
    """
    Pull Tesla boycott events from RavenPack.
    
    Args:
        use_taxonomy: Whether to also query by taxonomy categories.
        taxonomy_categories: List of category names. Defaults to common boycott categories.
    
    Returns:
        DataFrame with normalized events.
    """
    # Load config
    search_config = load_search_terms()
    entity_id = search_config["tesla_entity_id"]
    boycott_terms = search_config["boycott_terms"]
    
    if taxonomy_categories is None:
        taxonomy_categories = [
            "boycott",
            "consumer-boycott",
            "protest",
            "demonstration",
            "boycott-threat-target",
        ]
    
    print("=" * 70)
    print("PULLING TESLA BOYCOTT EVENTS FROM RAVENPACK")
    print("=" * 70)
    print()
    print(f"Tesla Entity ID: {entity_id}")
    print(f"Date range: 2024-01-01 to 2026-01-01")
    print()
    
    # Initialize client
    client = RavenPackClient()
    
    # Build search query
    search_query = build_search_query(boycott_terms)
    print(f"Text search query: {search_query[:100]}...")
    print()
    
    # Query 1: Text search
    print("1. Querying by text search (boycott terms)...")
    text_payload = build_text_search_payload(entity_id, search_query)
    
    try:
        text_result = client.json_query(text_payload)
        text_events = normalize_result(text_result, entity_id)
        print(f"   ✅ Found {len(text_events)} events via text search")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        text_events = []
    
    print()
    
    # Query 2: Taxonomy search (optional)
    all_events = text_events.copy()
    
    if use_taxonomy:
        print("2. Querying by taxonomy categories...")
        taxonomy_payload = build_taxonomy_payload(entity_id, taxonomy_categories)
        
        try:
            taxonomy_result = client.json_query(taxonomy_payload)
            taxonomy_events = normalize_result(taxonomy_result, entity_id)
            print(f"   ✅ Found {len(taxonomy_events)} events via taxonomy")
        except Exception as e:
            print(f"   ❌ Error: {e}")
            taxonomy_events = []
        
        # Merge and dedupe by RP_DOCUMENT_ID
        print()
        print("3. Merging and deduplicating...")
        seen_ids: Set[str] = set()
        
        for event in text_events:
            doc_id = event.get("rp_document_id")
            if doc_id:
                seen_ids.add(str(doc_id))
        
        for event in taxonomy_events:
            doc_id = event.get("rp_document_id")
            if doc_id and str(doc_id) not in seen_ids:
                all_events.append(event)
                seen_ids.add(str(doc_id))
        
        print(f"   ✅ Total unique events: {len(all_events)}")
        print(f"      (Text search: {len(text_events)}, Taxonomy: {len(taxonomy_events)}, Unique: {len(all_events)})")
    else:
        print(f"   ✅ Total events: {len(all_events)}")
    
    # Convert to DataFrame
    if all_events:
        df = pd.DataFrame(all_events)
        # Parse timestamp
        df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"])
        df = df.sort_values("timestamp_utc")
    else:
        df = pd.DataFrame()
    
    return df


def main() -> None:
    """Main entry point."""
    # Pull events
    df = pull_tesla_boycott_events(use_taxonomy=True)
    
    if df.empty:
        print()
        print("⚠️  No events found. Check:")
        print("   - Entity ID is correct (DD3BB1 for Tesla)")
        print("   - Date range is valid")
        print("   - API key has access to RavenPack Edge")
        return
    
    # Save outputs
    output_dir = PROJECT_ROOT / "data" / "raw" / "ravenpack"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    csv_path = output_dir / "tesla_boycott_events_2024_2025.csv"
    parquet_path = output_dir / "tesla_boycott_events_2024_2025.parquet"
    
    df.to_csv(csv_path, index=False)
    df.to_parquet(parquet_path, index=False)
    
    print()
    print("=" * 70)
    print("✅ EXPORT COMPLETE")
    print("=" * 70)
    print(f"   CSV: {csv_path}")
    print(f"   Parquet: {parquet_path}")
    print(f"   Total events: {len(df)}")
    print(f"   Date range: {df['timestamp_utc'].min()} to {df['timestamp_utc'].max()}")
    print()
    print("Next step: python scripts/check_tesla_boycott_sample.py")


if __name__ == "__main__":
    main()

