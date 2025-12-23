"""Event study helpers: event windows, CAR, volatility changes."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def load_combined_panel() -> pd.DataFrame:
    """Load the combined boycott + news panel."""
    path = PROJECT_ROOT / "data" / "processed" / "combined_boycott_news_panel.parquet"
    if not path.exists():
        raise FileNotFoundError(
            f"Combined panel not found: {path}\n"
            "Run: python scripts/build_combined_boycott_news_panel.py"
        )
    return pd.read_parquet(path)


def load_returns_panel() -> pd.DataFrame:
    """Load the returns panel."""
    path = PROJECT_ROOT / "data" / "processed" / "returns_brand_day.parquet"
    if not path.exists():
        raise FileNotFoundError(
            f"Returns panel not found: {path}\n"
            "Run: python scripts/fetch_refinitiv_prices.py"
        )
    df = pd.read_parquet(path)
    df["date"] = pd.to_datetime(df["date"])
    return df


def define_event_dates(
    combined_panel: pd.DataFrame | None = None,
    method: str = "week_start",
) -> pd.DataFrame:
    """
    Define event dates for each boycott event.

    Args:
        combined_panel: Combined panel (loads if None)
        method: How to pick event date:
            - "week_start": Use Monday of the event week
            - "first_day": First trading day of the week (from returns panel)
            - "rp_date": Use RP event date if news-backed (future enhancement)

    Returns:
        DataFrame with columns:
        - brand: brand name
        - week_start: week of the boycott event
        - event_date: chosen event date (trading day)
        - is_boycott_event: True
        - boycott_mentions: boycott mentions that week
        - boycott_share: boycott share
        - news_backed: True if rp_events > 0
        - rp_events: number of RP events that week
    """
    if combined_panel is None:
        combined_panel = load_combined_panel()

    # Filter to boycott events only
    events = combined_panel[combined_panel["is_boycott_event"]].copy()

    if method == "week_start":
        # Use Monday of the week as event date
        events["event_date"] = pd.to_datetime(events["week_start"])
    elif method == "first_day":
        # Need returns panel to find first trading day
        returns = load_returns_panel()
        events["event_date"] = None

        for idx, row in events.iterrows():
            week_start = pd.to_datetime(row["week_start"])
            week_end = week_start + timedelta(days=6)

            # Find first trading day in this week for this brand
            brand_returns = returns[
                (returns["brand"] == row["brand"])
                & (returns["date"] >= week_start)
                & (returns["date"] <= week_end)
            ]

            if len(brand_returns) > 0:
                events.loc[idx, "event_date"] = brand_returns["date"].min()
            else:
                # Fallback to week_start
                events.loc[idx, "event_date"] = week_start

        events["event_date"] = pd.to_datetime(events["event_date"])
    else:
        raise ValueError(f"Unknown method: {method}")

    # Add news_backed flag
    events["news_backed"] = events["rp_events"] > 0

    # Select relevant columns
    event_list = events[
        [
            "brand",
            "week_start",
            "event_date",
            "boycott_mentions",
            "boycott_share",
            "neg_share",
            "news_backed",
            "rp_events",
        ]
    ].copy()

    return event_list.sort_values(["brand", "event_date"])


def build_event_windows(
    event_list: pd.DataFrame | None = None,
    window_before: int = 5,
    window_after: int = 5,
    returns_panel: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Build event windows around each boycott event.

    Args:
        event_list: Event list (from define_event_dates)
        window_before: Trading days before event (default: 5)
        window_after: Trading days after event (default: 5)
        returns_panel: Returns panel (loads if None)

    Returns:
        DataFrame with columns:
        - brand: brand name
        - event_date: event date
        - window_date: date in event window
        - days_from_event: trading days from event (-5 to +5)
        - ret: return on that day
        - ret_simple: simple return
        - close: closing price
        - event_metadata: boycott_mentions, boycott_share, news_backed, etc.
    """
    if event_list is None:
        event_list = define_event_dates()

    if returns_panel is None:
        returns_panel = load_returns_panel()

    windows = []

    for _, event in event_list.iterrows():
        brand = event["brand"]
        event_date = pd.to_datetime(event["event_date"])

        # Get returns for this brand
        brand_returns = returns_panel[returns_panel["brand"] == brand].copy()
        brand_returns = brand_returns.sort_values("date")

        # Find event date index
        event_idx = brand_returns[brand_returns["date"] == event_date].index

        if len(event_idx) == 0:
            # Event date not a trading day, skip
            continue

        event_idx = event_idx[0]
        event_pos = brand_returns.index.get_loc(event_idx)

        # Extract window
        start_pos = max(0, event_pos - window_before)
        end_pos = min(len(brand_returns), event_pos + window_after + 1)

        window_returns = brand_returns.iloc[start_pos:end_pos].copy()

        # Compute days from event
        event_date_ts = brand_returns.loc[event_idx, "date"]
        window_returns["days_from_event"] = (
            window_returns["date"] - event_date_ts
        ).dt.days

        # Add event metadata
        for col in event.index:
            if col not in ["brand", "event_date"]:
                window_returns[col] = event[col]

        window_returns["event_date"] = event_date
        windows.append(window_returns)

    if not windows:
        raise ValueError("No event windows could be constructed")

    result = pd.concat(windows, ignore_index=True)
    return result.sort_values(["brand", "event_date", "days_from_event"])


def compute_car(
    event_windows: pd.DataFrame,
    window_start: int = -5,
    window_end: int = 5,
) -> pd.DataFrame:
    """
    Compute Cumulative Abnormal Returns (CAR) for each event.

    Args:
        event_windows: Event windows (from build_event_windows)
        window_start: Start of CAR window (default: -5)
        window_end: End of CAR window (default: +5)

    Returns:
        DataFrame with one row per event:
        - brand, event_date, and event metadata
        - car: cumulative abnormal return (sum of returns in window)
        - car_simple: CAR using simple returns
    """
    # Filter to window
    window = event_windows[
        (event_windows["days_from_event"] >= window_start)
        & (event_windows["days_from_event"] <= window_end)
    ].copy()

    # Group by event and sum returns
    car = (
        window.groupby(
            [
                "brand",
                "event_date",
                "week_start",
                "boycott_mentions",
                "boycott_share",
                "neg_share",
                "news_backed",
                "rp_events",
            ]
        )
        .agg(
            {
                "ret": "sum",  # CAR (log returns sum)
                "ret_simple": "sum",  # CAR (simple returns sum)
            }
        )
        .reset_index()
    )

    car = car.rename(columns={"ret": "car", "ret_simple": "car_simple"})

    return car


def save_event_study_data(
    output_dir: Path | None = None,
    window_before: int = 5,
    window_after: int = 5,
) -> dict[str, Path]:
    """
    Build and save all event study data.

    Returns:
        Dict with paths to saved files:
        - event_list: event_list.parquet
        - event_windows: event_windows.parquet
        - car: car.parquet
    """
    if output_dir is None:
        output_dir = PROJECT_ROOT / "data" / "processed"

    output_dir.mkdir(parents=True, exist_ok=True)

    # Build event list
    print("Defining event dates...")
    event_list = define_event_dates(method="first_day")
    event_list_path = output_dir / "event_list.parquet"
    event_list.to_parquet(event_list_path, index=False)
    event_list.to_csv(output_dir / "event_list.csv", index=False)
    print(f"✓ Saved {event_list_path} ({len(event_list)} events)")

    # Build event windows
    print("\nBuilding event windows...")
    event_windows = build_event_windows(
        event_list=event_list,
        window_before=window_before,
        window_after=window_after,
    )
    windows_path = output_dir / "event_windows.parquet"
    event_windows.to_parquet(windows_path, index=False)
    event_windows.to_csv(output_dir / "event_windows.csv", index=False)
    print(f"✓ Saved {windows_path} ({len(event_windows)} window-days)")

    # Compute CAR
    print("\nComputing CAR...")
    car = compute_car(event_windows, window_start=-window_before, window_end=window_after)
    car_path = output_dir / "car.parquet"
    car.to_parquet(car_path, index=False)
    car.to_csv(output_dir / "car.csv", index=False)
    print(f"✓ Saved {car_path} ({len(car)} events)")

    return {
        "event_list": event_list_path,
        "event_windows": windows_path,
        "car": car_path,
    }

