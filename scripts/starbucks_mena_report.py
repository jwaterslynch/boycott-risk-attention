#!/usr/bin/env python3
"""Generate Starbucks global vs MENA boycott analysis report."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.brandwatch.boycott_panel import build_starbucks_mena_panel

OUT_DIR = PROJECT_ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    """Generate Starbucks MENA boycott report."""
    print("Connecting to Brandwatch database...")
    con = connect_brandwatch()
    print("✓ Connected\n")

    print("Building Starbucks global vs MENA panel...")
    df = build_starbucks_mena_panel(con)
    print(f"✓ Loaded {len(df)} weeks of data\n")

    # Save to parquet
    out_path = OUT_DIR / "starbucks_boycott_global_vs_mena.parquet"
    df.to_parquet(out_path, index=False)
    print(f"✓ Saved panel to {out_path}\n")

    # Summary statistics
    print("=" * 70)
    print("STARBUCKS BOYCOTT: GLOBAL VS MENA SUMMARY")
    print("=" * 70)
    print()

    # Overall stats
    total_mentions = df['mentions'].sum()
    total_boycott = df['boycott_mentions'].sum()
    total_mena_mentions = df['mentions_mena'].sum()
    total_mena_boycott = df['boycott_mentions_mena'].sum()

    print(f"Global Starbucks mentions: {total_mentions:,}")
    print(f"Global boycott mentions: {total_boycott:,} ({100*total_boycott/total_mentions:.2f}%)")
    print()
    print(f"MENA mentions: {total_mena_mentions:,}")
    print(f"MENA boycott mentions: {total_mena_boycott:,} ({100*total_mena_boycott/total_mena_mentions:.2f}% of MENA)" if total_mena_mentions > 0 else "MENA boycott mentions: 0")
    print()

    # Top boycott weeks (global)
    print("-" * 70)
    print("TOP 10 BOYCOTT WEEKS (GLOBAL)")
    print("-" * 70)
    top_global = df.nlargest(10, 'boycott_mentions')[
        ['week_start', 'mentions', 'boycott_mentions', 'boycott_pct']
    ]
    print(top_global.to_string(index=False))
    print()

    # Top boycott weeks (MENA)
    mena_df = df[df['mentions_mena'] > 0].copy()
    if len(mena_df) > 0:
        print("-" * 70)
        print("TOP 10 BOYCOTT WEEKS (MENA)")
        print("-" * 70)
        top_mena = mena_df.nlargest(10, 'boycott_mentions_mena')[
            ['week_start', 'mentions_mena', 'boycott_mentions_mena', 'boycott_pct_mena']
        ]
        print(top_mena.to_string(index=False))
        print()

        # Post-October 2023 analysis (Gaza escalation)
        post_oct_2023 = df[df['week_start'] >= '2023-10-07'].copy()
        if len(post_oct_2023) > 0:
            print("-" * 70)
            print("POST-OCTOBER 2023 (Gaza Escalation Period)")
            print("-" * 70)
            print(f"Weeks analyzed: {len(post_oct_2023)}")
            print(f"Global boycott mentions: {post_oct_2023['boycott_mentions'].sum():,}")
            print(f"MENA boycott mentions: {post_oct_2023['boycott_mentions_mena'].sum():,}")
            if post_oct_2023['mentions_mena'].sum() > 0:
                mena_pct = 100 * post_oct_2023['boycott_mentions_mena'].sum() / post_oct_2023['mentions_mena'].sum()
                print(f"MENA boycott rate: {mena_pct:.2f}%")
            print()

    # Save CSV for easy viewing
    csv_path = OUT_DIR / "starbucks_boycott_global_vs_mena.csv"
    df.to_csv(csv_path, index=False)
    print(f"✓ Also saved CSV to {csv_path}")


if __name__ == "__main__":
    main()

