"""Sample boycott text from Brandwatch mentions for qualitative analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import duckdb
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def get_brandwatch_csv_path(brand: str, year: int) -> str:
    """
    Map brand and year to Brandwatch CSV file path.
    
    Args:
        brand: Brand name (e.g., 'starbucks')
        year: Year (e.g., 2020)
    
    Returns:
        Absolute path to CSV file (for DuckDB read_csv_auto)
    """
    brandwatch_base = "/Volumes/Jules Hardrive/data/brandwatch"
    
    # Map brand names to CSV file names
    brand_to_csv = {
        "starbucks": "Starbucks.csv",
        "chipotle": "Chipotle.csv",
        "wendy": "Wendy.csv",
        "krispy kreme": "Krispy Kreme.csv",
        "deliveroo": "Deliveroo.csv",
    }
    
    csv_filename = brand_to_csv.get(brand.lower())
    if not csv_filename:
        raise ValueError(f"Unknown brand: {brand}")
    
    # Map years to directory structure
    if year == 2020:
        year_dir = "2020 (1)"
    elif year == 2021:
        year_dir = "2021"
    elif year == 2022:
        year_dir = "2022"
    elif year == 2023:
        year_dir = "Brandwatch 2023"
    else:
        # Fallback to 2021
        year_dir = "2021"
    
    csv_path = f"{brandwatch_base}/csv_out/{year_dir}/{csv_filename}"
    
    # Verify file exists
    if not Path(csv_path).exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    
    return csv_path


def sample_boycott_text_per_event(
    n_per_event: int = 50,
    output_path: Optional[Path] = None,
) -> pd.DataFrame:
    """
    For each boycott event in data/processed/boycott_events_all_brands.parquet,
    sample up to n_per_event original Brandwatch mentions and extract
    short text fields for qualitative / coding work.

    Output columns (per row):
      brand, week_start, ts, language, country_code, page_type,
      sentiment, url, full_text, title, snippet

    The sampled rows are written to a CSV for manual review.
    """
    events_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_all_brands.parquet"
    
    if not events_path.exists():
        raise FileNotFoundError(
            f"Events file not found: {events_path}\n"
            "Run: python scripts/build_boycott_events_all_brands.py"
        )
    
    events = pd.read_parquet(events_path)
    events = events[events["is_boycott_event"]].copy()
    
    if len(events) == 0:
        raise ValueError("No boycott events found in events file")
    
    print(f"Sampling text for {len(events)} boycott events...")
    
    con = connect_brandwatch(read_only=True)
    
    # Build a simple event table inside DuckDB
    con.register("events_df", events)
    
    # For each event, we need to join to the raw CSV files
    # We'll do this brand by brand to handle different CSV paths
    all_samples = []
    
    for brand in events["brand"].unique():
        brand_events = events[events["brand"] == brand].copy()
        print(f"  Processing {brand} ({len(brand_events)} events)...")
        
        # Get unique years for this brand
        brand_events = brand_events.copy()
        brand_events["year"] = pd.to_datetime(brand_events["week_start"]).dt.year
        years = brand_events["year"].unique()
        
        for year in years:
            year_events = brand_events[brand_events["year"] == year]
            csv_path = get_brandwatch_csv_path(brand, year)
            
            # Check if CSV exists
            if not Path(csv_path).exists():
                print(f"    ⚠️  CSV not found: {csv_path}, skipping")
                continue
            
            # Build query for this brand-year
            week_starts = year_events["week_start"].unique()
            week_list = ", ".join([f"'{ws}'" for ws in week_starts])
            
            # Escape single quotes in path for SQL
            csv_path_escaped = csv_path.replace("'", "''")
            
            query = f"""
            WITH ev AS (
              SELECT 
                brand,
                CAST(week_start AS DATE) AS week_start
              FROM events_df
              WHERE brand = '{brand}'
                AND EXTRACT(YEAR FROM CAST(week_start AS DATE)) = {year}
            ),
            base AS (
              SELECT
                s.brand,
                CAST(date_trunc('week', s.ts) AS DATE) AS week_start,
                s.ts,
                s.sentiment,
                s.language,
                s.country_code,
                s.page_type,
                s.url,
                r."Full Text" AS full_text,
                r.Title AS title,
                r.Snippet AS snippet,
                ROW_NUMBER() OVER (
                  PARTITION BY s.brand, CAST(date_trunc('week', s.ts) AS DATE)
                  ORDER BY s.ts
                ) AS rn
              FROM silver.brandwatch_mentions s
              INNER JOIN ev 
                ON s.brand = ev.brand
                AND CAST(date_trunc('week', s.ts) AS DATE) = ev.week_start
              LEFT JOIN read_csv_auto(
                '{csv_path_escaped}',
                AUTO_DETECT=TRUE,
                SAMPLE_SIZE=50000,
                IGNORE_ERRORS=TRUE
              ) r
                ON s.url = r.Url
              WHERE s.is_boycott = TRUE
            )
            SELECT *
            FROM base
            WHERE rn <= {n_per_event}
            ORDER BY brand, week_start, ts;
            """
            
            try:
                df = con.execute(query).df()
                if len(df) > 0:
                    all_samples.append(df)
                    print(f"    ✓ Sampled {len(df)} mentions from {year}")
            except Exception as e:
                print(f"    ✗ Error processing {brand} {year}: {e}")
                continue
    
    con.unregister("events_df")
    con.close()
    
    if not all_samples:
        raise ValueError("No text samples could be extracted. Check CSV paths.")
    
    # Combine all samples
    result = pd.concat(all_samples, ignore_index=True)
    
    # Select and rename columns for output
    output_cols = [
        "brand",
        "week_start",
        "ts",
        "language",
        "country_code",
        "page_type",
        "sentiment",
        "url",
        "full_text",
        "title",
        "snippet",
    ]
    
    # Ensure all columns exist (some might be missing)
    available_cols = [col for col in output_cols if col in result.columns]
    result = result[available_cols].copy()
    
    if output_path is None:
        output_path = PROJECT_ROOT / "data" / "processed" / "boycott_text_samples.csv"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)
    
    print(f"\n✓ Saved {len(result)} text samples to {output_path}")
    print(f"  Events covered: {result['week_start'].nunique()}")
    print(f"  Brands: {result['brand'].unique().tolist()}")
    
    return result

