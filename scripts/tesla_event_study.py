"""
Tesla-specific event study for the boycott-risk-attention project.

What this script does
---------------------
1. Loads daily returns for all brands from:
   data/processed/returns_brand_day.parquet (preferred) or .csv

2. Loads the event list from:
   data/processed/event_list.parquet (preferred) or .csv

3. Filters to Tesla events only (brand == "tesla").

4. For each Tesla event:
   - Estimates a simple market model over an estimation window [-250, -30]
     trading days relative to the event date:
         r_i,t = alpha_i + beta_i * r_m,t + epsilon_t
   - Computes abnormal returns in an event window [-10, +10].
   - Calculates cumulative abnormal returns (CAR) for multiple windows:
       [-1, 1], [-5, 5], [0, 5], [0, 10].

5. Saves:
   - data/processed/tesla_ar_panel.parquet       (abnormal returns by day & event)
   - data/processed/tesla_car_by_event.csv       (CAR by event & window)
   - data/processed/tesla_car_summary.csv        (CAAR + t-stats by window)

Assumptions about your existing data
------------------------------------
returns_brand_day.* is assumed to have at least:
   - 'brand'           (string)
   - 'date'            (datetime or string)
   - 'ret' or 'return_brand'    (float)  - stock return for that brand
   - Market return column (we'll try to find it or use a default)

event_list.* is assumed to have at least:
   - 'brand'       (string)
   - 'event_date'  (datetime or string representing the central event date)
   - Other metadata columns (boycott_mentions, news_backed, etc.)

If your column names differ slightly (e.g. 'event_ts' instead of 'event_date'),
you can adjust the column mappings in the code below.
"""

from __future__ import annotations

import sys
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np
import pandas as pd

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"


@dataclass
class EventWindow:
    name: str
    start: int  # relative day (e.g. -1)
    end: int    # relative day (e.g. +1)


EVENT_WINDOWS: List[EventWindow] = [
    EventWindow("[-1,1]", -1, 1),
    EventWindow("[-5,5]", -5, 5),
    EventWindow("[0,5]", 0, 5),
    EventWindow("[0,10]", 0, 10),
]


def load_returns() -> pd.DataFrame:
    """Load daily returns for all brands."""
    parquet_path = DATA_PROCESSED / "returns_brand_day.parquet"
    csv_path = DATA_PROCESSED / "returns_brand_day.csv"

    if parquet_path.exists():
        df = pd.read_parquet(parquet_path)
    elif csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        raise FileNotFoundError(
            f"Could not find returns_brand_day.[parquet|csv] in {DATA_PROCESSED}"
        )

    # Normalize column names
    df["date"] = pd.to_datetime(df["date"])
    
    # Try to find return column
    if "ret" in df.columns:
        df["return_brand"] = df["ret"]
    elif "return_brand" not in df.columns:
        raise ValueError(
            f"Could not find return column. Available columns: {list(df.columns)}"
        )
    
    # Try to find market return column
    if "return_market" not in df.columns:
        # Try common alternatives
        for col in ["ret_market", "market_return", "sp500_return"]:
            if col in df.columns:
                df["return_market"] = df[col]
                break
        
        if "return_market" not in df.columns:
            # If no market return, we'll need to load it separately or use a default
            print("WARNING: No market return column found. Using zero (no market adjustment).")
            df["return_market"] = 0.0

    # Basic sanity checks
    expected_cols = {"brand", "date", "return_brand", "return_market"}
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"returns_brand_day is missing columns: {missing}. "
            f"Available columns: {list(df.columns)}"
        )

    return df


def load_tesla_boycott_events_from_ravenpack() -> pd.DataFrame:
    """
    Load Tesla boycott-framed news events.
    
    Tries multiple sources in order:
    1. Manual event list (from external sources/headlines)
    2. Pre-built event list from RavenPack text search
    3. Build on-the-fly from RavenPack data
    
    Returns DataFrame with columns: brand, event_id, event_date
    """
    # Priority 1: Manual event list (from known boycott episodes)
    manual_path = DATA_PROCESSED / "tesla_boycott_events_manual.csv"
    if manual_path.exists():
        events = pd.read_csv(manual_path)
        events["event_date"] = pd.to_datetime(events["event_date"])
        print(f"  Loaded {len(events)} events from manual list (external sources)")
        return events[["brand", "event_id", "event_date"]]
    
    # Priority 2: Pre-built event list from RavenPack text search
    event_list_path = DATA_PROCESSED / "tesla_boycott_events_from_news.csv"
    if event_list_path.exists():
        events = pd.read_csv(event_list_path)
        events["event_date"] = pd.to_datetime(events["event_date"])
        print(f"  Loaded {len(events)} events from RavenPack text search")
        return events[["brand", "event_id", "event_date"]]
    
    # Priority 3: Fallback - try to build on the fly
    print("  No pre-built event list found. Building from RavenPack data...")
    print("  (Run: python scripts/build_tesla_boycott_events_from_news.py first)")
    
    try:
        from build_tesla_boycott_events_from_news import find_tesla_boycott_events
        events = find_tesla_boycott_events()
        
        if events.empty:
            raise ValueError(
                "No Tesla boycott-framed RavenPack news found.\n"
                "\nNote: Boycott stories may not appear in RavenPack's structured dataset.\n"
                "Consider creating a manual event list from external sources:\n"
                "  data/processed/tesla_boycott_events_manual.csv"
            )
        
        return events[["brand", "event_id", "event_date"]]
    except ImportError:
        raise ValueError(
            "Could not build events. Please run:\n"
            "  python scripts/build_tesla_boycott_events_from_news.py\n"
            "Or create manual event list:\n"
            "  data/processed/tesla_boycott_events_manual.csv"
        )


def estimate_market_model(
    df: pd.DataFrame,
    date_col: str,
    ret_brand_col: str,
    ret_mkt_col: str,
    event_date: pd.Timestamp,
    est_start: int = -250,
    est_end: int = -30,
) -> Tuple[float, float]:
    """
    Estimate a simple market model over an estimation window
    [est_start, est_end] in calendar days relative to the event date.

    Returns (alpha, beta).
    """
    start_date = event_date + pd.Timedelta(days=est_start)
    end_date = event_date + pd.Timedelta(days=est_end)

    est = df[(df[date_col] >= start_date) & (df[date_col] <= end_date)].copy()

    if est.empty:
        # Fallback: use the full history as estimation window
        est = df[df[date_col] < event_date].copy()
    
    if est.empty:
        # Still empty, use default
        return 0.0, 1.0

    x = est[ret_mkt_col].fillna(0).values
    y = est[ret_brand_col].fillna(0).values
    
    # Remove any infinite or NaN values
    mask = np.isfinite(x) & np.isfinite(y)
    x = x[mask]
    y = y[mask]

    if len(x) < 10:
        # Too few points, default to alpha=0, beta=1 (no adjustment)
        return 0.0, 1.0
    
    # Check for constant values
    if np.var(x) == 0 or np.var(y) == 0:
        return 0.0, 1.0

    try:
        beta, alpha = np.polyfit(x, y, 1)  # y = alpha + beta * x
        # Ensure we return finite values
        if not (np.isfinite(alpha) and np.isfinite(beta)):
            return 0.0, 1.0
        return float(alpha), float(beta)
    except (np.linalg.LinAlgError, ValueError):
        # If regression fails, use default
        return 0.0, 1.0


def build_tesla_ar_panel(
    returns_df: pd.DataFrame,
    tesla_events: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build the abnormal return panel for Tesla around its boycott events.
    """
    tesla_returns = returns_df[returns_df["brand"].str.lower() == "tesla"].copy()

    if tesla_returns.empty:
        raise ValueError(
            "No Tesla rows found in returns_brand_day. "
            "Check that 'tesla' exists in the 'brand' column."
        )

    all_ar_rows = []

    for _, ev in tesla_events.iterrows():
        event_id = ev.get("event_id", f"tesla_{ev['event_date']}")
        event_date = ev["event_date"]

        alpha, beta = estimate_market_model(
            tesla_returns,
            date_col="date",
            ret_brand_col="return_brand",
            ret_mkt_col="return_market",
            event_date=event_date,
        )

        # Event window [-10, +10]
        start_evt = event_date + pd.Timedelta(days=-10)
        end_evt = event_date + pd.Timedelta(days=10)

        window_df = tesla_returns[
            (tesla_returns["date"] >= start_evt)
            & (tesla_returns["date"] <= end_evt)
        ].copy()

        if window_df.empty:
            continue

        window_df["event_id"] = event_id
        window_df["event_date"] = event_date
        window_df["event_day"] = (window_df["date"] - event_date).dt.days
        window_df["expected_return"] = alpha + beta * window_df["return_market"]
        window_df["abnormal_return"] = (
            window_df["return_brand"] - window_df["expected_return"]
        )
        
        # Add event metadata if available
        for col in ev.index:
            if col not in ["brand", "event_date", "event_id"]:
                window_df[col] = ev[col]

        all_ar_rows.append(window_df)

    if not all_ar_rows:
        raise ValueError("No Tesla event windows found. Check Tesla events and returns.")

    ar_panel = pd.concat(all_ar_rows, ignore_index=True)
    return ar_panel


def compute_car_by_event(
    ar_panel: pd.DataFrame,
    windows: List[EventWindow],
) -> pd.DataFrame:
    """
    Compute CAR for each event and each event window.
    """
    results = []

    for evt in windows:
        mask = (ar_panel["event_day"] >= evt.start) & (ar_panel["event_day"] <= evt.end)
        subset = ar_panel[mask]

        if subset.empty:
            continue

        # Group by event_id and sum abnormal returns
        grouped = subset.groupby("event_id")["abnormal_return"].sum().reset_index()
        grouped["window"] = evt.name
        grouped = grouped.rename(columns={"abnormal_return": "car"})
        
        # Add event metadata from first row of each event
        event_meta = subset.groupby("event_id").first().reset_index()
        for col in ["event_date", "brand"]:
            if col in event_meta.columns:
                grouped = grouped.merge(
                    event_meta[["event_id", col]], on="event_id", how="left"
                )
        
        # Add other metadata columns if available
        meta_cols = [c for c in event_meta.columns 
                    if c not in ["event_id", "date", "event_day", "return_brand", 
                               "return_market", "expected_return", "abnormal_return"]]
        if meta_cols:
            grouped = grouped.merge(
                event_meta[["event_id"] + meta_cols], on="event_id", how="left"
            )
        
        results.append(grouped)

    if not results:
        raise ValueError("No CARs computed; check event windows and AR panel.")

    car_df = pd.concat(results, ignore_index=True)
    return car_df


def summarize_car(car_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute CAAR, t-stats, and p-values by window.
    """
    import math
    try:
        from scipy import stats
        has_scipy = True
    except ImportError:
        has_scipy = False
        print("WARNING: scipy not installed. P-values will be NaN.")

    summaries = []

    for window_name, grp in car_df.groupby("window"):
        n = len(grp)
        mean_car = grp["car"].mean()
        std_car = grp["car"].std(ddof=1) if n > 1 else 0.0

        if n > 1 and std_car > 0:
            se = std_car / math.sqrt(n)
            t_stat = mean_car / se
            if has_scipy:
                p_val = 2 * (1 - stats.t.cdf(abs(t_stat), df=n - 1))
            else:
                p_val = float("nan")
        else:
            t_stat = float("nan")
            p_val = float("nan")

        summaries.append(
            {
                "window": window_name,
                "n_events": n,
                "caar": mean_car,
                "std_car": std_car,
                "t_stat": t_stat,
                "p_value": p_val,
            }
        )

    return pd.DataFrame(summaries)


def main() -> None:
    print("=" * 70)
    print("TESLA BOYCOTT EVENT STUDY")
    print("=" * 70)
    print()

    print("Loading returns...")
    returns_df = load_returns()
    print(f"  Loaded {len(returns_df)} return observations")
    print(f"  Brands: {sorted(returns_df['brand'].unique())}")

    print("\nLoading Tesla boycott events from RavenPack...")
    tesla_events = load_tesla_boycott_events_from_ravenpack()
    print(f"  Found {len(tesla_events)} Tesla boycott-framed news events")

    if tesla_events.empty:
        raise SystemExit(
            "\n❌ No Tesla boycott events found.\n"
            "\nPossible reasons:\n"
            "  1. Current RavenPack data ends at 2024-12-31 (doesn't include 2025 boycott episodes)\n"
            "  2. Need to re-export RavenPack data to include 2025\n"
            "  3. Boycott stories may use different terminology\n"
            "\nTo investigate:\n"
            "  python scripts/build_tesla_boycott_events_from_news.py\n"
            "\nTo include 2025 data:\n"
            "  python scripts/export_ravenpack_events_api.py  # (update date range to include 2025)"
        )

    print("\nBuilding Tesla abnormal return panel...")
    ar_panel = build_tesla_ar_panel(returns_df, tesla_events)
    print(f"  Built {len(ar_panel)} abnormal return observations")

    out_ar_path = DATA_PROCESSED / "tesla_ar_panel.parquet"
    ar_panel.to_parquet(out_ar_path, index=False)
    ar_panel.to_csv(DATA_PROCESSED / "tesla_ar_panel.csv", index=False)
    print(f"  ✓ Saved {out_ar_path}")

    print("\nComputing CAR by event and window...")
    car_df = compute_car_by_event(ar_panel, EVENT_WINDOWS)
    print(f"  Computed CARs for {len(car_df)} event-window combinations")

    out_car_path = DATA_PROCESSED / "tesla_car_by_event.csv"
    car_df.to_csv(out_car_path, index=False)
    car_df.to_parquet(DATA_PROCESSED / "tesla_car_by_event.parquet", index=False)
    print(f"  ✓ Saved {out_car_path}")

    print("\nSummarising CAR...")
    summary_df = summarize_car(car_df)

    out_summary_path = DATA_PROCESSED / "tesla_car_summary.csv"
    summary_df.to_csv(out_summary_path, index=False)
    print(f"  ✓ Saved {out_summary_path}")

    print("\n" + "=" * 70)
    print("TESLA CAR SUMMARY")
    print("=" * 70)
    print()
    print(summary_df.to_string(index=False))
    print()
    print("=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()

