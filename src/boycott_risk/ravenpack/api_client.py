"""RavenPack API client wrapper."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

from boycott_risk.config import get_secrets


@dataclass
class RavenPackConfig:
    """Configuration for RavenPack API client."""

    api_key: str
    base_url: str = "https://api.ravenpack.com"  # adjust to your actual endpoint


class RavenPackClient:
    """Minimal wrapper for RavenPack API."""

    def __init__(self, config: Optional[RavenPackConfig] = None) -> None:
        """
        Initialize RavenPack client.

        Args:
            config: Optional config. If None, loads from environment/.env.
        """
        if config is None:
            secrets = get_secrets()
            api_key = secrets.get("rp_api_key") or os.getenv("RP_API_KEY", "")
            if not api_key:
                raise RuntimeError("RP_API_KEY is not set in environment or .env")
            config = RavenPackConfig(api_key=api_key)

        self.config = config
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {self.config.api_key}"})

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Make a GET request to the RavenPack API.

        Args:
            path: API endpoint path
            params: Query parameters

        Returns:
            JSON response as dict
        """
        url = f"{self.config.base_url.rstrip('/')}/{path.lstrip('/')}"
        resp = self.session.get(url, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def fetch_events(
        self,
        entity_id: str,
        start_date: str,
        end_date: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Fetch events for a given RavenPack entity between start_date and end_date.

        This is a placeholder; adjust 'events' path and params to your specific RP API.

        Args:
            entity_id: RavenPack entity ID
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            filters: Additional filter parameters

        Returns:
            List of event dictionaries
        """
        params = {"entity_id": entity_id, "start": start_date, "end": end_date}
        if filters:
            params.update(filters)
        data = self.get("/events", params=params)
        # Assume data["results"] is the list; adjust to actual JSON structure
        return data.get("results", [])

