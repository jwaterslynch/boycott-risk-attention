"""RavenPack events processing and panel building."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.features.merge_panels import load_dim_brand_company


def build_rp_weekly_events(
    con: duckdb.DuckDBPyConnection,
    min_relevance: int = 80,
    min_novelty: int = 80,
    min_event_relevance: int | None = None,
) -> pd.DataFrame:
    """
    Build a weekly RavenPack events panel per brand.

    Assumes a DuckDB table silver.rp_events with at least:
      ts, rp_entity_id, relevance, novelty, sentiment
    and that dim_brand_company supplies rp_entity_id per brand.

    Aggregates at rp_entity_id × week_start level (count of events and average sentiment)
    to handle any duplicate timestamps or multiple articles per day.

    Args:
        con: DuckDB connection to Brandwatch database (or separate RP database).
        min_relevance: Minimum ENTITY_RELEVANCE threshold (0-100).
        min_novelty: Minimum novelty score threshold (0-100).
        min_event_relevance: Optional minimum EVENT_RELEVANCE threshold (0-100).
                            If None, only filters on ENTITY_RELEVANCE.

    Returns:
        DataFrame with columns: brand, week_start, rp_events, avg_rp_sentiment
    """
    dim = load_dim_brand_company()
    dim = dim.dropna(subset=["rp_entity_id"])

    if len(dim) == 0:
        raise ValueError(
            "No brands with rp_entity_id found in dim_brand_company.csv. "
            "Please add rp_entity_id values for your brands."
        )

    con.register("dim_brand_company_view", dim)

    # Build WHERE clause with optional event_relevance filter
    where_clauses = [
        f"r.relevance >= {min_relevance}",
        f"r.novelty >= {min_novelty}",
    ]
    if min_event_relevance is not None:
        where_clauses.append(f"r.event_relevance >= {min_event_relevance}")
    where_clause = " AND ".join(where_clauses)

    query = f"""
    WITH base AS (
      SELECT
        d.brand,
        DATE_TRUNC('week', r.ts) AS week_start,
        COUNT(*) AS rp_events,
        AVG(r.sentiment) AS avg_rp_sentiment
      FROM silver.rp_events r
      JOIN dim_brand_company_view d
        ON r.rp_entity_id = d.rp_entity_id
      WHERE {where_clause}
      GROUP BY 1, 2
    )
    SELECT
      brand,
      week_start,
      rp_events,
      avg_rp_sentiment
    FROM base
    ORDER BY brand, week_start;
    """

    try:
        df = con.execute(query).df()
    except Exception as e:
        con.unregister("dim_brand_company_view")
        raise RuntimeError(
            f"Error querying silver.rp_events. Make sure the table exists in the database.\n"
            f"Error: {e}"
        )

    con.unregister("dim_brand_company_view")

    if "week_start" in df.columns:
        df["week_start"] = pd.to_datetime(df["week_start"])

    return df


def save_rp_weekly_events(
    output_dir: Path | None = None,
    min_relevance: int = 80,
    min_novelty: int = 80,
    min_event_relevance: int | None = None,
) -> None:
    """
    Convenience wrapper to build and save RavenPack weekly events panel.

    Args:
        output_dir: Directory to save outputs. Defaults to PROJECT_ROOT/data/processed.
        min_relevance: Minimum ENTITY_RELEVANCE threshold.
        min_novelty: Minimum novelty score threshold.
        min_event_relevance: Optional minimum EVENT_RELEVANCE threshold.
    """
    from boycott_risk.config import PROJECT_ROOT  # local import to avoid cycles

    if output_dir is None:
        output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    con = connect_brandwatch()
    df = build_rp_weekly_events(
        con,
        min_relevance=min_relevance,
        min_novelty=min_novelty,
        min_event_relevance=min_event_relevance,
    )

    parquet_path = output_dir / "ravenpack_weekly_events.parquet"
    csv_path = output_dir / "ravenpack_weekly_events.csv"
    df.to_parquet(parquet_path, index=False)
    df.to_csv(csv_path, index=False)

    print(f"✓ Saved {parquet_path}")
    print(f"✓ Saved {csv_path}")
    print(f"\nTotal weeks with RP events: {len(df)}")
    if len(df) > 0:
        print(f"Total RP events: {df['rp_events'].sum():,}")
        print(f"\nEvents by brand:")
        brand_summary = df.groupby("brand")["rp_events"].sum()
        for brand, count in brand_summary.items():
            print(f"  {brand}: {count:,} events")

