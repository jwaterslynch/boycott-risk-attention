"""Functions to combine boycott events with RavenPack news events."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def build_combined_boycott_news_panel(
    boycott_path: Path | None = None,
    rp_path: Path | None = None,
) -> pd.DataFrame:
    """
    Build a combined panel with Brandwatch boycott events and RavenPack news events.

    Performs a left join on ["brand", "week_start"], so that every Brandwatch
    brand-week is retained, and RP features are added where available.

    Args:
        boycott_path: Path to boycott_events_all_brands.parquet.
                     Defaults to data/processed/boycott_events_all_brands.parquet.
        rp_path: Path to ravenpack_weekly_events.parquet.
                Defaults to data/processed/ravenpack_weekly_events.parquet.

    Returns:
        DataFrame with all boycott event columns plus rp_events and avg_rp_sentiment.
    """
    if boycott_path is None:
        boycott_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_all_brands.parquet"
    if rp_path is None:
        rp_path = PROJECT_ROOT / "data" / "processed" / "ravenpack_weekly_events.parquet"

    if not boycott_path.exists():
        raise FileNotFoundError(
            f"Boycott events file not found: {boycott_path}\n"
            f"Run scripts/build_boycott_events_all_brands.py first."
        )

    print(f"Loading boycott events from {boycott_path}...")
    boycott_df = pd.read_parquet(boycott_path)
    if "week_start" in boycott_df.columns:
        boycott_df["week_start"] = pd.to_datetime(boycott_df["week_start"])
    print(f"  ✓ Loaded {len(boycott_df)} brand-weeks\n")

    if not rp_path.exists():
        print(f"⚠ Warning: RavenPack events file not found: {rp_path}")
        print("  Creating empty RP features (all zeros/NaN)\n")
        rp_df = pd.DataFrame(
            columns=["brand", "week_start", "rp_events", "avg_rp_sentiment"]
        )
    else:
        print(f"Loading RavenPack events from {rp_path}...")
        rp_df = pd.read_parquet(rp_path)
        if "week_start" in rp_df.columns:
            rp_df["week_start"] = pd.to_datetime(rp_df["week_start"])
        print(f"  ✓ Loaded {len(rp_df)} brand-weeks with RP events\n")

    # Left join: keep all boycott weeks, add RP features where available
    print("Merging panels...")
    merged = boycott_df.merge(
        rp_df[["brand", "week_start", "rp_events", "avg_rp_sentiment"]],
        on=["brand", "week_start"],
        how="left",
    )

    # Fill missing RP values
    merged["rp_events"] = merged["rp_events"].fillna(0).astype(int)
    # Keep sentiment as float (NaN for missing is fine)

    print(f"  ✓ Merged panel: {len(merged)} brand-weeks\n")

    # Summary statistics
    total_weeks = len(merged)
    boycott_events = merged["is_boycott_event"].sum()
    rp_weeks = (merged["rp_events"] > 0).sum()
    news_backed = ((merged["is_boycott_event"]) & (merged["rp_events"] > 0)).sum()
    social_only = ((merged["is_boycott_event"]) & (merged["rp_events"] == 0)).sum()

    print("Panel Summary:")
    print(f"  Total brand-weeks: {total_weeks:,}")
    print(f"  Boycott events: {boycott_events:,}")
    print(f"  Weeks with RP events: {rp_weeks:,}")
    print(f"  News-backed boycott events: {news_backed:,}")
    print(f"  Social-only boycott events: {social_only:,}")
    if boycott_events > 0:
        print(f"  News-backed share: {100*news_backed/boycott_events:.1f}%")
    print()

    return merged


def save_combined_panel(output_dir: Path | None = None) -> None:
    """
    Build and save the combined boycott + news panel.

    Args:
        output_dir: Directory to save outputs. Defaults to PROJECT_ROOT/data/processed.
    """
    if output_dir is None:
        output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = build_combined_boycott_news_panel()

    parquet_path = output_dir / "combined_boycott_news_panel.parquet"
    csv_path = output_dir / "combined_boycott_news_panel.csv"

    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False)

    print(f"✓ Saved {parquet_path}")
    print(f"✓ Saved {csv_path}")

