"""Functions to merge panels from different data sources."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def load_dim_brand_company(path: Optional[Path] = None) -> pd.DataFrame:
    """
    Load dim_brand_company.csv, which should include columns:
      brand, company_name, ticker, ric, isin, permid, rp_entity_id

    Args:
        path: Optional path to dim_brand_company.csv.
              If None, tries config/dim_brand_company.csv,
              then falls back to Brandwatch data folder.

    Returns:
        DataFrame with brand mapping information.
    """
    if path is None:
        path = PROJECT_ROOT / "config" / "dim_brand_company.csv"
        # Fallback to the original in the Brandwatch data folder if needed
        if not path.exists():
            # original file on external drive
            path = Path("/Volumes/Jules Hardrive/data/brandwatch/dim_brand_company.csv")

    if not path.exists():
        raise FileNotFoundError(
            f"dim_brand_company.csv not found. Expected at:\n"
            f"  - {PROJECT_ROOT / 'config' / 'dim_brand_company.csv'}\n"
            f"  - /Volumes/Jules Hardrive/data/brandwatch/dim_brand_company.csv"
        )

    df = pd.read_csv(path)
    if "brand" in df.columns:
        df["brand"] = df["brand"].str.lower().str.strip()
    return df

