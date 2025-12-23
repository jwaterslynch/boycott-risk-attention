#!/usr/bin/env python3
"""
Refinitiv/Eikon Data Utilities

This module provides functions for fetching data from Refinitiv via the Eikon API.
Requires the Eikon/Workspace desktop app to be running.

Usage:
    from scripts.refinitiv_utils import fetch_timeseries, fetch_multiple_rics

    # Single RIC
    df = fetch_timeseries('SBUX.OQ', '2023-01-01', '2023-12-31')

    # Multiple RICs
    df = fetch_multiple_rics(['SBUX.OQ', 'CMG.N'], '2023-01-01', '2023-12-31')

Author: Claude Code
Date: 2024-12-22
"""

import os
import eikon as ek
import pandas as pd
from pathlib import Path
from typing import List, Optional, Union

# API Key - load from environment variable
# Set via: export EIKON_APP_KEY="your_key_here"
# Or add to .env file and load with python-dotenv
REFINITIV_APP_KEY = os.environ.get('EIKON_APP_KEY')

if not REFINITIV_APP_KEY:
    # Try loading from .env file
    env_path = Path(__file__).resolve().parents[1] / '.env'
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                if line.startswith('EIKON_APP_KEY='):
                    REFINITIV_APP_KEY = line.strip().split('=', 1)[1].strip('"\'')
                    break

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / 'data'

# RIC mappings for this project
BRAND_TO_RIC = {
    'starbucks': 'SBUX.OQ',
    'chipotle': 'CMG.N',
    'wendy': 'WEN.OQ',
    'krispykreme': 'DNUT.OQ',
    'krispy kreme': 'DNUT.OQ',
}

MARKET_RICS = {
    'spy': 'SPY',           # S&P 500 ETF
    'sp500': '.SPX',        # S&P 500 Index (may need permissions)
    'nasdaq': '.IXIC',      # NASDAQ
    'djia': '.DJI',         # Dow Jones
}


def init_eikon():
    """Initialize Eikon connection."""
    if not REFINITIV_APP_KEY:
        raise ValueError(
            "EIKON_APP_KEY not set. Either:\n"
            "  1. Set environment variable: export EIKON_APP_KEY='your_key'\n"
            "  2. Create .env file with: EIKON_APP_KEY=your_key"
        )
    ek.set_app_key(REFINITIV_APP_KEY)


def fetch_timeseries(
    ric: str,
    start_date: str,
    end_date: str,
    fields: List[str] = ['CLOSE'],
    interval: str = 'daily'
) -> pd.DataFrame:
    """
    Fetch time series data from Refinitiv.

    Args:
        ric: Reuters Instrument Code (e.g., 'SBUX.OQ')
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        fields: List of fields to fetch (default: ['CLOSE'])
        interval: Data interval ('daily', 'weekly', 'monthly')

    Returns:
        DataFrame with date index and requested fields
    """
    init_eikon()

    df = ek.get_timeseries(
        ric,
        start_date=start_date,
        end_date=end_date,
        fields=fields,
        interval=interval
    )

    return df


def fetch_multiple_rics(
    rics: List[str],
    start_date: str,
    end_date: str,
    fields: List[str] = ['CLOSE'],
    interval: str = 'daily'
) -> pd.DataFrame:
    """
    Fetch time series data for multiple RICs.

    Args:
        rics: List of Reuters Instrument Codes
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        fields: List of fields to fetch
        interval: Data interval

    Returns:
        DataFrame with date index and columns for each RIC
    """
    init_eikon()

    dfs = []
    for ric in rics:
        try:
            df = ek.get_timeseries(
                ric,
                start_date=start_date,
                end_date=end_date,
                fields=fields,
                interval=interval
            )
            df.columns = [f"{ric}_{col}" for col in df.columns]
            dfs.append(df)
            print(f"  {ric}: {len(df)} rows")
        except Exception as e:
            print(f"  {ric}: ERROR - {e}")

    if dfs:
        result = pd.concat(dfs, axis=1)
        return result
    return pd.DataFrame()


def fetch_market_returns(
    start_date: str,
    end_date: str,
    market: str = 'spy'
) -> pd.DataFrame:
    """
    Fetch market returns for a given period.

    Args:
        start_date: Start date
        end_date: End date
        market: Market index ('spy', 'sp500', 'nasdaq', 'djia')

    Returns:
        DataFrame with date, close, and market_return columns
    """
    ric = MARKET_RICS.get(market.lower(), market)

    df = fetch_timeseries(ric, start_date, end_date, fields=['CLOSE'])
    df = df.reset_index()
    df.columns = ['date', 'close']
    df['market_return'] = df['close'].pct_change()

    return df


def fetch_brand_returns(
    brand: str,
    start_date: str,
    end_date: str
) -> pd.DataFrame:
    """
    Fetch stock returns for a brand in this project.

    Args:
        brand: Brand name ('starbucks', 'chipotle', 'wendy', 'krispykreme')
        start_date: Start date
        end_date: End date

    Returns:
        DataFrame with date, close, and return columns
    """
    ric = BRAND_TO_RIC.get(brand.lower())
    if not ric:
        raise ValueError(f"Unknown brand: {brand}. Valid: {list(BRAND_TO_RIC.keys())}")

    df = fetch_timeseries(ric, start_date, end_date, fields=['CLOSE'])
    df = df.reset_index()
    df.columns = ['date', 'close']
    df['return'] = df['close'].pct_change()
    df['brand'] = brand
    df['ric'] = ric

    return df


# =============================================================================
# MAIN - Test connection
# =============================================================================

if __name__ == '__main__':
    print("Testing Refinitiv/Eikon connection...")
    print()

    init_eikon()

    # Test single RIC
    print("Test 1: Single RIC (SBUX.OQ)")
    try:
        df = fetch_timeseries('SBUX.OQ', '2023-01-01', '2023-01-10')
        print(f"  Success! {len(df)} rows")
        print(df.head())
    except Exception as e:
        print(f"  Error: {e}")
    print()

    # Test market returns
    print("Test 2: Market returns (SPY)")
    try:
        df = fetch_market_returns('2023-01-01', '2023-01-10')
        print(f"  Success! {len(df)} rows")
        print(df.head())
    except Exception as e:
        print(f"  Error: {e}")
    print()

    # Test brand returns
    print("Test 3: Brand returns (starbucks)")
    try:
        df = fetch_brand_returns('starbucks', '2023-01-01', '2023-01-10')
        print(f"  Success! {len(df)} rows")
        print(df.head())
    except Exception as e:
        print(f"  Error: {e}")
    print()

    print("All tests complete!")
