#!/usr/bin/env python3
"""Plot boycott themes, ideologies, and triggers."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from boycott_risk.config import PROJECT_ROOT

# Set style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)


def main():
    """Create theme/ideology visualizations."""
    print("=" * 70)
    print("PLOTTING BOYCOTT THEMES AND IDEOLOGIES")
    print("=" * 70)
    print()
    
    # Load coded events
    coded_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_coded.parquet"
    
    if not coded_path.exists():
        print(f"⚠️  Coded events not found: {coded_path}")
        print("   Run: python scripts/aggregate_boycott_coding.py")
        return
    
    events = pd.read_parquet(coded_path)
    
    # Filter to coded events
    coded_events = events[
        events["theme_primary_mode"].notna() & (events["theme_primary_mode"] != "")
    ].copy()
    
    if len(coded_events) == 0:
        print("⚠️  No events have been coded yet.")
        return
    
    print(f"Plotting {len(coded_events)} coded events...")
    print()
    
    # Create output directory
    out_dir = PROJECT_ROOT / "data" / "processed" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Barplot: Events by theme
    print("1. Creating barplot: Events by theme...")
    theme_counts = coded_events["theme_primary_mode"].value_counts()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    theme_counts.plot(kind="bar", ax=ax, color="steelblue")
    ax.set_xlabel("Theme")
    ax.set_ylabel("Number of Events")
    ax.set_title("Boycott Events by Theme")
    ax.tick_params(axis="x", rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(out_dir / "boycott_events_by_theme.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   ✓ Saved {out_dir / 'boycott_events_by_theme.png'}")
    
    # 2. Barplot: Events by ideology
    print("2. Creating barplot: Events by ideology...")
    ideology_counts = coded_events["ideology_mode"].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ideology_counts.plot(kind="bar", ax=ax, color="coral")
    ax.set_xlabel("Ideology")
    ax.set_ylabel("Number of Events")
    ax.set_title("Boycott Events by Ideology")
    ax.tick_params(axis="x", rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(out_dir / "boycott_events_by_ideology.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   ✓ Saved {out_dir / 'boycott_events_by_ideology.png'}")
    
    # 3. Stacked bar: Theme by brand
    print("3. Creating stacked bar: Theme by brand...")
    theme_brand = pd.crosstab(
        coded_events["brand"],
        coded_events["theme_primary_mode"],
    )
    
    fig, ax = plt.subplots(figsize=(12, 6))
    theme_brand.plot(kind="bar", stacked=True, ax=ax, colormap="Set3")
    ax.set_xlabel("Brand")
    ax.set_ylabel("Number of Events")
    ax.set_title("Boycott Events by Theme and Brand")
    ax.legend(title="Theme", bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.tick_params(axis="x", rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(out_dir / "boycott_theme_by_brand.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   ✓ Saved {out_dir / 'boycott_theme_by_brand.png'}")
    
    # 4. Stacked bar: Ideology by brand
    print("4. Creating stacked bar: Ideology by brand...")
    ideology_brand = pd.crosstab(
        coded_events["brand"],
        coded_events["ideology_mode"],
    )
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ideology_brand.plot(kind="bar", stacked=True, ax=ax, colormap="Pastel1")
    ax.set_xlabel("Brand")
    ax.set_ylabel("Number of Events")
    ax.set_title("Boycott Events by Ideology and Brand")
    ax.legend(title="Ideology", bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.tick_params(axis="x", rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(out_dir / "boycott_ideology_by_brand.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"   ✓ Saved {out_dir / 'boycott_ideology_by_brand.png'}")
    
    print()
    print("=" * 70)
    print("PLOTTING COMPLETE")
    print("=" * 70)
    print(f"\nPlots saved to: {out_dir}")


if __name__ == "__main__":
    main()

