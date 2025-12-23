#!/usr/bin/env python3
"""
Helper script to update Tesla's RavenPack entity ID in dim_brand_company.csv.

Usage:
    python scripts/update_tesla_entity_id.py <entity_id>
    
Or run interactively:
    python scripts/update_tesla_entity_id.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "config" / "dim_brand_company.csv"


def update_tesla_entity_id(entity_id: str) -> None:
    """
    Update Tesla's rp_entity_id in dim_brand_company.csv.
    
    Args:
        entity_id: The RavenPack entity ID (e.g., "A1B2C3")
    """
    if not entity_id or not entity_id.strip():
        raise ValueError("Entity ID cannot be empty")
    
    entity_id = entity_id.strip().upper()
    
    # Validate format (RavenPack entity IDs are typically 6 alphanumeric characters)
    if len(entity_id) != 6 or not entity_id.isalnum():
        print(f"⚠️  Warning: Entity ID '{entity_id}' doesn't match typical format (6 alphanumeric chars)")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Load config
    df = pd.read_csv(CONFIG_PATH)
    
    # Find Tesla row
    tesla_mask = df["brand"].str.lower() == "tesla"
    if not tesla_mask.any():
        raise ValueError("Tesla not found in dim_brand_company.csv")
    
    # Update
    old_id = df.loc[tesla_mask, "rp_entity_id"].iloc[0]
    df.loc[tesla_mask, "rp_entity_id"] = entity_id
    
    # Save
    df.to_csv(CONFIG_PATH, index=False)
    
    print(f"✓ Updated Tesla's rp_entity_id in {CONFIG_PATH}")
    print(f"  Old: {old_id}")
    print(f"  New: {entity_id}")
    print()
    print("Next steps:")
    print("  1. Run: python scripts/export_ravenpack_events_api.py")
    print("     (Tesla will now be included automatically)")


def main() -> None:
    """Main entry point."""
    if len(sys.argv) > 1:
        # Entity ID provided as argument
        entity_id = sys.argv[1]
        update_tesla_entity_id(entity_id)
    else:
        # Interactive mode
        print("=" * 60)
        print("UPDATE TESLA RAVENPACK ENTITY ID")
        print("=" * 60)
        print()
        print("To find Tesla's entity ID:")
        print("  1. Log into RavenPack Edge web interface")
        print("  2. Search for 'Tesla' or ticker 'TSLA'")
        print("  3. Copy the 6-character entity ID (e.g., A1B2C3)")
        print()
        
        entity_id = input("Enter Tesla's RavenPack entity ID: ").strip()
        
        if entity_id:
            update_tesla_entity_id(entity_id)
        else:
            print("No entity ID provided. Exiting.")


if __name__ == "__main__":
    main()

