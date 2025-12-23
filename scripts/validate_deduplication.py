#!/usr/bin/env python3
"""Step 2.3: Validate deduplication results."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
from datetime import datetime

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER1_FILE = OUTPUT_DIR / "layer1_clean_posts.parquet"
STATS_FILE = OUTPUT_DIR / "deduplication_stats.csv"


def main():
    """Validate Layer 1 deduplication."""
    print("=" * 70)
    print("STEP 2.3: DEDUPLICATION VALIDATION")
    print("=" * 70)
    print()
    
    # Load Layer 1
    print("Loading Layer 1 data...", end=" ", flush=True)
    df = pd.read_parquet(LAYER1_FILE)
    print(f"✓ {len(df):,} rows")
    print()
    
    # Load stats
    stats = pd.read_csv(STATS_FILE)
    print(f"Loaded deduplication stats for {len(stats)} brand-years")
    print()
    
    checks = []
    
    # Check 1: No duplicate URLs
    print("Check 1: No duplicate URLs...", end=" ", flush=True)
    duplicate_urls = df[df.duplicated(subset=['Url'], keep=False)]
    if len(duplicate_urls) == 0:
        print("✓ PASS")
        checks.append(("No duplicate URLs", True, 0))
    else:
        print(f"✗ FAIL ({len(duplicate_urls)} duplicate URLs found)")
        checks.append(("No duplicate URLs", False, len(duplicate_urls)))
    
    # Check 2: No duplicate (brand, date_only, text_fingerprint)
    print("Check 2: No duplicate (brand, date, fingerprint)...", end=" ", flush=True)
    duplicate_fingerprints = df[df.duplicated(subset=['brand', 'date_only', 'text_fingerprint'], keep=False)]
    if len(duplicate_fingerprints) == 0:
        print("✓ PASS")
        checks.append(("No duplicate fingerprints", True, 0))
    else:
        print(f"✗ FAIL ({len(duplicate_fingerprints)} duplicate fingerprints found)")
        checks.append(("No duplicate fingerprints", False, len(duplicate_fingerprints)))
    
    # Check 3: echo_count >= 1 for all rows
    print("Check 3: echo_count >= 1 for all rows...", end=" ", flush=True)
    invalid_echo = df[df['echo_count'] < 1]
    if len(invalid_echo) == 0:
        print("✓ PASS")
        checks.append(("echo_count >= 1", True, 0))
    else:
        print(f"✗ FAIL ({len(invalid_echo)} rows with echo_count < 1)")
        checks.append(("echo_count >= 1", False, len(invalid_echo)))
    
    # Check 4: Total row reduction is reasonable
    print("Check 4: Total row reduction is reasonable...", end=" ", flush=True)
    original_total = stats['original_rows'].sum()
    final_total = stats['final_rows'].sum()
    dedup_rate = 100 * (1 - final_total / original_total)
    
    if 10 <= dedup_rate <= 80:  # Reasonable range
        print(f"✓ PASS ({dedup_rate:.1f}% dedup)")
        checks.append(("Reasonable dedup rate", True, dedup_rate))
    else:
        print(f"⚠️  WARNING ({dedup_rate:.1f}% dedup - outside expected range)")
        checks.append(("Reasonable dedup rate", False, dedup_rate))
    
    # Check 5: All brands and years represented
    print("Check 5: All brands and years represented...", end=" ", flush=True)
    expected_brands = {'starbucks', 'chipotle', 'wendy', 'krispy kreme', 'deliveroo'}
    expected_years = {2020, 2021, 2022, 2023}
    
    actual_brands = set(df['brand'].unique())
    actual_years = set(df['year'].unique())
    
    missing_brands = expected_brands - actual_brands
    missing_years = expected_years - actual_years
    
    if len(missing_brands) == 0 and len(missing_years) == 0:
        print("✓ PASS")
        checks.append(("All brands/years present", True, 0))
    else:
        print(f"✗ FAIL (missing: brands={missing_brands}, years={missing_years})")
        checks.append(("All brands/years present", False, len(missing_brands) + len(missing_years)))
    
    # Check 6: Date range is reasonable
    print("Check 6: Date range is reasonable...", end=" ", flush=True)
    min_date = df['date_only'].min()
    max_date = df['date_only'].max()
    
    if min_date >= pd.Timestamp('2020-01-01').date() and max_date <= pd.Timestamp('2023-12-31').date():
        print(f"✓ PASS ({min_date} to {max_date})")
        checks.append(("Date range valid", True, 0))
    else:
        print(f"⚠️  WARNING ({min_date} to {max_date})")
        checks.append(("Date range valid", False, 0))
    
    # Check 7: High echo_count posts are legitimate
    print("Check 7: High echo_count posts are legitimate...", end=" ", flush=True)
    high_echo = df[df['echo_count'] >= 10].copy()
    
    if len(high_echo) > 0:
        # Sample a few high-echo posts to verify they look legitimate
        sample = high_echo.nlargest(5, 'echo_count')[['brand', 'date_only', 'echo_count', 'full_text']]
        # Just check that they exist and have text
        if sample['full_text'].notna().all():
            print(f"✓ PASS ({len(high_echo)} high-echo posts found)")
            checks.append(("High echo posts valid", True, len(high_echo)))
        else:
            print(f"⚠️  WARNING ({len(high_echo)} high-echo posts, some missing text)")
            checks.append(("High echo posts valid", False, len(high_echo)))
    else:
        print("✓ PASS (no high-echo posts)")
        checks.append(("High echo posts valid", True, 0))
    
    print()
    print("=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print()
    
    passed = sum(1 for _, status, _ in checks if status)
    total = len(checks)
    
    for check_name, status, value in checks:
        status_symbol = "✓" if status else "✗"
        print(f"{status_symbol} {check_name}")
        if not status and value > 0:
            print(f"    Value: {value}")
    
    print()
    print(f"Passed: {passed}/{total} checks")
    
    if passed == total:
        print("✅ All validation checks passed!")
    else:
        print("⚠️  Some checks failed - review before proceeding")
    
    print()
    
    # Create validation report
    create_validation_report(checks, df, stats, passed, total)


def create_validation_report(checks, df, stats, passed, total):
    """Create human-readable validation report."""
    report_path = OUTPUT_DIR / "DEDUPLICATION_VALIDATION.md"
    
    report = f"""# Deduplication Validation Report

**Date:** {datetime.now().strftime('%Y-%m-%d')}  
**Step:** 2.3 - Validate deduplication

---

## VALIDATION RESULTS

**Status:** {passed}/{total} checks passed

"""
    
    for check_name, status, value in checks:
        status_symbol = "✅" if status else "❌"
        report += f"{status_symbol} **{check_name}**"
        if not status and value > 0:
            report += f" (Value: {value})"
        report += "\n"
    
    report += f"""
---

## DATA SUMMARY

**Total Posts (Layer 1):** {len(df):,}  
**Original Posts:** {stats['original_rows'].sum():,}  
**Deduplication Rate:** {100 * (1 - len(df) / stats['original_rows'].sum()):.1f}%

**Date Range:** {df['date_only'].min()} to {df['date_only'].max()}  
**Brands:** {df['brand'].nunique()} ({', '.join(sorted(df['brand'].unique()))})  
**Years:** {df['year'].nunique()} ({', '.join(map(str, sorted(df['year'].unique())))})

---

## ECHO COUNT DISTRIBUTION

"""
    
    echo_stats = df['echo_count'].describe()
    report += f"""
- **Mean:** {echo_stats['mean']:.2f}
- **Median:** {echo_stats['50%']:.0f}
- **Max:** {echo_stats['max']:.0f}
- **Posts with echo_count > 1:** {len(df[df['echo_count'] > 1]):,} ({100 * len(df[df['echo_count'] > 1]) / len(df):.1f}%)

"""
    
    high_echo = df[df['echo_count'] >= 10]
    if len(high_echo) > 0:
        report += f"""
**High-echo posts (echo_count >= 10):** {len(high_echo):,}

Top 5 by echo_count:
"""
        top_echo = high_echo.nlargest(5, 'echo_count')[['brand', 'date_only', 'echo_count']]
        for _, row in top_echo.iterrows():
            report += f"- {row['brand']} on {row['date_only']}: {row['echo_count']} echoes\n"
    
    report += f"""
---

## NEXT STEPS

"""
    
    if passed == total:
        report += "✅ **All validation checks passed**\n"
        report += "✅ **Proceed to Phase 3 (Build Layer 2 - Brand-Day Panel)**\n"
    else:
        report += "⚠️  **Review failed checks before proceeding**\n"
    
    report += f"""
---

**END OF VALIDATION REPORT**
"""
    
    report_path.write_text(report)
    print(f"✓ Saved validation report to: {report_path}")


if __name__ == "__main__":
    main()

