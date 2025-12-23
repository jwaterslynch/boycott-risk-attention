#!/usr/bin/env python3
"""
Helper script to look up Tesla's RavenPack entity ID using the entity-mapping API.

This will query RavenPack Edge API to find the rp_entity_id for Tesla (TSLA).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

load_dotenv()

def lookup_tesla_entity_id() -> str | None:
    """
    Look up Tesla's RavenPack entity ID using the ticker TSLA.
    
    Returns:
        rp_entity_id if found, None otherwise.
    """
    api_key = os.getenv("RP_API_KEY")
    if not api_key:
        print("ERROR: RP_API_KEY not found in environment. Set it in .env file.")
        return None
    
    base_url = "https://api-edge.ravenpack.com/1.0"
    headers = {
        "API_KEY": api_key,
        "Content-Type": "application/json"
    }
    
    # Query for TSLA ticker - try different formats
    mapping_url = f"{base_url}/entity-mapping"
    
    # Try format 1: TICKER without country
    formats_to_try = [
        {"type": "TICKER", "value": "TSLA"},
        {"type": "TICKER", "value": "TSLA", "country": "US"},
        {"type": "ISIN", "value": "US88160R1014"},  # Tesla's ISIN from dim_brand_company
        {"type": "RIC", "value": "TSLA.O"},
    ]
    
    for identifier in formats_to_try:
        mapping_data = {"identifiers": [identifier]}
        
        try:
            print(f"  Trying format: {identifier}...")
            response = requests.post(
                mapping_url,
                headers=headers,
                json=mapping_data,
                timeout=30
            )
            response.raise_for_status()
            
            mappings = response.json().get("mappings", [])
            if mappings:
                entity_id = mappings[0].get("rp_entity_id")
                entity_name = mappings[0].get("entity_name", "Unknown")
                print(f"✓ Found Tesla entity:")
                print(f"  Entity Name: {entity_name}")
                print(f"  RP Entity ID: {entity_id}")
                print(f"  Used format: {identifier}")
                return entity_id
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None:
                if e.response.status_code == 400:
                    # Try next format
                    continue
                else:
                    print(f"  ✗ Format {identifier} failed: {e.response.status_code}")
            else:
                print(f"  ✗ Format {identifier} failed: {e}")
    
    print("✗ No mapping found for TSLA with any format")
    return None


def update_dim_brand_company(entity_id: str) -> None:
    """
    Update dim_brand_company.csv with Tesla's entity ID.
    """
    csv_path = PROJECT_ROOT / "config" / "dim_brand_company.csv"
    
    import pandas as pd
    df = pd.read_csv(csv_path)
    
    # Update Tesla row
    mask = df["brand"] == "tesla"
    if mask.any():
        df.loc[mask, "rp_entity_id"] = entity_id
        df.to_csv(csv_path, index=False)
        print(f"\n✓ Updated {csv_path} with Tesla entity ID: {entity_id}")
    else:
        print(f"\n✗ Tesla row not found in {csv_path}")


if __name__ == "__main__":
    print("Looking up Tesla's RavenPack entity ID...")
    print("=" * 60)
    
    entity_id = lookup_tesla_entity_id()
    
    if entity_id:
        print("\n" + "=" * 60)
        update_choice = input("\nUpdate dim_brand_company.csv with this entity ID? (y/n): ")
        if update_choice.lower() == "y":
            update_dim_brand_company(entity_id)
        else:
            print(f"\nEntity ID found: {entity_id}")
            print("You can manually update config/dim_brand_company.csv")
    else:
        print("\nCould not find Tesla entity ID. You may need to:")
        print("1. Check your RP_API_KEY is set correctly")
        print("2. Verify Tesla's ticker in RavenPack")
        print("3. Manually look up the entity ID in RavenPack Edge")

