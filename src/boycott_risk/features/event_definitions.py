"""Functions to define and detect boycott events from Brandwatch data."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def build_boycott_events_all_brands(
    con: duckdb.DuckDBPyConnection,
    min_mentions: int = 50,
    quantile: float = 0.9,
) -> pd.DataFrame:
    """
    Detect boycott 'events' (spikes) across all brands using the weekly panel.

    Event definition (per brand):
      - Consider only weeks with mentions >= min_mentions.
      - Compute brand-specific quantiles for:
          * boycott_mentions
          * boycott_share (boycott_mentions / mentions)
      - Label weeks as 'event weeks' if either:
          * boycott_mentions >= brand's q_cnt (e.g. 90th percentile), OR
          * boycott_share  >= brand's q_share (e.g. 90th percentile).

    Args:
        con: DuckDB connection to Brandwatch database.
        min_mentions: Minimum mentions threshold to consider a week.
        quantile: Quantile threshold (0.9 = 90th percentile).

    Returns:
        DataFrame with one row per brand-week, with flags and thresholds.
    """
    query = f"""
    WITH base AS (
      SELECT
        year,
        brand,
        week_start,
        mentions,
        boycott_mentions,
        CASE WHEN mentions > 0
             THEN 1.0 * boycott_mentions / mentions
             ELSE 0.0
        END AS boycott_share,
        pos_share,
        neg_share,
        n_x,
        n_reddit,
        n_tumblr,
        n_news,
        n_youtube,
        n_tiktok,
        n_forum,
        n_blog,
        n_linkedin
      FROM gold.weekly_panel
      WHERE mentions >= {min_mentions}
    ),
    stats AS (
      SELECT
        brand,
        quantile_cont(boycott_mentions, {quantile}) AS q_boycott_cnt,
        quantile_cont(boycott_share, {quantile})    AS q_boycott_share
      FROM base
      GROUP BY brand
    ),
    labeled AS (
      SELECT
        b.*,
        s.q_boycott_cnt,
        s.q_boycott_share,
        (b.boycott_mentions >= s.q_boycott_cnt)   AS high_boycott_count,
        (b.boycott_share    >= s.q_boycott_share) AS high_boycott_share
      FROM base b
      JOIN stats s USING (brand)
    )
    SELECT
      year,
      brand,
      week_start,
      mentions,
      boycott_mentions,
      boycott_share,
      pos_share,
      neg_share,
      n_x,
      n_reddit,
      n_tumblr,
      n_news,
      n_youtube,
      n_tiktok,
      n_forum,
      n_blog,
      n_linkedin,
      q_boycott_cnt,
      q_boycott_share,
      high_boycott_count,
      high_boycott_share,
      (high_boycott_count OR high_boycott_share) AS is_boycott_event
    FROM labeled
    ORDER BY brand, week_start;
    """

    df = con.execute(query).df()
    if 'week_start' in df.columns:
        df['week_start'] = pd.to_datetime(df['week_start'])
    return df


def save_boycott_events_all_brands(
    output_dir: Path | None = None,
    min_mentions: int = 50,
    quantile: float = 0.9,
) -> None:
    """
    Convenience wrapper:
    - connects to Brandwatch
    - builds the boycott_events_all_brands panel
    - saves to data/processed/boycott_events_all_brands.(parquet|csv)

    Args:
        output_dir: Directory to save outputs. Defaults to PROJECT_ROOT/data/processed.
        min_mentions: Minimum mentions threshold.
        quantile: Quantile threshold for event detection.
    """
    if output_dir is None:
        output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    con = connect_brandwatch()
    df = build_boycott_events_all_brands(con, min_mentions=min_mentions, quantile=quantile)

    parquet_path = output_dir / "boycott_events_all_brands.parquet"
    csv_path = output_dir / "boycott_events_all_brands.csv"
    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False)

    print(f"✓ Saved {parquet_path}")
    print(f"✓ Saved {csv_path}")
    print(f"\nTotal weeks: {len(df)}")
    print(f"Boycott events detected: {df['is_boycott_event'].sum()}")
    print(f"\nEvents by brand:")
    event_summary = df[df['is_boycott_event']].groupby('brand').size()
    for brand, count in event_summary.items():
        print(f"  {brand}: {count} events")

