#!/usr/bin/env python3
"""Run robustness checks on CAR analysis."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from boycott_risk.models.event_study import (
    build_event_windows,
    compute_car,
    define_event_dates,
    load_returns_panel,
)

from boycott_risk.config import PROJECT_ROOT

# Set style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (14, 8)


def main():
    """Run robustness checks."""
    print("=" * 70)
    print("ROBUSTNESS CHECKS")
    print("=" * 70)
    print()
    
    # Load event list
    print("Loading event list...")
    event_list = define_event_dates(method="first_day")
    print(f"  Events: {len(event_list)}")
    
    # Load returns
    print("Loading returns panel...")
    returns = load_returns_panel()
    print(f"  Returns: {len(returns)} rows")
    print()
    
    results = []
    
    # 1. CAR using ±3 days instead of ±5
    print("1. Computing CAR with ±3 day window...")
    windows_3 = build_event_windows(
        event_list=event_list,
        window_before=3,
        window_after=3,
        returns_panel=returns,
    )
    car_3 = compute_car(windows_3, window_start=-3, window_end=3)
    car_3 = car_3.rename(columns={"car": "car_3d", "car_simple": "car_simple_3d"})
    results.append(("±3 days", car_3))
    print(f"   Events: {len(car_3)}")
    
    # 2. CAR using simple returns (already computed, but verify)
    print("2. Using simple returns (car_simple)...")
    windows_5 = build_event_windows(
        event_list=event_list,
        window_before=5,
        window_after=5,
        returns_panel=returns,
    )
    car_5_simple = compute_car(windows_5, window_start=-5, window_end=5)
    car_5_simple = car_5_simple.rename(
        columns={"car": "car_log", "car_simple": "car_simple_5d"}
    )
    results.append(("Simple returns", car_5_simple))
    print(f"   Events: {len(car_5_simple)}")
    
    # 3. Excluding events with <10 boycott mentions
    print("3. Excluding events with <10 boycott mentions...")
    
    # Load full events to get boycott_mentions
    events_full = pd.read_parquet(
        PROJECT_ROOT / "data" / "processed" / "boycott_events_all_brands.parquet"
    )
    events_full = events_full[events_full["is_boycott_event"]].copy()
    events_full["week_start"] = pd.to_datetime(events_full["week_start"]).dt.date
    
    # Filter to events with >=10 mentions
    events_filtered = events_full[events_full["boycott_mentions"] >= 10].copy()
    event_list_filtered = event_list.merge(
        events_filtered[["brand", "week_start"]],
        on=["brand", "week_start"],
        how="inner",
    )
    
    windows_filtered = build_event_windows(
        event_list=event_list_filtered,
        window_before=5,
        window_after=5,
        returns_panel=returns,
    )
    car_filtered = compute_car(windows_filtered, window_start=-5, window_end=5)
    car_filtered = car_filtered.rename(
        columns={"car": "car_filtered", "car_simple": "car_simple_filtered"}
    )
    results.append(("Filtered (≥10 mentions)", car_filtered))
    print(f"   Events: {len(car_filtered)} (from {len(event_list)} original)")
    print()
    
    # Combine results
    print("Combining results...")
    robustness = event_list[["brand", "week_start"]].copy()
    
    for name, car_df in results:
        robustness = robustness.merge(
            car_df[["brand", "week_start"] + [c for c in car_df.columns if c.startswith("car")]],
            on=["brand", "week_start"],
            how="left",
        )
    
    # Add baseline CAR for comparison
    car_baseline = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "car.parquet")
    car_baseline["week_start"] = pd.to_datetime(car_baseline["week_start"]).dt.date
    robustness["week_start"] = pd.to_datetime(robustness["week_start"]).dt.date
    
    robustness = robustness.merge(
        car_baseline[["brand", "week_start", "car", "car_simple"]],
        on=["brand", "week_start"],
        how="left",
        suffixes=("", "_baseline"),
    )
    
    # Save
    output_path = PROJECT_ROOT / "data" / "processed" / "robustness_results.csv"
    robustness.to_csv(output_path, index=False)
    print(f"✓ Saved {output_path}")
    print()
    
    # Create comparison plot
    print("Creating robustness plots...")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # CAR comparison: ±3 vs ±5
    ax = axes[0, 0]
    ax.scatter(robustness["car"], robustness["car_3d"], alpha=0.6)
    ax.plot([-0.3, 0.3], [-0.3, 0.3], "r--", linewidth=1)
    ax.set_xlabel("CAR (±5 days)")
    ax.set_ylabel("CAR (±3 days)")
    ax.set_title("CAR: ±5 vs ±3 Days")
    ax.grid(True, alpha=0.3)
    
    # CAR comparison: log vs simple
    ax = axes[0, 1]
    ax.scatter(robustness["car"], robustness["car_simple"], alpha=0.6)
    ax.plot([-0.3, 0.3], [-0.3, 0.3], "r--", linewidth=1)
    ax.set_xlabel("CAR (log returns)")
    ax.set_ylabel("CAR (simple returns)")
    ax.set_title("CAR: Log vs Simple Returns")
    ax.grid(True, alpha=0.3)
    
    # Distribution comparison
    ax = axes[1, 0]
    robustness[["car", "car_3d"]].plot(kind="hist", bins=20, alpha=0.6, ax=ax)
    ax.set_xlabel("CAR")
    ax.set_ylabel("Frequency")
    ax.set_title("CAR Distribution: ±5 vs ±3 Days")
    ax.legend(["±5 days", "±3 days"])
    ax.grid(True, alpha=0.3)
    
    # Summary statistics
    ax = axes[1, 1]
    ax.axis("off")
    summary_text = f"""
Robustness Summary

Baseline (±5 days, log returns):
  Mean CAR: {robustness['car'].mean():.4f}
  Median CAR: {robustness['car'].median():.4f}
  Std: {robustness['car'].std():.4f}
  N: {robustness['car'].notna().sum()}

±3 days window:
  Mean CAR: {robustness['car_3d'].mean():.4f}
  Median CAR: {robustness['car_3d'].median():.4f}
  Std: {robustness['car_3d'].std():.4f}
  N: {robustness['car_3d'].notna().sum()}

Filtered (≥10 mentions):
  Mean CAR: {robustness['car_filtered'].mean():.4f}
  Median CAR: {robustness['car_filtered'].median():.4f}
  Std: {robustness['car_filtered'].std():.4f}
  N: {robustness['car_filtered'].notna().sum()}
"""
    ax.text(0.1, 0.5, summary_text, fontsize=10, family="monospace", verticalalignment="center")
    
    plt.tight_layout()
    
    plot_path = PROJECT_ROOT / "data" / "processed" / "figures" / "robustness_plots.png"
    plot_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close()
    
    print(f"✓ Saved {plot_path}")
    print()
    
    print("=" * 70)
    print("ROBUSTNESS CHECKS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()

