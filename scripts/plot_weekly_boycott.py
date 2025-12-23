from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

from boycott_risk.brandwatch.connect import connect_brandwatch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_weekly(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    query = """
        SELECT
          brand,
          week_start,
          mentions,
          boycott_mentions,
          pos,
          neu,
          neg,
          pos_share,
          neg_share
        FROM gold.weekly_panel
        ORDER BY brand, week_start
    """
    return con.execute(query).df()


def main() -> None:
    con = connect_brandwatch()
    df = load_weekly(con)

    brands = df["brand"].unique()
    for b in brands:
        sub = df[df["brand"] == b].copy()
        sub = sub.sort_values("week_start")

        fig, ax1 = plt.subplots(figsize=(10, 4))

        ax1.plot(sub["week_start"], sub["boycott_mentions"], label="Boycott mentions")
        ax1.set_ylabel("Boycott mentions")
        ax1.set_xlabel("Week")

        ax2 = ax1.twinx()
        ax2.plot(sub["week_start"], sub["neg_share"], linestyle="--", label="Negativity share")
        ax2.set_ylabel("Negative share (0–1)")

        fig.suptitle(f"{b.title()} – weekly boycott activity")
        fig.tight_layout()

        out_path = OUT_DIR / f"{b}_boycott_timeseries.png"
        fig.savefig(out_path)
        plt.close(fig)
        print(f"Saved {out_path}")


if __name__ == "__main__":
    main()

