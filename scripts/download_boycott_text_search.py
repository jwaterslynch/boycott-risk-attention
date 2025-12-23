#!/usr/bin/env python3
"""
Download boycott events from text search query and compare with entity-based export.

This downloads the full records from the text search query that found ~30 events
and compares them with the existing entity-based export to see what we missed.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from datetime import datetime

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import requests
from boycott_risk.config import get_secrets
from boycott_risk.features.merge_panels import load_dim_brand_company

BASE_URL = "https://api-edge.ravenpack.com/1.0"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "ravenpack_boycott_text_search.csv"
EXISTING_EXPORT = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"

# Boycott keywords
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


def get_api_key() -> str:
    """Get RavenPack API key."""
    secrets = get_secrets()
    api_key = secrets.get("rp_api_key") or ""
    if not api_key:
        raise RuntimeError("RP_API_KEY not found in .env")
    return api_key


def build_search_query(terms: list[str]) -> str:
    """Build OR query for text search."""
    quoted_terms = [f'"{term}"' for term in terms]
    return " OR ".join(quoted_terms)


def create_dataset(api_key: str, entity_ids: list[str], search_query: str) -> str:
    """Create dataset with text search."""
    url = f"{BASE_URL}/datasets"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "name": f"Boycott Text Search {datetime.now().strftime('%Y%m%d')}",
        "product": "EDGE",
        "frequency": "granular",
        "filters": {
            "and": [
                {"rp_entity_id": {"in": entity_ids}},
                {"entity_relevance": {"gte": 90}},
                {"event_relevance": {"gte": 70}},
                {"document": {"$search": search_query}},
            ]
        }
    }
    
    print("Creating dataset...", end=" ", flush=True)
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()
    dataset_uuid = result.get("dataset_uuid") or result.get("uuid")
    print(f"✓ {dataset_uuid}")
    return dataset_uuid


def request_datafile(api_key: str, dataset_uuid: str, start_date: str, end_date: str) -> str:
    """Request datafile."""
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
    
    print("Requesting datafile...", end=" ", flush=True)
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    result = response.json()
    job_token = result.get("token")
    print(f"✓ {job_token}")
    return job_token


def poll_job_status(api_key: str, job_token: str, max_wait: int = 300) -> dict:
    """Poll until complete."""
    url = f"{BASE_URL}/jobs/{job_token}"
    headers = {"API_KEY": api_key}
    
    print("Polling job status...")
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        status = response.json()
        state = status.get("state", status.get("status", "")).lower()
        size = status.get("size") or 0
        
        if size and isinstance(size, (int, float)):
            print(f"  Status: {state} (size: {size:,} bytes)")
        else:
            print(f"  Status: {state or 'processing'}...")
        
        if state == "completed" and status.get("url"):
            print("✓ Job completed")
            return status
        elif state in ("failed", "error"):
            raise RuntimeError(f"Job failed: {status}")
        
        time.sleep(5)
    
    raise TimeoutError(f"Job did not complete within {max_wait} seconds")


def download_datafile(api_key: str, download_url: str, output_path: Path) -> pd.DataFrame:
    """Download and parse CSV."""
    headers = {"API_KEY": api_key}
    
    print(f"Downloading to {output_path.name}...", end=" ", flush=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    response = requests.get(download_url, headers=headers, stream=True, timeout=300)
    response.raise_for_status()
    
    # Download to file
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB chunks
            if chunk:
                f.write(chunk)
    
    # Read into DataFrame
    df = pd.read_csv(output_path, low_memory=False)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"✓ {len(df):,} events ({size_mb:.1f} MB)")
    return df


def compare_with_existing(text_search_df: pd.DataFrame, existing_path: Path) -> dict:
    """Compare text search results with existing export."""
    print("\n" + "=" * 70)
    print("COMPARING WITH EXISTING EXPORT")
    print("=" * 70)
    print()
    
    if not existing_path.exists():
        print(f"⚠️  Existing export not found: {existing_path}")
        return {
            "existing_count": 0,
            "overlap_count": 0,
            "text_search_only": len(text_search_df),
            "overlap_pct": 0.0,
        }
    
    print(f"Loading existing export...", end=" ", flush=True)
    existing_df = pd.read_csv(existing_path, low_memory=False)
    print(f"✓ {len(existing_df):,} events")
    print()
    
    # Try to match on RP_DOCUMENT_ID if available
    if "RP_DOCUMENT_ID" in text_search_df.columns and "RP_DOCUMENT_ID" in existing_df.columns:
        text_ids = set(text_search_df["RP_DOCUMENT_ID"].dropna().astype(str))
        existing_ids = set(existing_df["RP_DOCUMENT_ID"].dropna().astype(str))
        
        overlap = text_ids & existing_ids
        text_only = text_ids - existing_ids
        
        print(f"Text search events: {len(text_ids):,}")
        print(f"Existing export events: {len(existing_ids):,}")
        print(f"Overlap (same RP_DOCUMENT_ID): {len(overlap):,}")
        print(f"Text search only: {len(text_only):,}")
        print()
        
        overlap_pct = 100 * len(overlap) / len(text_ids) if len(text_ids) > 0 else 0
        print(f"Overlap percentage: {overlap_pct:.1f}%")
        print()
        
        return {
            "existing_count": len(existing_ids),
            "overlap_count": len(overlap),
            "text_search_only": len(text_only),
            "overlap_pct": overlap_pct,
            "text_only_ids": list(text_only)[:10],  # Sample
        }
    else:
        print("⚠️  RP_DOCUMENT_ID not found in one or both files")
        print("   Cannot do exact matching - will need manual comparison")
        return {
            "existing_count": len(existing_df),
            "overlap_count": None,
            "text_search_only": None,
            "overlap_pct": None,
        }


def show_sample_headlines(df: pd.DataFrame, n: int = 10):
    """Show sample headlines."""
    print("=" * 70)
    print(f"SAMPLE HEADLINES ({n} events)")
    print("=" * 70)
    print()
    
    # Get title/headline column
    title_col = None
    for col in ["TITLE", "HEADLINE", "title", "headline"]:
        if col in df.columns:
            title_col = col
            break
    
    if not title_col:
        print("⚠️  No title/headline column found")
        return
    
    # Get date column
    date_col = None
    for col in ["TIMESTAMP_UTC", "timestamp_utc", "DATE", "date"]:
        if col in df.columns:
            date_col = col
            break
    
    # Get entity column
    entity_col = None
    for col in ["ENTITY_NAME", "entity_name", "BRAND", "brand"]:
        if col in df.columns:
            entity_col = col
            break
    
    # Sample
    sample = df.head(n).copy()
    
    for idx, (_, row) in enumerate(sample.iterrows(), 1):
        print(f"{idx}. ", end="")
        if date_col:
            date_str = str(row[date_col])[:10] if pd.notna(row[date_col]) else "N/A"
            print(f"[{date_str}] ", end="")
        if entity_col:
            entity_str = str(row[entity_col])[:20] if pd.notna(row[entity_col]) else "N/A"
            print(f"{entity_str:20s} - ", end="")
        title = str(row[title_col]) if pd.notna(row[title_col]) else "N/A"
        if len(title) > 80:
            title = title[:77] + "..."
        print(title)
    print()


def main():
    """Download and analyze boycott text search results."""
    print("=" * 70)
    print("DOWNLOAD BOYCOTT TEXT SEARCH RESULTS")
    print("=" * 70)
    print()
    
    api_key = get_api_key()
    
    # Load entity IDs
    dim = load_dim_brand_company()
    entity_ids = []
    for _, row in dim.iterrows():
        if pd.notna(row.get("rp_entity_id")) and str(row["rp_entity_id"]).strip() not in ("", "TBD", "nan"):
            entity_ids.append(str(row["rp_entity_id"]).strip())
    
    print(f"Entity IDs: {len(entity_ids)}")
    print()
    
    # Build search query
    search_query = build_search_query(BOYCOTT_KEYWORDS)
    print(f"Search query: {search_query[:100]}...")
    print()
    
    # Date range
    start_date = "2023-10-01"
    end_date = "2024-06-30"
    print(f"Date range: {start_date} to {end_date}")
    print()
    
    # Create dataset
    dataset_uuid = create_dataset(api_key, entity_ids, search_query)
    
    # Request datafile
    job_token = request_datafile(api_key, dataset_uuid, start_date, end_date)
    
    # Poll until ready
    job_status = poll_job_status(api_key, job_token)
    
    # Download
    download_url = job_status.get("url")
    if not download_url:
        raise RuntimeError("No download URL in job status")
    
    df = download_datafile(api_key, download_url, OUTPUT_FILE)
    
    print()
    print(f"✓ Downloaded {len(df):,} events")
    print(f"  Saved to: {OUTPUT_FILE}")
    print()
    
    # Show sample headlines
    show_sample_headlines(df, n=10)
    
    # Compare with existing export
    comparison = compare_with_existing(df, EXISTING_EXPORT)
    
    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print(f"Text search events: {len(df):,}")
    if comparison.get("overlap_count") is not None:
        print(f"Events in existing export: {comparison['overlap_count']:,} ({comparison['overlap_pct']:.1f}%)")
        print(f"Events only in text search: {comparison['text_search_only']:,}")
    print()
    print("Next steps:")
    print("  1. Review sample headlines above")
    print("  2. Check CSV file for full details")
    print("  3. Compare with entity-based export to understand differences")
    print()


if __name__ == "__main__":
    main()

