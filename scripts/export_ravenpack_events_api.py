#!/usr/bin/env python3
"""
Export RavenPack events via API for all brands in dim_brand_company.csv.

This script uses the RavenPack Edge API to create a dataset and export events.
It automatically reads entity IDs from config/dim_brand_company.csv, so adding
new brands (like Tesla) just requires updating the CSV with a valid rp_entity_id.
"""

from __future__ import annotations

import sys
import time
import json
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import requests
from boycott_risk.config import get_secrets
from boycott_risk.features.merge_panels import load_dim_brand_company

BASE_URL = "https://api-edge.ravenpack.com/1.0"

def get_output_path(end_date: str = None) -> Path:
    """Get output path based on end date."""
    from datetime import datetime
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    year = end_date[:4]
    return PROJECT_ROOT / "data" / "raw" / "ravenpack" / f"events_all_brands_2019_{year}.csv"


def load_entity_ids() -> list[str]:
    """
    Load RavenPack entity IDs from dim_brand_company.csv.
    
    Returns list of entity IDs, excluding any that are "TBD" or empty.
    """
    dim = load_dim_brand_company()
    
    # Filter to rows with valid rp_entity_id
    # Convert to string and strip for comparison
    dim["rp_entity_id_str"] = dim["rp_entity_id"].astype(str).str.strip()
    valid = dim[
        dim["rp_entity_id"].notna() 
        & (dim["rp_entity_id_str"] != "TBD")
        & (dim["rp_entity_id_str"] != "")
        & (dim["rp_entity_id_str"] != "nan")
    ].copy()
    dim = dim.drop(columns=["rp_entity_id_str"])
    
    entity_ids = valid["rp_entity_id"].unique().tolist()
    
    print(f"Loaded {len(entity_ids)} entity IDs from dim_brand_company.csv:")
    for _, row in valid.iterrows():
        print(f"  {row['brand']}: {row['rp_entity_id']}")
    
    return entity_ids


def create_dataset(api_key: str, entity_ids: list[str], end_date: str = None) -> str:
    """
    Create a RavenPack dataset for all brands in dim_brand_company.csv.
    
    Args:
        api_key: RavenPack API key
        entity_ids: List of entity IDs to include
        end_date: End date for dataset (YYYY-MM-DD). Defaults to today.
    """
    from datetime import datetime
    
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    url = f"{BASE_URL}/datasets"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "name": f"Boycott Project Events 2019-{end_date[:4]}",
        "product": "EDGE",
        "frequency": "granular",
        "filters": {
            "and": [
                {"rp_entity_id": {"in": entity_ids}},
                {"entity_relevance": {"gte": 90}},
                {"event_relevance": {"gte": 70}},
                {"entity_type": {"eq": "COMP"}}
            ]
        }
    }
    
    print("Creating RavenPack dataset...")
    print(f"  Entities: {len(entity_ids)}")
    print(f"  Date range: 2019-01-01 to {end_date}")
    print()
    
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    result = response.json()
    dataset_uuid = result.get("dataset_uuid") or result.get("uuid")
    
    if not dataset_uuid:
        raise RuntimeError(f"Failed to create dataset. Response: {result}")
    
    print(f"✓ Dataset created: {dataset_uuid}")
    return dataset_uuid


def request_datafile(api_key: str, dataset_uuid: str, end_date: str = None) -> str:
    """
    Request a datafile for the dataset.
    
    Args:
        api_key: RavenPack API key
        dataset_uuid: Dataset UUID
        end_date: End date for datafile (YYYY-MM-DD). Defaults to today.
    """
    from datetime import datetime
    
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    url = f"{BASE_URL}/datafile/{dataset_uuid}"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    payload = {
        "start_date": "2019-01-01 00:00:00",
        "end_date": f"{end_date} 23:59:59",
        "time_zone": "UTC"
    }
    
    print("Requesting datafile...")
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    result = response.json()
    job_token = result.get("token")
    
    if not job_token:
        raise RuntimeError(f"Failed to create datafile request. Response: {result}")
    
    print(f"✓ Datafile job created: {job_token}")
    return job_token


def poll_job_status(api_key: str, job_token: str, max_wait: int = 300) -> dict:
    """Poll job status until complete."""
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
        download_url = status.get("url", "")
        
        # Debug: show full response on first poll
        if time.time() - start_time < 10:
            print(f"  Response keys: {list(status.keys())}")
        
        if size and isinstance(size, (int, float)):
            print(f"  Status: {state} (size: {size:,} bytes)")
        else:
            print(f"  Status: {state or 'processing'}")
        
        if state == "completed" and download_url:
            print(f"✓ Job completed. Download URL ready.")
            return status
        elif state in ("failed", "error"):
            raise RuntimeError(f"Job failed: {status}")
        
        time.sleep(5)
    
    raise TimeoutError(f"Job did not complete within {max_wait} seconds")


def download_datafile(api_key: str, download_url: str, output_path: Path) -> None:
    """Download the datafile to CSV."""
    headers = {"API_KEY": api_key}
    
    print(f"Downloading to {output_path}...")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    response = requests.get(download_url, headers=headers, stream=True, timeout=300)
    response.raise_for_status()
    
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB chunks
            if chunk:
                f.write(chunk)
    
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"✓ Downloaded: {size_mb:.1f} MB")


def main() -> None:
    """Main export workflow."""
    print("=" * 70)
    print("RAVENPACK EVENTS EXPORT VIA API")
    print("=" * 70)
    print()
    
    # Get API key
    secrets = get_secrets()
    api_key = secrets.get("rp_api_key") or ""
    
    if not api_key:
        raise RuntimeError(
            "RP_API_KEY not found in .env\n"
            "Please set RP_API_KEY in .env file"
        )
    
    try:
        # Load entity IDs from config
        entity_ids = load_entity_ids()
        
        if not entity_ids:
            raise RuntimeError(
                "No valid entity IDs found in dim_brand_company.csv. "
                "Make sure rp_entity_id column has valid values (not 'TBD' or empty)."
            )
        
        # Get end date (defaults to today)
        from datetime import datetime
        end_date = datetime.now().strftime("%Y-%m-%d")
        output_path = get_output_path(end_date)
        
        print(f"Exporting data through {end_date}")
        print(f"Output file: {output_path.name}")
        print()
        
        # Step 1: Create dataset
        dataset_uuid = create_dataset(api_key, entity_ids, end_date=end_date)
        
        # Step 2: Request datafile
        job_token = request_datafile(api_key, dataset_uuid, end_date=end_date)
        
        # Step 3: Poll until ready
        job_status = poll_job_status(api_key, job_token)
        
        # Step 4: Download
        download_url = job_status.get("url")
        if download_url:
            download_datafile(api_key, download_url, output_path)
            print()
            print("=" * 70)
            print("✓ Export complete!")
            print(f"  File: {output_path}")
            print()
            print("Next steps:")
            print("  1. python scripts/check_events_csv.py")
            print("  2. python scripts/load_ravenpack_events_from_csv.py")
        else:
            print("⚠️  No download URL in job status")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

