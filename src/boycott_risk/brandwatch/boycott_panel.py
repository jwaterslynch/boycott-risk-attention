"""Functions to load and build boycott-related panels from Brandwatch."""

import pandas as pd
import duckdb

from boycott_risk.brandwatch.connect import connect_brandwatch


def load_weekly_panel(con: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Load the gold.weekly_panel table from Brandwatch database.
    
    Args:
        con: DuckDB connection. If None, creates a new connection.
    
    Returns:
        DataFrame with weekly panel data (brand, week, mentions, boycott_mentions, etc.)
    """
    if con is None:
        con = connect_brandwatch()
    
    query = "SELECT * FROM gold.weekly_panel ORDER BY brand, week_start"
    df = con.execute(query).df()
    return df


def summarise_boycott(con: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Summarise boycott mentions per brand.
    
    Args:
        con: DuckDB connection. If None, creates a new connection.
    
    Returns:
        DataFrame with columns: brand, total_mentions, total_boycott_mentions,
        boycott_share, min_ts, max_ts
    """
    if con is None:
        con = connect_brandwatch()
    
    query = """
    SELECT 
        brand,
        COUNT(*) as total_mentions,
        SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) as total_boycott_mentions,
        CAST(SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*) as boycott_share,
        MIN(ts) as min_ts,
        MAX(ts) as max_ts
    FROM silver.brandwatch_mentions
    GROUP BY brand
    ORDER BY total_boycott_mentions DESC
    """
    df = con.execute(query).df()
    return df


def build_brand_day_panel(con: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Build a brand-day panel from silver.brandwatch_mentions.
    
    Aggregates to brand-date level: total mentions, boycott_mentions,
    sentiment counts, platform counts, mean engagement.
    
    Args:
        con: DuckDB connection. If None, creates a new connection.
    
    Returns:
        DataFrame with brand-date level aggregates.
    """
    if con is None:
        con = connect_brandwatch()
    
    query = """
    SELECT 
        brand,
        DATE(ts) as date,
        COUNT(*) as total_mentions,
        SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) as boycott_mentions,
        SUM(CASE WHEN sentiment = 'positive' THEN 1 ELSE 0 END) as pos_mentions,
        SUM(CASE WHEN sentiment = 'negative' THEN 1 ELSE 0 END) as neg_mentions,
        SUM(CASE WHEN sentiment = 'neutral' THEN 1 ELSE 0 END) as neu_mentions,
        CAST(SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*) as boycott_share,
        CAST(SUM(CASE WHEN sentiment = 'negative' THEN 1 ELSE 0 END) AS DOUBLE) / COUNT(*) as neg_share,
        AVG(engagement_total) as mean_engagement,
        COUNT(DISTINCT page_type) as n_platforms,
        -- Platform-specific counts (if available)
        SUM(CASE WHEN page_type = 'Twitter' THEN 1 ELSE 0 END) as twitter_mentions,
        SUM(CASE WHEN page_type = 'Facebook' THEN 1 ELSE 0 END) as facebook_mentions,
        SUM(CASE WHEN page_type = 'Instagram' THEN 1 ELSE 0 END) as instagram_mentions,
        SUM(CASE WHEN page_type = 'Reddit' THEN 1 ELSE 0 END) as reddit_mentions
    FROM silver.brandwatch_mentions
    GROUP BY brand, DATE(ts)
    ORDER BY brand, date
    """
    df = con.execute(query).df()
    return df


def build_brand_week_panel(con: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Build a brand-week panel (essentially loads gold.weekly_panel with optional z-scores).
    
    Args:
        con: DuckDB connection. If None, creates a new connection.
    
    Returns:
        DataFrame with weekly panel data, optionally with z-scores for boycott_mentions.
    """
    if con is None:
        con = connect_brandwatch()
    
    # Load base weekly panel
    df = load_weekly_panel(con)
    
    # Add z-scores for boycott_mentions within each brand
    if 'boycott_mentions' in df.columns:
        for brand in df['brand'].unique():
            mask = df['brand'] == brand
            mean_boycott = df.loc[mask, 'boycott_mentions'].mean()
            std_boycott = df.loc[mask, 'boycott_mentions'].std()
            if std_boycott > 0:
                df.loc[mask, 'boycott_mentions_zscore'] = (
                    (df.loc[mask, 'boycott_mentions'] - mean_boycott) / std_boycott
                )
            else:
                df.loc[mask, 'boycott_mentions_zscore'] = 0.0
    
    return df


def build_starbucks_mena_panel(con: duckdb.DuckDBPyConnection = None) -> pd.DataFrame:
    """
    Build a Starbucks brand-week panel with global vs MENA boycott metrics.
    
    Separates boycott activity by region to identify MENA-specific boycott waves
    (e.g., Gaza/Palestine-related boycotts) vs global boycott activity.
    
    Args:
        con: DuckDB connection. If None, creates a new connection.
    
    Returns:
        DataFrame with columns:
        - week_start
        - mentions (global)
        - boycott_mentions (global)
        - boycott_pct (global)
        - mentions_mena
        - boycott_mentions_mena
        - boycott_pct_mena
    """
    if con is None:
        con = connect_brandwatch()
    
    # MENA country codes
    mena_countries = [
        'SAU', 'UAE', 'QAT', 'KWT', 'BHR', 'OMN',  # GCC
        'JOR', 'EGY', 'IRQ', 'LBN', 'PSE', 'SYR',  # Levant/North Africa
        'YEM', 'LBY', 'TUN', 'DZA', 'MAR', 'SDN'   # Additional MENA
    ]
    mena_list = "', '".join(mena_countries)
    
    query = f"""
    WITH base AS (
      SELECT
        brand,
        DATE_TRUNC('week', ts) AS week_start,
        country_code,
        is_boycott
      FROM silver.brandwatch_mentions
      WHERE brand = 'starbucks'
    )
    , agg AS (
      SELECT
        week_start,
        COUNT(*) AS mentions,
        SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS boycott_mentions
      FROM base
      GROUP BY week_start
    )
    , mena AS (
      SELECT
        week_start,
        COUNT(*) AS mentions_mena,
        SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS boycott_mentions_mena
      FROM base
      WHERE country_code IN ('{mena_list}')
      GROUP BY week_start
    )
    SELECT
      a.week_start,
      a.mentions,
      a.boycott_mentions,
      ROUND(100.0 * a.boycott_mentions / NULLIF(a.mentions, 0), 2) AS boycott_pct,
      COALESCE(m.mentions_mena, 0) AS mentions_mena,
      COALESCE(m.boycott_mentions_mena, 0) AS boycott_mentions_mena,
      CASE 
        WHEN COALESCE(m.mentions_mena, 0) > 0
        THEN ROUND(100.0 * m.boycott_mentions_mena / m.mentions_mena, 2)
        ELSE NULL 
      END AS boycott_pct_mena
    FROM agg a
    LEFT JOIN mena m USING (week_start)
    ORDER BY week_start
    """
    df = con.execute(query).df()
    if 'week_start' in df.columns:
        df['week_start'] = pd.to_datetime(df['week_start'])
    return df

