#!/usr/bin/env python3
"""
RavenPack API client utilities.

Provides a simple client for querying RavenPack Edge API with rate limiting
and error handling.
"""

from __future__ import annotations

import os
import time
import random
from pathlib import Path
from typing import Dict, Any, Optional

import requests
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Try to import TOML parser (tomli for Python <3.11, tomllib for Python 3.11+)
try:
    import tomllib  # Python 3.11+
    TOML_AVAILABLE = True
    TOML_LOAD = lambda f: tomllib.load(f)
except ImportError:
    try:
        import tomli  # Fallback for older Python
        TOML_AVAILABLE = True
        TOML_LOAD = lambda f: tomli.load(f)
    except ImportError:
        TOML_AVAILABLE = False
        TOML_LOAD = None

# Try to load from project config
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load RavenPack config from config/ravenpack.toml.
    
    Falls back to environment variables if config file doesn't exist or
    api_key is "REPLACE_ME".
    
    Args:
        config_path: Optional path to config file. Defaults to config/ravenpack.toml.
    
    Returns:
        Dict with 'api_key' and 'base_url'.
    """
    if config_path is None:
        config_path = PROJECT_ROOT / "config" / "ravenpack.toml"
    
    config = {}
    
    # Try to load from TOML
    if config_path.exists():
        if TOML_AVAILABLE:
            try:
                with open(config_path, "rb") as f:
                    toml_data = TOML_LOAD(f)
                    config = toml_data.get("ravenpack", {})
            except Exception as e:
                print(f"Warning: Could not load {config_path}: {e}")
        else:
            print(f"Warning: TOML parser not available. Install 'tomli' or use Python 3.11+")
    
    # Get API key from config or environment (prefer environment)
    api_key = os.getenv("RP_API_KEY", "")
    if not api_key:
        api_key = config.get("api_key", "")
        if api_key == "REPLACE_ME":
            api_key = ""
    
    if not api_key:
        raise RuntimeError(
            "RavenPack API key not found. Set RP_API_KEY in .env or config/ravenpack.toml"
        )
    
    base_url = config.get("base_url", "https://api-edge.ravenpack.com/1.0")
    
    return {
        "api_key": api_key,
        "base_url": base_url,
    }


class RavenPackClient:
    """
    Simple RavenPack API client with rate limiting.
    
    Rate limits: ≤8 requests/second, ≤45 requests/minute
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize client.
        
        Args:
            config_path: Optional path to config file.
        """
        config = load_config(config_path)
        self.api_key = config["api_key"]
        self.base_url = config["base_url"].rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "API_KEY": self.api_key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        })
        
        # Rate limiting state
        self.last_request_time = 0.0
        self.min_request_interval = 1.0 / 8.0  # 8 rps max
        self.request_times = []  # Track requests for per-minute limit
        self.max_requests_per_minute = 45
    
    def _enforce_rate_limit(self):
        """Enforce rate limits before making a request."""
        now = time.time()
        
        # Per-second limit
        elapsed = now - self.last_request_time
        if elapsed < self.min_request_interval:
            sleep_time = self.min_request_interval - elapsed
            time.sleep(sleep_time)
        
        # Per-minute limit
        self.request_times = [t for t in self.request_times if now - t < 60.0]
        if len(self.request_times) >= self.max_requests_per_minute:
            # Wait until oldest request is >60s old
            oldest = min(self.request_times)
            wait_time = 60.0 - (now - oldest) + 0.1
            if wait_time > 0:
                time.sleep(wait_time)
        
        self.last_request_time = time.time()
        self.request_times.append(self.last_request_time)
    
    def json_query(self, payload: Dict[str, Any], max_retries: int = 3) -> Dict[str, Any]:
        """
        POST a JSON query to RavenPack API.
        
        Handles rate limiting (429) with retry logic.
        
        Args:
            payload: JSON payload to send.
            max_retries: Maximum number of retries on 429 errors.
        
        Returns:
            Response JSON as dict.
        
        Raises:
            requests.HTTPError: For non-200, non-429 errors.
        """
        url = f"{self.base_url}/json"
        
        for attempt in range(max_retries + 1):
            self._enforce_rate_limit()
            
            try:
                response = self.session.post(url, json=payload, timeout=120)
                
                if response.status_code == 200:
                    return response.json()
                
                elif response.status_code == 429:
                    # Rate limited - check Retry-After header
                    retry_after = response.headers.get("Retry-After")
                    if retry_after:
                        wait_time = float(retry_after) + random.uniform(0.1, 0.5)  # Add jitter
                    else:
                        wait_time = 2.0 * (attempt + 1)  # Exponential backoff
                    
                    if attempt < max_retries:
                        print(f"Rate limited (429). Waiting {wait_time:.1f}s before retry {attempt + 1}/{max_retries}...")
                        time.sleep(wait_time)
                        continue
                    else:
                        raise requests.HTTPError(
                            f"Rate limited after {max_retries} retries. Response: {response.text[:200]}"
                        )
                
                else:
                    # Other error
                    error_msg = f"HTTP {response.status_code}: {response.text[:500]}"
                    print(f"Error: {error_msg}")
                    response.raise_for_status()
                    
            except requests.RequestException as e:
                if attempt < max_retries:
                    wait_time = 2.0 * (attempt + 1)
                    print(f"Request failed: {e}. Retrying in {wait_time:.1f}s...")
                    time.sleep(wait_time)
                else:
                    raise
        
        raise RuntimeError(f"Failed after {max_retries} retries")


if __name__ == "__main__":
    # Test client
    client = RavenPackClient()
    print(f"✅ RavenPack client initialized")
    print(f"   Base URL: {client.base_url}")
    print(f"   API key: {'*' * 20}...{client.api_key[-4:] if len(client.api_key) > 4 else ''}")

