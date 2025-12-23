#!/usr/bin/env python3
"""Fix CAR calculation issues and recalculate with confound exclusions."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

from boycott_risk.models.event_study import (
    build_event_windows,
    compute_car,
    define_event_dates,
    load_returns_panel,
)
from boycott_risk.config import PROJECT_ROOT


def identify_contaminated_events(
    event_list: pd.DataFrame,
    event_windows: pd.DataFrame,
    max_volatility: float = 0.10,  # 10% move threshold
) -> pd.DataFrame:
    """
    Identify events contaminated by extreme volatility or other confounds.
    
    Returns DataFrame with contamination flags.
    """
    contaminated = []
    
    for _, event in event_list.iterrows():
        brand = event["brand"]
        event_date = event["event_date"]
        
        # Get window for this event
        window = event_windows[
            (event_windows["brand"] == brand) &
            (event_windows["event_date"] == event_date)
        ]
        
        if len(window) == 0:
            continue
        
        # Check for extreme volatility
        max_move = window["ret"].abs().max()
        has_extreme_vol = max_move > max_volatility
        
        # Check for meme-stock pattern (large spike then crash)
        returns = window["ret"].values
        if len(returns) >= 2:
            # Check for >20% spike followed by >10% crash
            has_spike = any(returns > 0.20)
            has_crash = any(returns < -0.10)
            has_meme_pattern = has_spike and has_crash
        else:
            has_meme_pattern = False
        
        contaminated.append({
            "brand": brand,
            "event_date": event_date,
            "week_start": event["week_start"],
            "max_move": max_move,
            "has_extreme_vol": has_extreme_vol,
            "has_meme_pattern": has_meme_pattern,
            "is_contaminated": has_extreme_vol or has_meme_pattern,
        })
    
    return pd.DataFrame(contaminated)


def check_earnings_confounds(
    event_list: pd.DataFrame,
    rp_path: Path | None = None,
) -> pd.DataFrame:
    """
    Check for earnings/guidance announcements in event windows.
    
    Returns DataFrame with earnings confound flags.
    """
    if rp_path is None:
        rp_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "events_all_brands_2019_2024.csv"
    
    if not rp_path.exists():
        print("  ⚠️  RavenPack file not found - skipping earnings check")
        return pd.DataFrame()
    
    # Entity ID mapping
    entity_ids = {
        'starbucks': '3CBA2A',
        'chipotle': 'A63820',
        'wendy': '71E2EF',
        'krispy kreme': '88B4EB',
        'deliveroo': '0CEEE2'
    }
    
    # Load RavenPack (sample to check structure)
    try:
        rp = pd.read_csv(rp_path, low_memory=False, nrows=1000)
        earnings_keywords = ['earnings', 'guidance', 'quarter', 'q1', 'q2', 'q3', 'q4',
                            'eps', 'revenue', 'results']
    except Exception as e:
        print(f"  ⚠️  Error loading RavenPack: {e}")
        return pd.DataFrame()
    
    confounds = []
    
    for _, event in event_list.iterrows():
        brand = event["brand"]
        entity_id = entity_ids.get(brand)
        
        if not entity_id:
            continue
        
        # Check week window
        week_start = pd.to_datetime(event["week_start"])
        week_end = week_start + pd.Timedelta(days=6)
        
        # For now, just flag if we'd need to check
        # (Full implementation would load full RP file and check)
        confounds.append({
            "brand": brand,
            "event_date": event["event_date"],
            "week_start": event["week_start"],
            "has_earnings_confound": False,  # Placeholder - would check RP
        })
    
    return pd.DataFrame(confounds)


def recalculate_car_with_exclusions(
    exclude_contaminated: bool = True,
    exclude_wendys_june: bool = True,
    min_boycott_mentions: int = 50,
) -> pd.DataFrame:
    """
    Recalculate CAR after applying exclusions.
    
    Returns:
        DataFrame with cleaned CAR data
    """
    print("=" * 70)
    print("RECALCULATING CAR WITH EXCLUSIONS")
    print("=" * 70)
    print()
    
    # Load event list
    print("1. Loading event list...")
    event_list = define_event_dates(method="first_day")
    print(f"   Original events: {len(event_list)}")
    
    # Apply minimum mentions threshold
    if min_boycott_mentions > 0:
        event_list = event_list[event_list["boycott_mentions"] >= min_boycott_mentions].copy()
        print(f"   After min_mentions >= {min_boycott_mentions}: {len(event_list)}")
    
    # Exclude Wendy's June 14
    if exclude_wendys_june:
        before = len(event_list)
        event_list = event_list[
            ~((event_list["brand"] == "wendy") &
              (event_list["event_date"] == pd.Timestamp("2021-06-14")))
        ].copy()
        print(f"   After excluding Wendy's June 14: {len(event_list)} (removed {before - len(event_list)})")
    
    # Build event windows
    print("\n2. Building event windows...")
    event_windows = build_event_windows(
        event_list=event_list,
        window_before=5,
        window_after=5,
    )
    print(f"   Window-days: {len(event_windows)}")
    
    # Identify contaminated events
    if exclude_contaminated:
        print("\n3. Identifying contaminated events...")
        contaminated = identify_contaminated_events(event_list, event_windows)
        
        if len(contaminated) > 0:
            n_contaminated = contaminated["is_contaminated"].sum()
            print(f"   Contaminated events: {n_contaminated}/{len(contaminated)}")
            
            if n_contaminated > 0:
                print("\n   Contaminated events:")
                for _, row in contaminated[contaminated["is_contaminated"]].iterrows():
                    print(f"     {row['brand']} {row['event_date'].date()}: "
                          f"max_move={row['max_move']*100:.1f}%, "
                          f"meme_pattern={row['has_meme_pattern']}")
                
                # Exclude contaminated
                contaminated_events = contaminated[
                    contaminated["is_contaminated"]
                ][["brand", "event_date"]]
                
                # Create mask using merge
                before = len(event_list)
                event_list = event_list.merge(
                    contaminated_events,
                    on=["brand", "event_date"],
                    how="left",
                    indicator=True
                )
                event_list = event_list[event_list["_merge"] == "left_only"].drop(columns=["_merge"])
                print(f"\n   After excluding contaminated: {len(event_list)} (removed {before - len(event_list)})")
    
    # Recalculate CAR (only for events in cleaned event_list)
    print("\n4. Recalculating CAR...")
    
    # Filter windows to only include cleaned events
    event_keys = set(zip(event_list["brand"], event_list["event_date"]))
    event_windows_cleaned = event_windows[
        event_windows.apply(
            lambda row: (row["brand"], row["event_date"]) in event_keys,
            axis=1
        )
    ]
    
    car = compute_car(
        event_windows_cleaned,
        window_start=-5,
        window_end=5,
    )
    
    # Merge back with event list to ensure we have all metadata
    car = event_list.merge(
        car[["brand", "event_date", "car", "car_simple"]],
        on=["brand", "event_date"],
        how="left",
    )
    
    print(f"   Events with CAR: {car['car'].notna().sum()}")
    
    # Summary statistics
    print("\n5. Summary Statistics (After Exclusions):")
    print("-" * 70)
    print(f"   Total events: {len(car)}")
    print(f"   Mean CAR: {car['car'].mean():.6f} ({car['car'].mean()*100:.2f}%)")
    print(f"   Median CAR: {car['car'].median():.6f} ({car['car'].median()*100:.2f}%)")
    print(f"   Std CAR: {car['car'].std():.6f} ({car['car'].std()*100:.2f}%)")
    
    # By news-backed status
    news_backed = car[car["news_backed"]]
    social_only = car[~car["news_backed"]]
    
    print(f"\n   News-backed (n={len(news_backed)}):")
    print(f"     Mean: {news_backed['car'].mean():.6f} ({news_backed['car'].mean()*100:.2f}%)")
    print(f"     Median: {news_backed['car'].median():.6f} ({news_backed['car'].median()*100:.2f}%)")
    
    print(f"\n   Social-only (n={len(social_only)}):")
    print(f"     Mean: {social_only['car'].mean():.6f} ({social_only['car'].mean()*100:.2f}%)")
    print(f"     Median: {social_only['car'].median():.6f} ({social_only['car'].median()*100:.2f}%)")
    
    # Save
    output_path = PROJECT_ROOT / "data" / "processed" / "car_cleaned.parquet"
    car.to_parquet(output_path, index=False)
    car.to_csv(PROJECT_ROOT / "data" / "processed" / "car_cleaned.csv", index=False)
    print(f"\n✓ Saved cleaned CAR to {output_path}")
    
    return car


def main():
    """Run fixes and recalculations."""
    print("\n" * 2)
    
    # Recalculate with exclusions
    car_cleaned = recalculate_car_with_exclusions(
        exclude_contaminated=True,
        exclude_wendys_june=True,
        min_boycott_mentions=50,  # Exclude very small events
    )
    
    print("\n" + "=" * 70)
    print("RECALCULATION COMPLETE")
    print("=" * 70)
    print("\nNext steps:")
    print("  1. Review car_cleaned.csv to verify exclusions")
    print("  2. Compare cleaned vs. original statistics")
    print("  3. Update analysis with cleaned data")


if __name__ == "__main__":
    main()

