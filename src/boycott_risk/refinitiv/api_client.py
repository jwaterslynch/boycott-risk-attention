"""Thin wrapper around Refinitiv Eikon API for price data."""

from __future__ import annotations

import time
from datetime import datetime
from typing import Optional

import pandas as pd

try:
    import eikon as ek
except ImportError:
    ek = None

from boycott_risk.config import get_secrets


class RefinitivClient:
    """Refinitiv Eikon API client wrapper."""

    def __init__(self, app_key: Optional[str] = None):
        """
        Initialize Refinitiv client.

        Args:
            app_key: Refinitiv app key. If None, loads from environment.
        """
        if ek is None:
            raise ImportError(
                "eikon package not installed. Install with: pip install eikon"
            )

        if app_key is None:
            secrets = get_secrets()
            app_key = secrets.get("refinitiv_app_key", "")

        if not app_key:
            raise ValueError(
                "Refinitiv app key not found. Set REFINITIV_APP_KEY in .env"
            )

        ek.set_app_key(app_key)
        self.app_key = app_key

    def get_timeseries(
        self,
        ric: str,
        start_date: str | datetime,
        end_date: str | datetime | None = None,
        fields: list[str] | None = None,
        sleep: float = 0.1,
    ) -> pd.DataFrame:
        """
        Fetch historical price time series for a RIC.

        Args:
            ric: Refinitiv Instrument Code (e.g., "SBUX.OQ")
            start_date: Start date (YYYY-MM-DD or datetime)
            end_date: End date (YYYY-MM-DD or datetime). If None, uses today.
            fields: Fields to fetch (default: ["CLOSE"])
            sleep: Seconds to sleep between requests (rate limiting)

        Returns:
            DataFrame with Date index and price columns

        Raises:
            Exception: If API call fails
        """
        if fields is None:
            fields = ["CLOSE"]

        if isinstance(start_date, datetime):
            start_date = start_date.strftime("%Y-%m-%d")
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        elif isinstance(end_date, datetime):
            end_date = end_date.strftime("%Y-%m-%d")

        try:
            ts = ek.get_timeseries(
                ric,
                start_date=start_date,
                end_date=end_date,
                fields=fields,
            )

            if isinstance(ts, pd.DataFrame) and len(ts) > 0:
                time.sleep(sleep)  # Rate limiting
                return ts
            else:
                raise ValueError(f"Empty response for {ric}")

        except Exception as e:
            raise Exception(f"Failed to fetch {ric}: {e}")


def fetch_prices(
    ric: str,
    start_date: str | datetime,
    end_date: str | datetime | None = None,
    app_key: str | None = None,
) -> pd.DataFrame:
    """
    Convenience function to fetch prices for a single RIC.

    Args:
        ric: Refinitiv Instrument Code
        start_date: Start date
        end_date: End date (optional)
        app_key: App key (optional, uses env if not provided)

    Returns:
        DataFrame with Date index and CLOSE column
    """
    client = RefinitivClient(app_key=app_key)
    return client.get_timeseries(ric, start_date, end_date, fields=["CLOSE"])

