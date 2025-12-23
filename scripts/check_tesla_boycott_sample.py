#!/usr/bin/env python3
"""
Sanity-check the Tesla boycott events sample from RavenPack.

Prints summary statistics and writes a QA report.
"""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime

import pandas as pd

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))


def check_sample() -> None:
    """Load and validate the Tesla boycott events sample."""
    csv_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "tesla_boycott_events_2024_2025.csv"
    
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Tesla boycott events file not found: {csv_path}\n"
            "Run scripts/rp_pull_tesla_boycott_events.py first."
        )
    
    print("=" * 70)
    print("TESLA BOYCOTT EVENTS SAMPLE - QA CHECK")
    print("=" * 70)
    print()
    
    # Load data
    print(f"Loading: {csv_path.name}")
    df = pd.read_csv(csv_path)
    df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"])
    
    print(f"✅ Loaded {len(df):,} rows")
    print()
    
    # Basic statistics
    print("BASIC STATISTICS")
    print("-" * 70)
    print(f"Total rows: {len(df):,}")
    print(f"Unique documents: {df['rp_document_id'].nunique():,}")
    print(f"Unique sources: {df['rp_source_id'].nunique():,}")
    print(f"Unique providers: {df['rp_provider_id'].nunique():,}")
    print()
    
    # Date range
    print("DATE RANGE")
    print("-" * 70)
    print(f"Earliest: {df['timestamp_utc'].min()}")
    print(f"Latest: {df['timestamp_utc'].max()}")
    print(f"Date span: {(df['timestamp_utc'].max() - df['timestamp_utc'].min()).days} days")
    print()
    
    # Relevance scores
    print("RELEVANCE SCORES")
    print("-" * 70)
    if "entity_relevance" in df.columns:
        print(f"Entity relevance: min={df['entity_relevance'].min():.0f}, "
              f"max={df['entity_relevance'].max():.0f}, "
              f"mean={df['entity_relevance'].mean():.1f}")
    if "event_relevance" in df.columns:
        print(f"Event relevance: min={df['event_relevance'].min():.0f}, "
              f"max={df['event_relevance'].max():.0f}, "
              f"mean={df['event_relevance'].mean():.1f}")
    print()
    
    # Categories
    print("TOP 10 CATEGORIES")
    print("-" * 70)
    if "category" in df.columns:
        category_counts = df["category"].value_counts().head(10)
        for cat, count in category_counts.items():
            print(f"  {cat}: {count:,}")
    else:
        print("  (No category column)")
    print()
    
    # Topics
    print("TOP 10 TOPICS")
    print("-" * 70)
    if "topic" in df.columns:
        topic_counts = df["topic"].value_counts().head(10)
        for topic, count in topic_counts.items():
            print(f"  {topic}: {count:,}")
    else:
        print("  (No topic column)")
    print()
    
    # Groups
    print("TOP 10 GROUPS")
    print("-" * 70)
    if "group" in df.columns:
        group_counts = df["group"].value_counts().head(10)
        for group, count in group_counts.items():
            print(f"  {group}: {count:,}")
    else:
        print("  (No group column)")
    print()
    
    # Sentiment
    print("SENTIMENT")
    print("-" * 70)
    if "event_sentiment" in df.columns:
        print(f"Event sentiment: min={df['event_sentiment'].min():.2f}, "
              f"max={df['event_sentiment'].max():.2f}, "
              f"mean={df['event_sentiment'].mean():.2f}")
    if "document_sentiment" in df.columns:
        print(f"Document sentiment: min={df['document_sentiment'].min():.2f}, "
              f"max={df['document_sentiment'].max():.2f}, "
              f"mean={df['document_sentiment'].mean():.2f}")
    print()
    
    # Sample headlines
    print("SAMPLE HEADLINES (first 10)")
    print("-" * 70)
    if "title" in df.columns:
        for i, (idx, row) in enumerate(df.head(10).iterrows(), 1):
            title = str(row.get("title", ""))[:100] if pd.notna(row.get("title")) else "No title"
            ts = row["timestamp_utc"]
            print(f"{i}. [{ts.strftime('%Y-%m-%d')}] {title}")
    else:
        print("  (No title column)")
    print()
    
    # Write QA report
    qa_path = PROJECT_ROOT / "data" / "raw" / "ravenpack" / "tesla_boycott_events_2024_2025_qa.txt"
    with open(qa_path, "w") as f:
        f.write("TESLA BOYCOTT EVENTS - QA REPORT\n")
        f.write("=" * 70 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("\n")
        f.write(f"Total rows: {len(df):,}\n")
        f.write(f"Unique documents: {df['rp_document_id'].nunique():,}\n")
        f.write(f"Date range: {df['timestamp_utc'].min()} to {df['timestamp_utc'].max()}\n")
        f.write("\n")
        f.write("CATEGORIES:\n")
        if "category" in df.columns:
            for cat, count in df["category"].value_counts().head(20).items():
                f.write(f"  {cat}: {count}\n")
        f.write("\n")
        f.write("TOPICS:\n")
        if "topic" in df.columns:
            for topic, count in df["topic"].value_counts().head(20).items():
                f.write(f"  {topic}: {count}\n")
    
    print(f"✅ QA report saved to: {qa_path}")
    print()
    
    # Validation checks
    print("VALIDATION CHECKS")
    print("-" * 70)
    checks_passed = 0
    checks_total = 0
    
    checks_total += 1
    if len(df) > 0:
        print("✅ Has rows")
        checks_passed += 1
    else:
        print("❌ No rows found")
    
    checks_total += 1
    if "category" in df.columns:
        boycott_cats = df["category"].str.lower().str.contains("boycott|protest|demonstration", na=False)
        if boycott_cats.any():
            print(f"✅ Contains boycott/protest categories ({boycott_cats.sum()} rows)")
            checks_passed += 1
        else:
            print("⚠️  No boycott/protest categories found (may be in other fields)")
    else:
        print("⚠️  No category column")
    
    checks_total += 1
    if df["timestamp_utc"].min() >= pd.Timestamp("2024-01-01"):
        print("✅ Date range starts in 2024 or later")
        checks_passed += 1
    else:
        print(f"⚠️  Date range starts before 2024: {df['timestamp_utc'].min()}")
    
    print()
    print(f"Checks passed: {checks_passed}/{checks_total}")


if __name__ == "__main__":
    check_sample()

