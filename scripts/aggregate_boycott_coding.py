#!/usr/bin/env python3
"""Aggregate coded boycott text samples back to event level."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Aggregate coded samples to event level."""
    print("=" * 70)
    print("AGGREGATING BOYCOTT CODING TO EVENT LEVEL")
    print("=" * 70)
    print()
    
    # Load coded template
    template_path = PROJECT_ROOT / "data" / "processed" / "boycott_text_coding_template.csv"
    
    if not template_path.exists():
        raise FileNotFoundError(
            f"Coding template not found: {template_path}\n"
            "Run: python scripts/build_boycott_coding_template.py"
        )
    
    print(f"Loading coded template: {template_path}...")
    samples = pd.read_csv(template_path)
    print(f"  Loaded {len(samples)} samples")
    print()
    
    # Check if coding columns exist and have values
    coding_cols = ["theme_primary", "ideology", "trigger_type"]
    missing_cols = [col for col in coding_cols if col not in samples.columns]
    
    if missing_cols:
        raise ValueError(
            f"Missing coding columns: {missing_cols}\n"
            "Make sure you've added coding columns to the template."
        )
    
    # Count non-empty codings
    coded = samples[
        samples["theme_primary"].notna() & (samples["theme_primary"] != "")
    ]
    print(f"  Samples with theme_primary coded: {len(coded)} / {len(samples)}")
    
    if len(coded) == 0:
        print("\n⚠️  WARNING: No samples have been coded yet!")
        print("   Please fill in theme_primary, ideology, and trigger_type columns.")
        return
    
    # Load event-level data
    events_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_all_brands.parquet"
    
    if not events_path.exists():
        raise FileNotFoundError(
            f"Events file not found: {events_path}\n"
            "Run: python scripts/build_boycott_events_all_brands.py"
        )
    
    print(f"\nLoading events: {events_path}...")
    events = pd.read_parquet(events_path)
    print(f"  Loaded {len(events)} brand-weeks")
    print()
    
    # Aggregate coded samples to event level
    print("Aggregating coded samples to event level...")
    
    # Ensure week_start is date type for merging
    samples["week_start"] = pd.to_datetime(samples["week_start"]).dt.date
    events["week_start"] = pd.to_datetime(events["week_start"]).dt.date
    
    # Filter to coded samples only
    coded_samples = samples[
        samples["theme_primary"].notna() & (samples["theme_primary"] != "")
    ].copy()
    
    if len(coded_samples) == 0:
        print("  No coded samples found. Exiting.")
        return
    
    # Aggregate by (brand, week_start)
    aggregates = []
    
    for (brand, week_start), group in coded_samples.groupby(["brand", "week_start"]):
        n_samples = len(group)
        
        agg_row = {
            "brand": brand,
            "week_start": week_start,
            "n_samples": n_samples,
        }
        
        # For each coding column, compute mode and mode_share
        for col in coding_cols:
            if col in group.columns:
                # Get non-empty values
                values = group[col].dropna()
                values = values[values != ""]
                
                if len(values) > 0:
                    mode = values.mode()
                    if len(mode) > 0:
                        mode_val = mode.iloc[0]
                        mode_count = (values == mode_val).sum()
                        mode_share = mode_count / len(values)
                        
                        agg_row[f"{col}_mode"] = mode_val
                        agg_row[f"{col}_mode_share"] = mode_share
                        agg_row[f"{col}_n_unique"] = values.nunique()
                    else:
                        agg_row[f"{col}_mode"] = None
                        agg_row[f"{col}_mode_share"] = 0.0
                        agg_row[f"{col}_n_unique"] = 0
                else:
                    agg_row[f"{col}_mode"] = None
                    agg_row[f"{col}_mode_share"] = 0.0
                    agg_row[f"{col}_n_unique"] = 0
            else:
                agg_row[f"{col}_mode"] = None
                agg_row[f"{col}_mode_share"] = 0.0
                agg_row[f"{col}_n_unique"] = 0
        
        # Optionally, add distribution counts for theme_primary
        if "theme_primary" in group.columns:
            theme_counts = group["theme_primary"].value_counts().to_dict()
            for theme, count in theme_counts.items():
                if theme and theme != "":
                    agg_row[f"theme_primary_{theme}_count"] = count
        
        aggregates.append(agg_row)
    
    aggregates_df = pd.DataFrame(aggregates)
    print(f"  Aggregated {len(aggregates_df)} events with coding")
    print()
    
    # Merge back to events
    print("Merging coding aggregates to events...")
    events_coded = events.merge(
        aggregates_df,
        on=["brand", "week_start"],
        how="left",
    )
    
    # Fill missing coding columns with None/0
    for col in aggregates_df.columns:
        if col not in ["brand", "week_start"]:
            if col.endswith("_mode"):
                events_coded[col] = events_coded[col].fillna("")
            elif col.endswith("_share") or col.endswith("_count") or col.endswith("_n_unique"):
                events_coded[col] = events_coded[col].fillna(0)
            else:
                events_coded[col] = events_coded[col].fillna(0)
    
    # Save output
    output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    parquet_path = output_dir / "boycott_events_coded.parquet"
    csv_path = output_dir / "boycott_events_coded.csv"
    
    events_coded.to_parquet(parquet_path, index=False)
    events_coded.to_csv(csv_path, index=False)
    
    print()
    print("=" * 70)
    print("AGGREGATION COMPLETE")
    print("=" * 70)
    print(f"\nSaved to:")
    print(f"  {parquet_path}")
    print(f"  {csv_path}")
    print()
    print(f"Total events: {len(events_coded)}")
    print(f"Events with coding: {events_coded['n_samples'].notna().sum()}")
    print()
    
    # Show summary
    if events_coded["n_samples"].notna().sum() > 0:
        print("Coding summary:")
        coded_events = events_coded[events_coded["n_samples"].notna()]
        
        print(f"\n  Theme_primary distribution:")
        theme_counts = coded_events["theme_primary_mode"].value_counts()
        for theme, count in theme_counts.head(10).items():
            if theme:
                print(f"    {theme}: {count}")
        
        print(f"\n  Ideology distribution:")
        ideology_counts = coded_events["ideology_mode"].value_counts()
        for ideology, count in ideology_counts.items():
            if ideology:
                print(f"    {ideology}: {count}")
        
        print(f"\n  Trigger_type distribution:")
        trigger_counts = coded_events["trigger_type_mode"].value_counts()
        for trigger, count in trigger_counts.items():
            if trigger:
                print(f"    {trigger}: {count}")


if __name__ == "__main__":
    main()

