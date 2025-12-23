# Claude Code Guide: Pulling Data from RavenPack and Refinitiv/Eikon

This document explains how to programmatically pull financial data from RavenPack (news/events) and Refinitiv/Eikon (market data). Written for another Claude Code AI based on hard-won lessons from this project.

---

## Table of Contents

1. [Refinitiv/Eikon Setup](#refinitiveikon-setup)
2. [RavenPack Setup](#ravenpack-setup)
3. [Common Pitfalls & Solutions](#common-pitfalls--solutions)
4. [Working Code Examples](#working-code-examples)

---

## Refinitiv/Eikon Setup

### Key Insight: Desktop App Required

**Refinitiv/Eikon does NOT work like a normal REST API.** The Python library communicates with a locally-running desktop application, which handles authentication and data routing.

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│  Python Script  │ ──►  │  Eikon Desktop  │ ──►  │  Refinitiv API  │
│  (your code)    │      │  (must be open) │      │  (cloud)        │
└─────────────────┘      └─────────────────┘      └─────────────────┘
```

### Prerequisites

1. **Eikon/Workspace Desktop App** must be:
   - Installed on the user's machine
   - Running and logged in
   - Open (not just in system tray)

2. **App Key** from Refinitiv:
   - Found in: Eikon App → Help → Manage API Keys
   - Looks like: `703a2b075a814cdfa8dc9a064fdf8bc4ff07f7ff`

### Critical: Use the `eikon` Package, NOT `refinitiv-data`

There are two Python packages. **Use the legacy one:**

```python
# ✅ CORRECT - Use this
pip install eikon

# ❌ WRONG - This often times out or fails
pip install refinitiv-data
```

The `refinitiv-data` package is newer but less reliable. The `eikon` package is battle-tested.

### Required Dependency Fix

The `eikon` package has a broken dependency. You must install this:

```bash
pip install --ignore-installed appdirs==1.4.4
```

Without this, you'll get `ModuleNotFoundError: No module named 'appdirs'`.

### Basic Connection Code

```python
import os
import eikon as ek

# Load API key from environment (never hardcode!)
APP_KEY = os.environ.get('EIKON_APP_KEY')

# Initialize connection
ek.set_app_key(APP_KEY)

# Test with a simple query
df = ek.get_timeseries(
    'AAPL.O',  # Apple stock
    start_date='2024-01-01',
    end_date='2024-01-10',
    fields=['CLOSE']
)
print(df)
```

### RIC Codes (Reuters Instrument Codes)

Refinitiv uses RIC codes, not ticker symbols:

| What you want | RIC Code | Notes |
|---------------|----------|-------|
| Apple | `AAPL.O` | .O = NASDAQ |
| Starbucks | `SBUX.OQ` | .OQ = NASDAQ Global Select |
| Microsoft | `MSFT.O` | .O = NASDAQ |
| S&P 500 Index | `.SPX` | Requires special permissions |
| S&P 500 ETF | `SPY` | Use this as market proxy |

**Important:** If you get "user does not have permission" for `.SPX`, use `SPY` instead. It's the S&P 500 ETF and tracks the index closely.

### Fetching Stock Returns

```python
import eikon as ek
import pandas as pd

def fetch_stock_returns(ric: str, start: str, end: str) -> pd.DataFrame:
    """
    Fetch daily stock returns from Refinitiv.

    Args:
        ric: Reuters Instrument Code (e.g., 'SBUX.OQ')
        start: Start date 'YYYY-MM-DD'
        end: End date 'YYYY-MM-DD'

    Returns:
        DataFrame with date, close, return columns
    """
    ek.set_app_key(os.environ.get('EIKON_APP_KEY'))

    df = ek.get_timeseries(
        ric,
        start_date=start,
        end_date=end,
        fields=['CLOSE'],
        interval='daily'
    )

    df = df.reset_index()
    df.columns = ['date', 'close']
    df['return'] = df['close'].pct_change()

    return df
```

### Fetching Market Returns

```python
def fetch_market_returns(start: str, end: str) -> pd.DataFrame:
    """Fetch S&P 500 returns using SPY ETF."""
    ek.set_app_key(os.environ.get('EIKON_APP_KEY'))

    df = ek.get_timeseries(
        'SPY',  # Use SPY, not .SPX (permission issues)
        start_date=start,
        end_date=end,
        fields=['CLOSE'],
        interval='daily'
    )

    df = df.reset_index()
    df.columns = ['date', 'close']
    df['market_return'] = df['close'].pct_change()

    return df
```

### Timeout Issues

If Refinitiv times out:
1. Check Eikon desktop app is running
2. Try a smaller date range
3. Wait and retry (servers can be slow)

```python
import time

def fetch_with_retry(ric, start, end, max_retries=3):
    for attempt in range(max_retries):
        try:
            return ek.get_timeseries(ric, start_date=start, end_date=end)
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"Attempt {attempt + 1} failed, retrying in 5s...")
                time.sleep(5)
            else:
                raise e
```

---

## RavenPack Setup

### Overview

RavenPack provides structured news and event data. Unlike Refinitiv, it's a true REST API—no desktop app needed.

### Authentication

```python
import requests

BASE_URL = "https://api.ravenpack.com/1.0"
API_KEY = os.environ.get('RP_API_KEY')

headers = {
    "API_KEY": API_KEY,
    "Content-Type": "application/json"
}
```

### Workflow: Dataset → Datafile → Download

RavenPack uses an async workflow:

```
1. Create Dataset (define filters)
       ↓
2. Request Datafile (specify date range)
       ↓
3. Poll for completion
       ↓
4. Download CSV
```

### Step 1: Create a Dataset

```python
def create_dataset(api_key: str, entity_ids: list, name: str = "my_dataset") -> str:
    """
    Create a RavenPack dataset with entity filters.

    Args:
        api_key: RavenPack API key
        entity_ids: List of RavenPack entity IDs (e.g., ['3CBA2A'] for Starbucks)
        name: Dataset name

    Returns:
        dataset_uuid: UUID of created dataset
    """
    url = f"{BASE_URL}/datasets"
    headers = {"API_KEY": api_key, "Content-Type": "application/json"}

    payload = {
        "name": name,
        "product": "edge",  # or "analytics" depending on subscription
        "product_version": "1.0",
        "frequency": "granular",
        "fields": [
            "timestamp_utc", "rp_document_id", "rp_entity_id",
            "entity_name", "event_text", "event_relevance",
            "event_sentiment", "topic", "group", "type"
        ],
        "filters": {
            "rp_entity_id": {"$in": entity_ids},
            "entity_relevance": {"$gte": 90},
            "event_relevance": {"$gte": 70}
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()

    return response.json()["dataset_uuid"]
```

### Step 2: Request a Datafile

```python
def request_datafile(api_key: str, dataset_uuid: str, start: str, end: str) -> str:
    """
    Request a datafile for a date range.

    Returns:
        job_token: Token to poll for completion
    """
    url = f"{BASE_URL}/datasets/{dataset_uuid}/datafiles"
    headers = {"API_KEY": api_key, "Content-Type": "application/json"}

    payload = {
        "start_date": start,  # 'YYYY-MM-DD'
        "end_date": end,
        "time_zone": "UTC",
        "format": "csv",
        "compressed": False
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()

    return response.json()["token"]
```

### Step 3: Poll for Completion

```python
import time

def poll_job(api_key: str, job_token: str, max_wait: int = 300) -> dict:
    """
    Poll until job completes.

    Returns:
        Job status dict with download_url when complete
    """
    url = f"{BASE_URL}/jobs/{job_token}"
    headers = {"API_KEY": api_key}

    start_time = time.time()
    while time.time() - start_time < max_wait:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        status = response.json()
        if status.get("status") == "completed":
            return status
        elif status.get("status") == "failed":
            raise RuntimeError(f"Job failed: {status}")

        print(f"Status: {status.get('status')}... waiting")
        time.sleep(5)

    raise TimeoutError("Job did not complete in time")
```

### Step 4: Download the Data

```python
def download_datafile(api_key: str, download_url: str) -> pd.DataFrame:
    """Download CSV from RavenPack."""
    headers = {"API_KEY": api_key}

    response = requests.get(download_url, headers=headers)
    response.raise_for_status()

    # Parse CSV from response content
    from io import StringIO
    df = pd.read_csv(StringIO(response.text))

    return df
```

### Finding Entity IDs

RavenPack uses internal entity IDs, not tickers. Common ones:

| Company | RavenPack Entity ID |
|---------|---------------------|
| Starbucks | `3CBA2A` |
| Tesla | `DD3BB1` |
| Chipotle | `D5E83D` |
| Wendy's | `41C99C` |

To find an entity ID, use the entity mapping endpoint:

```python
def lookup_entity(api_key: str, ticker: str) -> str:
    """Look up RavenPack entity ID from ticker."""
    url = f"{BASE_URL}/entity-mapping"
    headers = {"API_KEY": api_key, "Content-Type": "application/json"}

    payload = {"identifiers": [{"ticker": ticker}]}

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()

    results = response.json().get("identifiers", [])
    if results:
        return results[0].get("rp_entity_id")
    return None
```

### Event Types

RavenPack categorizes events by `topic`, `group`, and `type`:

| Type | Description | Example |
|------|-------------|---------|
| `workers-strike` | Labor strikes | "Starbucks Baristas Strike" |
| `earnings` | Earnings releases | Q4 results |
| `revenue` | Revenue announcements | Sales figures |
| `analyst-ratings-change` | Upgrades/downgrades | Goldman upgrade |
| `stock-price` | Price movements | Stock up 5% |

To find boycott-related events, search for:
- `type` containing: `strike`, `protest`, `boycott`
- `event_text` containing: "boycott", "consumer backlash"

---

## Common Pitfalls & Solutions

### Refinitiv Pitfalls

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: appdirs` | `pip install --ignore-installed appdirs==1.4.4` |
| Connection timeout | Ensure Eikon desktop is running and logged in |
| "User does not have permission" for `.SPX` | Use `SPY` (S&P 500 ETF) instead |
| `refinitiv-data` package fails | Use `eikon` package instead |
| Empty DataFrame returned | Check date range, RIC code validity |

### RavenPack Pitfalls

| Problem | Solution |
|---------|----------|
| 401 Unauthorized | Check API key is correct |
| 403 Forbidden | Check subscription tier (edge vs analytics) |
| Empty results | Verify entity IDs are correct |
| Job stuck in "processing" | Some queries take 5+ minutes; increase timeout |
| Rate limiting | Add delays between requests (1-2 seconds) |

### yfinance Fallback

If Refinitiv is unavailable, use yfinance as a free alternative:

```python
import yfinance as yf

def fetch_returns_yfinance(ticker: str, start: str, end: str) -> pd.DataFrame:
    """Fallback: fetch returns from Yahoo Finance."""
    stock = yf.download(ticker, start=start, end=end)

    # Handle MultiIndex columns (yfinance quirk)
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)

    # Use 'Close' if 'Adj Close' not available
    price_col = 'Adj Close' if 'Adj Close' in stock.columns else 'Close'

    df = stock[[price_col]].reset_index()
    df.columns = ['date', 'close']
    df['return'] = df['close'].pct_change()

    return df
```

---

## Working Code Examples

### Complete Refinitiv Example

```python
#!/usr/bin/env python3
"""
Fetch stock and market returns from Refinitiv/Eikon.
Requires: Eikon desktop app running, EIKON_APP_KEY env variable set.
"""

import os
import eikon as ek
import pandas as pd
from pathlib import Path

def init_eikon():
    """Initialize Eikon connection."""
    app_key = os.environ.get('EIKON_APP_KEY')
    if not app_key:
        # Try .env file
        env_path = Path(__file__).parent / '.env'
        if env_path.exists():
            for line in open(env_path):
                if line.startswith('EIKON_APP_KEY='):
                    app_key = line.strip().split('=', 1)[1].strip('"\'')
                    break

    if not app_key:
        raise ValueError("EIKON_APP_KEY not set")

    ek.set_app_key(app_key)

def fetch_stock_data(ric: str, start: str, end: str) -> pd.DataFrame:
    """Fetch stock prices and calculate returns."""
    init_eikon()

    df = ek.get_timeseries(
        ric,
        start_date=start,
        end_date=end,
        fields=['CLOSE'],
        interval='daily'
    )

    df = df.reset_index()
    df.columns = ['date', 'close']
    df['return'] = df['close'].pct_change()
    df['ric'] = ric

    return df

def fetch_market_proxy(start: str, end: str) -> pd.DataFrame:
    """Fetch S&P 500 proxy (SPY ETF)."""
    init_eikon()

    df = ek.get_timeseries(
        'SPY',
        start_date=start,
        end_date=end,
        fields=['CLOSE'],
        interval='daily'
    )

    df = df.reset_index()
    df.columns = ['date', 'sp500_close']
    df['market_return'] = df['sp500_close'].pct_change()

    return df

if __name__ == '__main__':
    # Test
    print("Fetching Starbucks...")
    sbux = fetch_stock_data('SBUX.OQ', '2024-01-01', '2024-01-31')
    print(sbux.head())

    print("\nFetching S&P 500...")
    mkt = fetch_market_proxy('2024-01-01', '2024-01-31')
    print(mkt.head())

    # Calculate abnormal returns
    merged = sbux.merge(mkt[['date', 'market_return']], on='date')
    merged['abnormal_return'] = merged['return'] - merged['market_return']
    print("\nAbnormal returns:")
    print(merged[['date', 'return', 'market_return', 'abnormal_return']].head())
```

### Complete RavenPack Example

```python
#!/usr/bin/env python3
"""
Fetch news events from RavenPack.
Requires: RP_API_KEY env variable set.
"""

import os
import time
import requests
import pandas as pd
from io import StringIO

BASE_URL = "https://api.ravenpack.com/1.0"

def get_api_key():
    api_key = os.environ.get('RP_API_KEY')
    if not api_key:
        raise ValueError("RP_API_KEY not set")
    return api_key

def create_dataset(entity_ids: list, name: str = "news_events") -> str:
    """Create dataset with entity filter."""
    api_key = get_api_key()

    response = requests.post(
        f"{BASE_URL}/datasets",
        headers={"API_KEY": api_key, "Content-Type": "application/json"},
        json={
            "name": name,
            "product": "edge",
            "product_version": "1.0",
            "frequency": "granular",
            "fields": [
                "timestamp_utc", "rp_document_id", "rp_entity_id",
                "entity_name", "event_text", "title",
                "event_relevance", "event_sentiment",
                "topic", "group", "type"
            ],
            "filters": {
                "rp_entity_id": {"$in": entity_ids},
                "entity_relevance": {"$gte": 90}
            }
        }
    )
    response.raise_for_status()
    return response.json()["dataset_uuid"]

def request_and_download(dataset_uuid: str, start: str, end: str) -> pd.DataFrame:
    """Request datafile and download when ready."""
    api_key = get_api_key()

    # Request datafile
    response = requests.post(
        f"{BASE_URL}/datasets/{dataset_uuid}/datafiles",
        headers={"API_KEY": api_key, "Content-Type": "application/json"},
        json={
            "start_date": start,
            "end_date": end,
            "time_zone": "UTC",
            "format": "csv",
            "compressed": False
        }
    )
    response.raise_for_status()
    job_token = response.json()["token"]
    print(f"Job token: {job_token}")

    # Poll for completion
    for _ in range(60):  # 5 minutes max
        response = requests.get(
            f"{BASE_URL}/jobs/{job_token}",
            headers={"API_KEY": api_key}
        )
        status = response.json()

        if status.get("status") == "completed":
            download_url = status.get("link")
            break
        elif status.get("status") == "failed":
            raise RuntimeError(f"Job failed: {status}")

        print(f"Status: {status.get('status')}...")
        time.sleep(5)
    else:
        raise TimeoutError("Job timed out")

    # Download
    response = requests.get(download_url, headers={"API_KEY": api_key})
    response.raise_for_status()

    return pd.read_csv(StringIO(response.text))

if __name__ == '__main__':
    # Entity IDs for our brands
    ENTITIES = {
        'starbucks': '3CBA2A',
        'tesla': 'DD3BB1',
    }

    print("Creating dataset...")
    dataset_uuid = create_dataset(list(ENTITIES.values()))
    print(f"Dataset: {dataset_uuid}")

    print("\nFetching events for January 2024...")
    df = request_and_download(dataset_uuid, "2024-01-01", "2024-01-31")

    print(f"\nReceived {len(df)} events")
    print(df[['TIMESTAMP_UTC', 'ENTITY_NAME', 'TYPE', 'TITLE']].head(10))
```

---

## Environment Setup

### .env File Template

```bash
# Refinitiv/Eikon API Key
# Get from: Eikon App → Help → Manage API Keys
EIKON_APP_KEY=your_key_here

# RavenPack API Key
# Get from: RavenPack dashboard
RP_API_KEY=your_key_here
```

### Loading from .env

```python
import os
from pathlib import Path

def load_env():
    """Load environment variables from .env file."""
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value.strip('"\'')
```

### Requirements

```
eikon>=1.1.0
appdirs==1.4.4
pandas>=1.5.0
requests>=2.28.0
yfinance>=0.2.0  # fallback for market data
```

---

## Summary

### Refinitiv/Eikon Key Points

1. **Requires desktop app running** — not a pure REST API
2. **Use `eikon` package**, not `refinitiv-data`
3. **Install `appdirs==1.4.4`** to fix dependency issue
4. **Use `SPY` for S&P 500** (`.SPX` has permission issues)
5. **API key from environment**, never hardcoded

### RavenPack Key Points

1. **True REST API** — no desktop app needed
2. **Async workflow**: Create dataset → Request datafile → Poll → Download
3. **Uses entity IDs**, not tickers (look them up)
4. **Polling can take 5+ minutes** for large queries
5. **Filter by `entity_relevance >= 90`** for cleaner data

### When Things Go Wrong

1. **Refinitiv timeout**: Check desktop app is running
2. **RavenPack 403**: Check subscription tier
3. **Empty results**: Verify entity IDs and date ranges
4. **Use yfinance as fallback** for market data

---

*Document created by Claude Code, December 2024*
*Based on experience building the boycott-stock-returns event study*
