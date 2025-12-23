#!/usr/bin/env python3
"""Quick test script to verify Brandwatch connection works."""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root / "src"))

try:
    from boycott_risk.brandwatch.connect import connect_brandwatch
    from boycott_risk.brandwatch.boycott_panel import load_weekly_panel
    
    print("Testing Brandwatch connection...")
    con = connect_brandwatch()
    print("✓ Connected to Brandwatch database")
    
    print("\nLoading weekly panel...")
    df = load_weekly_panel(con)
    print(f"✓ Loaded weekly panel: {df.shape}")
    print(f"\nFirst few rows:")
    print(df.head())
    
    print("\n✓ All tests passed!")
    
except FileNotFoundError as e:
    print(f"✗ Error: {e}")
    print("\nPlease create config/paths.yaml with your Brandwatch database path.")
    print("You can copy config/paths.example.yaml to config/paths.yaml and update it.")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

