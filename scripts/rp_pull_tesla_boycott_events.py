#!/usr/bin/env python3
"""
Pull Tesla boycott-related events from RavenPack Edge API using dataset approach.

This version uses the dataset/datafile API (like export_ravenpack_events_api.py)
which is more reliable than the /json endpoint.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Set

import pandas as pd
import yaml
import requests

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from boycott_risk.config import get_secrets
from rp_utils import RavenPackClient

BASE_URL = "https://api-edge.ravenpack.com/1.0"


def load_search_terms(config_path: Path = None) -> Dict[str, Any]:
    """Load search terms from YAML config."""
    if config_path is None:
        config_path = PROJECT_ROOT / "config" / "search_terms_tesla_boycott.yaml"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Search terms config not found: {config_path}")
    
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def build_search_query(terms: List[str]) -> str:
    """Build a RavenPack $SEARCH query from a list of terms."""
    quoted_terms = []
    for term in terms:
        if " " in term:
            quoted_terms.append(f'"{term}"')
        else:
            quoted_terms.append(term)
    return " OR ".join(quoted_terms)


def create_dataset_via_api(api_key: str, payload: Dict[str, Any]) -> str:
    """Create a RavenPack dataset and return dataset UUID."""
    url = f"{BASE_URL}/datasets"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    result = response.json()
    dataset_uuid = result.get("dataset_uuid") or result.get("uuid")
    
    if not dataset_uuid:
        raise RuntimeError(f"Failed to create dataset. Response: {result}")
    
    return dataset_uuid


def request_datafile_via_api(api_key: str, dataset_uuid: str, start_date: str, end_date: str) -> str:
    """Request a datafile for the dataset and return job token."""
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
    
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    result = response.json()
    job_token = result.get("token")
    
    if not job_token:
        raise RuntimeError(f"Failed to create datafile request. Response: {result}")
    
    return job_token


def poll_job_status(api_key: str, job_token: str, max_wait: int = 300) -> Dict[str, Any]:
    """Poll job status until complete."""
    url = f"{BASE_URL}/jobs/{job_token}"
    headers = {"API_KEY": api_key}
    
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        
        status = response.json()
        state = status.get("state", status.get("status", "")).lower()
        size = status.get("size") or 0
        download_url = status.get("url", "")
        
        if size and isinstance(size, (int, float)):
            print(f"  Status: {state} (size: {size:,} bytes)")
        else:
            print(f"  Status: {state or 'processing'}...")
        
        if state == "completed" and download_url:
            return status
        elif state in ("failed", "error"):
            raise RuntimeError(f"Job failed: {status}")
        
        time.sleep(5)
    
    raise TimeoutError(f"Job did not complete within {max_wait} seconds")


def download_datafile(api_key: str, download_url: str) -> pd.DataFrame:
    """Download datafile and return as DataFrame."""
    headers = {"API_KEY": api_key}
    
    print("  Downloading datafile...")
    response = requests.get(download_url, headers=headers, stream=True, timeout=300)
    response.raise_for_status()
    
    # Read into memory
    import io
    content = b""
    for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB chunks
        if chunk:
            content += chunk
    
    # Parse CSV
    df = pd.read_csv(io.StringIO(content.decode('utf-8')))
    return df


def normalize_ravenpack_df(df: pd.DataFrame, entity_id: str) -> pd.DataFrame:
    """Normalize RavenPack CSV columns to our schema."""
    # Map column names (RavenPack uses uppercase)
    column_map = {
        "TIMESTAMP_UTC": "timestamp_utc",
        "RP_DOCUMENT_ID": "rp_document_id",
        "RP_SOURCE_ID": "rp_source_id",
        "RP_PROVIDER_ID": "rp_provider_id",
        "RP_ENTITY_ID": "rp_entity_id",
        "ENTITY_RELEVANCE": "entity_relevance",
        "EVENT_RELEVANCE": "event_relevance",
        "EVENT_SIMILARITY_DAYS": "event_similarity_days",
        "EVENT_SENTIMENT": "event_sentiment",
        "DOCUMENT_SENTIMENT": "document_sentiment",
        "CATEGORY": "category",
        "TOPIC": "topic",
        "GROUP": "group",
        "TYPE": "type",
        "SUB_TYPE": "sub_type",
        "TITLE": "title",
        "EVENT_TEXT": "event_text",
    }
    
    # Rename columns
    df = df.rename(columns={k: v for k, v in column_map.items() if k in df.columns})
    
    # Ensure entity ID is set
    if "rp_entity_id" in df.columns:
        df["rp_entity_id"] = entity_id
    
    # Parse timestamp
    if "timestamp_utc" in df.columns:
        df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"])
    
    return df


def pull_tesla_boycott_events(
    use_taxonomy: bool = True,
    taxonomy_categories: List[str] = None,
    start_date: str = "2024-01-01",
    end_date: str = "2026-01-01",
) -> pd.DataFrame:
    """Pull Tesla boycott events using dataset API."""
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
    print(f"Date range: {start_date} to {end_date}")
    print()
    
    # Get API key
    secrets = get_secrets()
    api_key = secrets.get("rp_api_key", "")
    if not api_key:
        raise RuntimeError("RP_API_KEY not found in .env")
    
    # Build search query
    search_query = build_search_query(boycott_terms)
    print(f"Text search query: {search_query[:100]}...")
    print()
    
    all_dfs = []
    seen_doc_ids: Set[str] = set()
    
    # Query 1: Text search
    print("1. Creating dataset for text search...")
    text_payload = {
        "name": f"Tesla Boycott Text Search {datetime.now().strftime('%Y%m%d')}",
        "product": "EDGE",
        "frequency": "granular",
        "filters": {
            "and": [
                {"rp_entity_id": {"in": [entity_id]}},
                {"entity_relevance": {"gte": 90}},
                {"event_relevance": {"gte": 70}},
                {"document": {"$search": search_query}},
            ]
        }
    }
    
    try:
        dataset_uuid = create_dataset_via_api(api_key, text_payload)
        print(f"   ✅ Dataset created: {dataset_uuid}")
        
        job_token = request_datafile_via_api(api_key, dataset_uuid, start_date, end_date)
        print(f"   ✅ Datafile job: {job_token}")
        
        status = poll_job_status(api_key, job_token)
        df_text = download_datafile(api_key, status["url"])
        df_text = normalize_ravenpack_df(df_text, entity_id)
        
        print(f"   ✅ Found {len(df_text)} events via text search")
        all_dfs.append(df_text)
        
        # Track document IDs
        if "rp_document_id" in df_text.columns:
            seen_doc_ids.update(df_text["rp_document_id"].astype(str).unique())
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    
    # Query 2: Taxonomy search
    if use_taxonomy:
        print("2. Creating dataset for taxonomy search...")
        taxonomy_payload = {
            "name": f"Tesla Boycott Taxonomy {datetime.now().strftime('%Y%m%d')}",
            "product": "EDGE",
            "frequency": "granular",
            "filters": {
                "and": [
                    {"rp_entity_id": {"in": [entity_id]}},
                    {"entity_relevance": {"gte": 90}},
                    {"event_relevance": {"gte": 70}},
                    {"category": {"in": taxonomy_categories}},
                ]
            }
        }
        
        try:
            dataset_uuid = create_dataset_via_api(api_key, taxonomy_payload)
            print(f"   ✅ Dataset created: {dataset_uuid}")
            
            job_token = request_datafile_via_api(api_key, dataset_uuid, start_date, end_date)
            print(f"   ✅ Datafile job: {job_token}")
            
            status = poll_job_status(api_key, job_token)
            df_tax = download_datafile(api_key, status["url"])
            df_tax = normalize_ravenpack_df(df_tax, entity_id)
            
            print(f"   ✅ Found {len(df_tax)} events via taxonomy")
            
            # Dedupe
            if "rp_document_id" in df_tax.columns:
                df_tax = df_tax[~df_tax["rp_document_id"].astype(str).isin(seen_doc_ids)]
                print(f"   ✅ After deduplication: {len(df_tax)} new events")
                all_dfs.append(df_tax)
        except Exception as e:
            print(f"   ❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    # Combine
    if all_dfs:
        df = pd.concat(all_dfs, ignore_index=True)
        df = df.sort_values("timestamp_utc")
        print()
        print(f"✅ Total unique events: {len(df)}")
    else:
        df = pd.DataFrame()
    
    return df


def main() -> None:
    """Main entry point."""
    df = pull_tesla_boycott_events(use_taxonomy=True)
    
    if df.empty:
        print()
        print("⚠️  No events found.")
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

