"""Build daily returns panel from Refinitiv price data."""

from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from boycott_risk.config import PROJECT_ROOT, get_secrets
from boycott_risk.features.merge_panels import load_dim_brand_company
from boycott_risk.refinitiv.api_client import RefinitivClient


def build_daily_returns_panel(
    start_date: str | datetime = "2019-01-01",
    end_date: str | datetime | None = None,
    app_key: str | None = None,
    sleep: float = 0.2,
) -> pd.DataFrame:
    """
    Build a brand-day returns panel from Refinitiv prices.

    Args:
        start_date: Start date for price data
        end_date: End date (default: today)
        app_key: Refinitiv app key (optional)
        sleep: Seconds to sleep between API calls

    Returns:
        DataFrame with columns:
        - brand: brand name
        - date: trading date
        - ric: Refinitiv Instrument Code
        - close: closing price
        - ret: daily log return
        - ret_simple: simple return (pct_change)
    """
    if end_date is None:
        end_date = datetime.now()
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, "%Y-%m-%d")
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, "%Y-%m-%d")

    # Load dimension table
    dim = load_dim_brand_company()
    dim = dim[dim["ric"].notna()].copy()

    # Initialize client
    client = RefinitivClient(app_key=app_key)

    rows = []
    failed = []

    print(f"Fetching prices for {len(dim)} brands...")
    print(f"Date range: {start_date.date()} to {end_date.date()}\n")

    for idx, row in dim.iterrows():
        brand = row["brand"]
        ric = row["ric"]

        if pd.isna(ric) or not ric.strip():
            print(f"⚠️  {brand}: No RIC, skipping")
            continue

        try:
            print(f"  [{idx+1}/{len(dim)}] {brand} ({ric})...", end=" ", flush=True)

            ts = client.get_timeseries(
                ric,
                start_date=start_date,
                end_date=end_date,
                fields=["CLOSE"],
                sleep=sleep,
            )

            if len(ts) == 0:
                print("empty")
                failed.append((brand, ric, "empty response"))
                continue

            # Convert to DataFrame with date column
            df = ts.reset_index()
            df = df.rename(columns={"Date": "date", "CLOSE": "close"})
            df["brand"] = brand
            df["ric"] = ric

            # Compute returns
            df = df.sort_values("date")
            df["ret_simple"] = df.groupby("brand")["close"].pct_change()
            # Log returns: log(close_t / close_{t-1}) = log(1 + ret_simple)
            df["ret"] = np.log1p(df["ret_simple"])

            # Select columns
            df = df[["brand", "date", "ric", "close", "ret", "ret_simple"]]

            rows.append(df)
            print(f"✓ {len(df)} days")

        except Exception as e:
            print(f"✗ error: {e}")
            failed.append((brand, ric, str(e)))

    if not rows:
        raise ValueError("No price data fetched. Check RICs and API connection.")

    # Combine all brands
    panel = pd.concat(rows, ignore_index=True)
    panel = panel.sort_values(["brand", "date"])

    # Report failures
    if failed:
        print(f"\n⚠️  Failed to fetch {len(failed)} brands:")
        for brand, ric, reason in failed:
            print(f"  - {brand} ({ric}): {reason}")

    return panel


def save_returns_panel(
    output_dir: Path | None = None,
    start_date: str | datetime = "2019-01-01",
    end_date: str | datetime | None = None,
    app_key: str | None = None,
) -> Path:
    """
    Fetch prices and save returns panel to disk.

    Args:
        output_dir: Output directory (default: data/processed)
        start_date: Start date
        end_date: End date
        app_key: Refinitiv app key

    Returns:
        Path to saved parquet file
    """
    if output_dir is None:
        output_dir = PROJECT_ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    panel = build_daily_returns_panel(
        start_date=start_date,
        end_date=end_date,
        app_key=app_key,
    )

    parquet_path = output_dir / "returns_brand_day.parquet"
    csv_path = output_dir / "returns_brand_day.csv"

    panel.to_parquet(parquet_path, index=False)
    panel.to_csv(csv_path, index=False)

    print(f"\n✓ Saved {parquet_path}")
    print(f"✓ Saved {csv_path}")
    print(f"\nPanel summary:")
    print(f"  Brands: {panel['brand'].nunique()}")
    print(f"  Date range: {panel['date'].min()} to {panel['date'].max()}")
    print(f"  Total rows: {len(panel)}")

    return parquet_path

