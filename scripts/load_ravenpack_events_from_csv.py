#!/usr/bin/env python3
"""Load RavenPack events from CSV into DuckDB silver.rp_events table."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.brandwatch.connect import connect_brandwatch

CSV_PATH = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2025.csv"


def load_ravenpack_events(csv_path: Path = CSV_PATH) -> None:
    """
    Load RavenPack events CSV into silver.rp_events table.

    Expected CSV columns (RavenPack Edge fields):
    - TIMESTAMP_UTC → ts (TIMESTAMP)
    - RP_ENTITY_ID → rp_entity_id (TEXT)
    - ENTITY_RELEVANCE → relevance (INTEGER, 0-100)
    - EVENT_SIMILARITY_DAYS → novelty (derived, see below)
    - EVENT_SENTIMENT → sentiment (DOUBLE)
    - EVENT_RELEVANCE (optional, for future filtering)
    - CATEGORY (optional, for future analysis)

    Args:
        csv_path: Path to RavenPack events CSV file.
    """
    if not csv_path.exists():
        raise FileNotFoundError(
            f"RavenPack events CSV not found at: {csv_path}\n"
            f"Please export events from RavenPack and save to this location."
        )

    print(f"Connecting to Brandwatch database (read-write mode)...")
    con = connect_brandwatch(read_only=False)
    print("✓ Connected\n")

    print(f"Loading RavenPack events from {csv_path}...")

    # Create schema if it doesn't exist
    con.execute("CREATE SCHEMA IF NOT EXISTS silver;")

    # Drop existing table if it exists
    con.execute("DROP TABLE IF EXISTS silver.rp_events;")

    # Load CSV with flexible column mapping
    # RavenPack Edge fields map to our schema:
    # TIMESTAMP_UTC → ts
    # RP_ENTITY_ID → rp_entity_id
    # ENTITY_RELEVANCE → relevance
    # EVENT_SIMILARITY_DAYS → we'll use this for novelty (lower days = higher novelty)
    # EVENT_SENTIMENT → sentiment
    query = f"""
    CREATE TABLE silver.rp_events AS
    SELECT
      TRY_CAST("TIMESTAMP_UTC" AS TIMESTAMP) AS ts,
      "RP_ENTITY_ID"::TEXT AS rp_entity_id,
      TRY_CAST("ENTITY_RELEVANCE" AS INTEGER) AS relevance,
      -- Convert EVENT_SIMILARITY_DAYS to novelty score (lower days = higher novelty)
      -- novelty = 100 - min(EVENT_SIMILARITY_DAYS, 100)
      CASE
        WHEN "EVENT_SIMILARITY_DAYS" IS NOT NULL
        THEN CAST(100 - LEAST(
          TRY_CAST("EVENT_SIMILARITY_DAYS" AS DOUBLE),
          100.0
        ) AS INTEGER)
        ELSE NULL
      END AS novelty,
      TRY_CAST("EVENT_SENTIMENT" AS DOUBLE) AS sentiment,
      -- Optional fields for future use
      TRY_CAST("EVENT_RELEVANCE" AS INTEGER) AS event_relevance,
      "CATEGORY"::TEXT AS category
    FROM read_csv_auto(
      '{csv_path}',
      AUTO_DETECT=TRUE,
      SAMPLE_SIZE=50000,
      IGNORE_ERRORS=TRUE
    )
    WHERE "RP_ENTITY_ID" IS NOT NULL
      AND "TIMESTAMP_UTC" IS NOT NULL;
    """

    con.execute(query)

    # Get statistics
    stats = con.execute("""
      SELECT
        COUNT(*) AS total_rows,
        COUNT(DISTINCT rp_entity_id) AS distinct_entities,
        MIN(ts) AS min_ts,
        MAX(ts) AS max_ts,
        COUNT(DISTINCT DATE_TRUNC('day', ts)) AS distinct_days
      FROM silver.rp_events
    """).df()

    print("✓ Loaded RavenPack events into silver.rp_events\n")
    print("Statistics:")
    print(f"  Total rows: {stats['total_rows'].iloc[0]:,}")
    print(f"  Distinct entities: {stats['distinct_entities'].iloc[0]}")
    print(f"  Date range: {stats['min_ts'].iloc[0]} to {stats['max_ts'].iloc[0]}")
    print(f"  Distinct days: {stats['distinct_days'].iloc[0]}")


def main() -> None:
    """Main entry point."""
    load_ravenpack_events()


if __name__ == "__main__":
    main()

