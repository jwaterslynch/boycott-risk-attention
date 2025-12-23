#!/usr/bin/env python3
"""
Update the is_boycott classifier in silver.brandwatch_mentions.

NOTE: The text fields (Full Text, Title, Snippet) are not stored in silver.brandwatch_mentions.
They only exist in the raw CSV files. Therefore, updating is_boycott requires either:
1. Re-running the ETL with the new classifier logic (recommended)
2. Joining back to raw CSVs (slow, but possible)

This script provides:
- The new SQL pattern for use in ETL
- A preview of what would change (if we had text fields)
- Documentation of the changes
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import duckdb

from boycott_risk.brandwatch.connect import connect_brandwatch
from boycott_risk.config import PROJECT_ROOT


def get_refined_classifier_sql() -> str:
    """
    Return the SQL CASE expression for the refined is_boycott classifier.
    
    Refined rules (v2):
    - Contains: boycott, boycotting, boycotted
    - Contains: #boycott (hashtag)
    - Contains: don't buy, do not buy
    - REMOVED: ban (too many false positives from regulatory/policy contexts)
    """
    return """
    CASE
      WHEN lower(
        COALESCE("Full Text", '') || ' ' ||
        COALESCE("Title", '') || ' ' ||
        COALESCE("Snippet", '')
      ) LIKE '%boycott%'
         OR lower(
           COALESCE("Full Text", '') || ' ' ||
           COALESCE("Title", '') || ' ' ||
           COALESCE("Snippet", '')
         ) LIKE '%boycotting%'
         OR lower(
           COALESCE("Full Text", '') || ' ' ||
           COALESCE("Title", '') || ' ' ||
           COALESCE("Snippet", '')
         ) LIKE '%boycotted%'
         OR lower(
           COALESCE("Full Text", '') || ' ' ||
           COALESCE("Title", '') || ' ' ||
           COALESCE("Snippet", '')
         ) LIKE '%#boycott%'
         OR lower(
           COALESCE("Full Text", '') || ' ' ||
           COALESCE("Title", '') || ' ' ||
           COALESCE("Snippet", '')
         ) LIKE '%don''t buy%'
         OR lower(
           COALESCE("Full Text", '') || ' ' ||
           COALESCE("Title", '') || ' ' ||
           COALESCE("Snippet", '')
         ) LIKE '%do not buy%'
      THEN TRUE
      ELSE FALSE
    END
    """


def show_classifier_sql() -> None:
    """Show the new classifier SQL pattern for use in ETL."""
    print("=" * 70)
    print("BOYCOTT CLASSIFIER V2 - SQL PATTERN")
    print("=" * 70)
    print()
    print("Use this SQL CASE expression in your ETL when creating silver.brandwatch_mentions:")
    print()
    print("-" * 70)
    sql = get_refined_classifier_sql()
    print(sql)
    print("-" * 70)
    print()
    print("Changes from v1:")
    print("  ✓ Keep: boycott, boycotting, boycotted, #boycott")
    print("  ✓ Keep: don't buy, do not buy")
    print("  ✗ Remove: ban (too many false positives)")
    print()
    print("NOTE: Text fields (Full Text, Title, Snippet) must be available during ETL.")
    print("      They are not stored in silver.brandwatch_mentions.")


def update_boycott_classifier(dry_run: bool = False) -> None:
    """
    Show current stats and provide SQL pattern for ETL update.
    
    NOTE: Cannot update existing table because text fields aren't stored.
    This function shows current stats and provides the SQL pattern for re-running ETL.
    
    Args:
        dry_run: Not used (always informational)
    """
    print("=" * 70)
    print("BOYCOTT CLASSIFIER V2 - UPDATE GUIDE")
    print("=" * 70)
    print()
    print("⚠️  IMPORTANT: Text fields are not stored in silver.brandwatch_mentions")
    print("   They only exist in the raw CSV files.")
    print()
    print("To update is_boycott, you need to:")
    print("  1. Re-run the ETL script with the new classifier SQL (recommended)")
    print("  2. OR join back to raw CSVs to recompute (slow, but possible)")
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # Get current stats
    print("Current classifier stats:")
    current_stats = con.execute("""
        SELECT
          COUNT(*) AS total,
          SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) AS boycott_count,
          ROUND(100.0 * SUM(CASE WHEN is_boycott THEN 1 ELSE 0 END) / COUNT(*), 2) AS boycott_pct
        FROM silver.brandwatch_mentions
    """).df()
    
    print(f"  Total mentions: {current_stats['total'].iloc[0]:,}")
    print(f"  Boycott-flagged: {current_stats['boycott_count'].iloc[0]:,}")
    print(f"  Boycott %: {current_stats['boycott_pct'].iloc[0]:.2f}%")
    print()
    
    print("=" * 70)
    print("NEW CLASSIFIER SQL (for ETL)")
    print("=" * 70)
    print()
    sql = get_refined_classifier_sql()
    print(sql)
    print()
    
    print("=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print()
    print("1. Update your ETL script (/Volumes/Jules Hardrive/data/brandwatch/etl_brandwatch.sh)")
    print("   Replace the old is_boycott CASE expression with the one above")
    print()
    print("2. Re-run ETL to rebuild silver.brandwatch_mentions with new classifier")
    print()
    print("3. After ETL, rebuild derived tables:")
    print("   - python scripts/build_boycott_events_all_brands.py")
    print("   - python scripts/sample_boycott_classifier_examples.py")
    print()
    
    con.close()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Show updated is_boycott classifier SQL pattern"
    )
    parser.add_argument(
        "--sql-only",
        action="store_true",
        help="Show only the SQL pattern (for copying into ETL)"
    )
    
    args = parser.parse_args()
    
    if args.sql_only:
        show_classifier_sql()
    else:
        update_boycott_classifier()


if __name__ == "__main__":
    main()

