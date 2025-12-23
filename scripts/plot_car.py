#!/usr/bin/env python3
"""Plot CAR distributions and patterns."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)


def main():
    """Create CAR visualization plots."""
    base = Path("data/processed")
    
    # Load CAR data
    car = pd.read_parquet(base / "car.parquet")
    car["event_date"] = pd.to_datetime(car["event_date"])
    
    # Create output directory
    out_dir = PROJECT_ROOT / "data" / "processed" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. CAR distribution by news-backed status
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Histogram
    news_backed = car[car["news_backed"]]["car"]
    social_only = car[~car["news_backed"]]["car"]
    
    axes[0].hist(news_backed, bins=20, alpha=0.6, label="News-backed", color="steelblue")
    axes[0].hist(social_only, bins=20, alpha=0.6, label="Social-only", color="coral")
    axes[0].axvline(0, color="black", linestyle="--", linewidth=1)
    axes[0].set_xlabel("CAR (+5 days)")
    axes[0].set_ylabel("Frequency")
    axes[0].set_title("CAR Distribution: News-Backed vs Social-Only")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Box plot
    car_plot = car.copy()
    car_plot["Type"] = car_plot["news_backed"].map({True: "News-backed", False: "Social-only"})
    sns.boxplot(data=car_plot, x="Type", y="car", ax=axes[1])
    axes[1].axhline(0, color="black", linestyle="--", linewidth=1)
    axes[1].set_ylabel("CAR (+5 days)")
    axes[1].set_title("CAR by Event Type")
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(out_dir / "car_by_type.png", dpi=150, bbox_inches="tight")
    print(f"✓ Saved {out_dir / 'car_by_type.png'}")
    plt.close()
    
    # 2. CAR over time
    fig, ax = plt.subplots(figsize=(14, 6))
    
    for brand in car["brand"].unique():
        brand_data = car[car["brand"] == brand].sort_values("event_date")
        ax.scatter(
            brand_data["event_date"],
            brand_data["car"],
            label=brand.title(),
            alpha=0.6,
            s=100,
        )
    
    ax.axhline(0, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("Event Date")
    ax.set_ylabel("CAR (+5 days)")
    ax.set_title("CAR Over Time by Brand")
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(out_dir / "car_over_time.png", dpi=150, bbox_inches="tight")
    print(f"✓ Saved {out_dir / 'car_over_time.png'}")
    plt.close()
    
    # 3. CAR vs Boycott Intensity
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # By mentions
    axes[0].scatter(
        car["boycott_mentions"],
        car["car"],
        c=car["news_backed"].map({True: "steelblue", False: "coral"}),
        alpha=0.6,
        s=100,
    )
    axes[0].axhline(0, color="black", linestyle="--", linewidth=1)
    axes[0].set_xlabel("Boycott Mentions")
    axes[0].set_ylabel("CAR (+5 days)")
    axes[0].set_title("CAR vs Boycott Intensity (Mentions)")
    axes[0].set_xscale("log")
    axes[0].grid(True, alpha=0.3)
    
    # By share
    axes[1].scatter(
        car["boycott_share"],
        car["car"],
        c=car["news_backed"].map({True: "steelblue", False: "coral"}),
        alpha=0.6,
        s=100,
    )
    axes[1].axhline(0, color="black", linestyle="--", linewidth=1)
    axes[1].set_xlabel("Boycott Share")
    axes[1].set_ylabel("CAR (+5 days)")
    axes[1].set_title("CAR vs Boycott Share")
    axes[1].grid(True, alpha=0.3)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="steelblue", label="News-backed"),
        Patch(facecolor="coral", label="Social-only"),
    ]
    axes[1].legend(handles=legend_elements, loc="upper right")
    
    plt.tight_layout()
    plt.savefig(out_dir / "car_vs_intensity.png", dpi=150, bbox_inches="tight")
    print(f"✓ Saved {out_dir / 'car_vs_intensity.png'}")
    plt.close()
    
    # 4. Brand-specific comparison
    fig, ax = plt.subplots(figsize=(12, 6))
    
    car_brand = car.groupby(["brand", "news_backed"])["car"].mean().reset_index()
    car_brand_pivot = car_brand.pivot(index="brand", columns="news_backed", values="car")
    
    x = range(len(car_brand_pivot))
    width = 0.35
    
    ax.bar(
        [i - width/2 for i in x],
        car_brand_pivot[False],
        width,
        label="Social-only",
        color="coral",
        alpha=0.8,
    )
    ax.bar(
        [i + width/2 for i in x],
        car_brand_pivot[True],
        width,
        label="News-backed",
        color="steelblue",
        alpha=0.8,
    )
    
    ax.axhline(0, color="black", linestyle="--", linewidth=1)
    ax.set_xticks(x)
    ax.set_xticklabels(car_brand_pivot.index.str.title())
    ax.set_ylabel("Mean CAR (+5 days)")
    ax.set_title("Mean CAR by Brand and Event Type")
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")
    
    plt.tight_layout()
    plt.savefig(out_dir / "car_by_brand_type.png", dpi=150, bbox_inches="tight")
    print(f"✓ Saved {out_dir / 'car_by_brand_type.png'}")
    plt.close()
    
    print("\n" + "=" * 70)
    print("CAR VISUALIZATIONS COMPLETE")
    print("=" * 70)
    print(f"\nPlots saved to: {out_dir}")


if __name__ == "__main__":
    main()

