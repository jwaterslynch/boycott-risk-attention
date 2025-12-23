#!/usr/bin/env python3
"""Generate boycott summaries and top weeks for meeting with Jan."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import duckdb
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch

OUT_DIR = PROJECT_ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def summarise_boycott(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Summarise boycott mentions by brand."""
    query = """
    SELECT
      brand,
      COUNT(*) AS mentions,
      SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS boycott_mentions,
      ROUND(100.0 * SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) / COUNT(*), 2) AS boycott_pct,
      MIN(ts) AS first_ts,
      MAX(ts) AS last_ts
    FROM silver.brandwatch_mentions
    GROUP BY brand
    ORDER BY brand
    """
    return con.execute(query).df()


def top_boycott_weeks(con: duckdb.DuckDBPyConnection, top_n: int = 10) -> pd.DataFrame:
    """Get top N boycott weeks per brand by boycott_mentions."""
    query = f"""
    WITH ranked AS (
      SELECT
        brand,
        week_start,
        mentions,
        boycott_mentions,
        ROUND(100.0 * boycott_mentions / NULLIF(mentions,0), 2) AS boycott_share_pct,
        ROW_NUMBER() OVER (PARTITION BY brand ORDER BY boycott_mentions DESC, mentions DESC) AS rn
      FROM gold.weekly_panel
    )
    SELECT *
    FROM ranked
    WHERE rn <= {top_n}
    ORDER BY brand, rn
    """
    return con.execute(query).df()


def sample_boycott_posts(con: duckdb.DuckDBPyConnection, brand: str = "chipotle", n: int = 50) -> pd.DataFrame:
    """Sample boycott-flagged posts for qualitative review."""
    query = """
    SELECT
      brand,
      ts,
      sentiment,
      page_type,
      language,
      country_code,
      url
    FROM silver.brandwatch_mentions
    WHERE is_boycott = TRUE
      AND LOWER(brand) = LOWER(?)
    ORDER BY ts DESC
    LIMIT ?
    """
    return con.execute(query, [brand, n]).df()


def main() -> None:
    """Generate all boycott summaries and write CSVs."""
    print("Connecting to Brandwatch database...")
    con = connect_brandwatch()
    print("✓ Connected\n")

    # Brand-level summary
    print("Generating brand-level boycott summary...")
    summary = summarise_boycott(con)
    print("\nBoycott summary by brand:")
    print(summary.to_string(index=False))
    print()

    # Top boycott weeks
    print("Finding top boycott weeks per brand...")
    top_weeks = top_boycott_weeks(con, top_n=10)
    print("\nTop 10 boycott weeks per brand:")
    print(top_weeks.head(30).to_string(index=False))
    print()

    # Sample posts for Chipotle
    print("Sampling boycott posts for Chipotle...")
    sample = sample_boycott_posts(con, brand="chipotle", n=50)
    print(f"✓ Found {len(sample)} sample posts\n")

    # Write CSVs
    summary.to_csv(OUT_DIR / "boycott_summary.csv", index=False)
    top_weeks.to_csv(OUT_DIR / "boycott_top_weeks.csv", index=False)
    sample.to_csv(OUT_DIR / "boycott_sample_chipotle.csv", index=False)

    print(f"✓ Wrote {OUT_DIR/'boycott_summary.csv'}")
    print(f"✓ Wrote {OUT_DIR/'boycott_top_weeks.csv'}")
    print(f"✓ Wrote {OUT_DIR/'boycott_sample_chipotle.csv'}")


if __name__ == "__main__":
    main()
