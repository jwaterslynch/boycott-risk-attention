#!/usr/bin/env python3
"""Generate PNG timeseries plots of boycott activity by brand."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_weekly(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Load weekly panel data."""
    query = """
    SELECT
      brand,
      week_start,
      mentions,
      boycott_mentions,
      pos_share,
      neg_share
    FROM gold.weekly_panel
    ORDER BY brand, week_start
    """
    df = con.execute(query).df()
    if 'week_start' in df.columns:
        df['week_start'] = pd.to_datetime(df['week_start'])
    return df


def main() -> None:
    """Generate timeseries plots for each brand."""
    print("Connecting to Brandwatch database...")
    con = connect_brandwatch()
    print("✓ Connected\n")

    print("Loading weekly panel...")
    df = load_weekly(con)
    print(f"✓ Loaded {len(df)} rows\n")

    brands = df["brand"].unique()
    print(f"Generating plots for {len(brands)} brands...\n")

    for brand in brands:
        sub = df[df["brand"] == brand].copy()
        sub = sub.sort_values("week_start")

        if len(sub) == 0:
            print(f"  ⚠ Skipping {brand}: no data")
            continue

        fig, ax1 = plt.subplots(figsize=(12, 5))

        # Primary axis: boycott mentions
        ax1.plot(
            sub["week_start"],
            sub["boycott_mentions"],
            color="red",
            linewidth=2,
            label="Boycott mentions",
        )
        ax1.set_ylabel("Boycott mentions", fontsize=11, color="red")
        ax1.tick_params(axis="y", labelcolor="red")
        ax1.grid(True, alpha=0.3)

        # Secondary axis: negative sentiment share
        ax2 = ax1.twinx()
        ax2.plot(
            sub["week_start"],
            sub["neg_share"],
            color="orange",
            linestyle="--",
            linewidth=2,
            label="Negative share",
        )
        ax2.set_ylabel("Negative share (0–1)", fontsize=11, color="orange")
        ax2.tick_params(axis="y", labelcolor="orange")
        ax2.set_ylim(0, 1)

        # Title and labels
        fig.suptitle(f"{brand.title()} – Weekly Boycott Activity", fontsize=14, fontweight="bold")
        ax1.set_xlabel("Week", fontsize=11)

        # Legend
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

        fig.tight_layout()

        # Save
        out_path = OUT_DIR / f"{brand.lower()}_boycott_timeseries.png"
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  ✓ Saved {out_path}")

    print(f"\n✓ Generated {len(brands)} plots in {OUT_DIR}")


if __name__ == "__main__":
    main()

