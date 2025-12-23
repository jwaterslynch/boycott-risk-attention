#!/usr/bin/env python3
"""Step 3.2: Validate brand-day panel."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER1_FILE = OUTPUT_DIR / "layer1_clean_posts.parquet"
LAYER2_FILE = OUTPUT_DIR / "layer2_brand_day_panel.parquet"


def main():
    """Validate Layer 2 brand-day panel."""
    print("=" * 70)
    print("STEP 3.2: BRAND-DAY PANEL VALIDATION")
    print("=" * 70)
    print()
    
    # Load both layers
    print("Loading data...", end=" ", flush=True)
    layer1 = pd.read_parquet(LAYER1_FILE)
    layer2 = pd.read_parquet(LAYER2_FILE)
    print(f"✓ Layer 1: {len(layer1):,} posts, Layer 2: {len(layer2):,} brand-days")
    print()
    
    checks = []
    
    # Check 1: Every brand-day should have total_mentions >= unique_posts
    print("Check 1: total_mentions >= unique_posts...", end=" ", flush=True)
    invalid = layer2[layer2['total_mentions'] < layer2['unique_posts']]
    if len(invalid) == 0:
        print("✓ PASS")
        checks.append(("total_mentions >= unique_posts", True, 0))
    else:
        print(f"✗ FAIL ({len(invalid)} violations)")
        checks.append(("total_mentions >= unique_posts", False, len(invalid)))
    
    # Check 2: Sentiment shares should sum to ~1.0 (within rounding)
    print("Check 2: Sentiment shares sum to ~1.0...", end=" ", flush=True)
    layer2['sentiment_sum'] = layer2['pos_share'] + layer2['neg_share'] + layer2['neutral_share']
    # Only check rows where we have sentiment data
    has_sentiment = layer2['total_sentiment'] > 0
    sentiment_sums = layer2.loc[has_sentiment, 'sentiment_sum']
    
    # Allow for small rounding errors (0.99 to 1.01)
    invalid_sums = sentiment_sums[(sentiment_sums < 0.99) | (sentiment_sums > 1.01)]
    if len(invalid_sums) == 0:
        print("✓ PASS")
        checks.append(("Sentiment shares sum correctly", True, 0))
    else:
        print(f"✗ FAIL ({len(invalid_sums)} violations)")
        checks.append(("Sentiment shares sum correctly", False, len(invalid_sums)))
    
    # Check 3: No duplicate (brand, date_only) combinations
    print("Check 3: No duplicate (brand, date) combinations...", end=" ", flush=True)
    duplicates = layer2[layer2.duplicated(subset=['brand', 'date_only'], keep=False)]
    if len(duplicates) == 0:
        print("✓ PASS")
        checks.append(("No duplicate brand-days", True, 0))
    else:
        print(f"✗ FAIL ({len(duplicates)} duplicates)")
        checks.append(("No duplicate brand-days", False, len(duplicates)))
    
    # Check 4: Date range should be continuous-ish (flag gaps > 7 days)
    print("Check 4: Date range continuity...", end=" ", flush=True)
    # Check for each brand
    large_gaps = []
    for brand in layer2['brand'].unique():
        brand_data = layer2[layer2['brand'] == brand].sort_values('date_only')
        brand_data['date_diff'] = brand_data['date_only'].diff()
        gaps = brand_data[brand_data['date_diff'] > pd.Timedelta(days=7)]
        if len(gaps) > 0:
            large_gaps.append((brand, len(gaps)))
    
    if len(large_gaps) == 0:
        print("✓ PASS (no large gaps)")
        checks.append(("Date continuity", True, 0))
    else:
        print(f"⚠️  WARNING ({len(large_gaps)} brands with gaps > 7 days)")
        for brand, count in large_gaps:
            print(f"    {brand}: {count} gaps")
        checks.append(("Date continuity", False, len(large_gaps)))
    
    # Check 5: Spot check - compare aggregates to raw file counts for one brand-month
    print("Check 5: Spot check aggregation accuracy...", end=" ", flush=True)
    # Pick Starbucks March 2023
    test_brand = 'starbucks'
    test_date = pd.Timestamp('2023-03-15').date()
    
    # Get Layer 2 aggregate
    layer2_test = layer2[(layer2['brand'] == test_brand) & (layer2['date_only'] == test_date)]
    
    if len(layer2_test) == 1:
        layer2_count = layer2_test.iloc[0]['total_mentions']
        
        # Get Layer 1 count
        layer1_test = layer1[(layer1['brand'] == test_brand) & (layer1['date_only'] == test_date)]
        layer1_count = len(layer1_test)
        
        if layer2_count == layer1_count:
            print(f"✓ PASS (Starbucks {test_date}: {layer1_count} posts)")
            checks.append(("Aggregation accuracy", True, 0))
        else:
            print(f"✗ FAIL (Starbucks {test_date}: Layer 1={layer1_count}, Layer 2={layer2_count})")
            checks.append(("Aggregation accuracy", False, abs(layer1_count - layer2_count)))
    else:
        print("⚠️  SKIP (test date not found)")
        checks.append(("Aggregation accuracy", None, 0))
    
    # Check 6: echo_ratio should be >= 1.0 (total_echo >= unique_posts)
    print("Check 6: echo_ratio >= 1.0...", end=" ", flush=True)
    invalid_echo = layer2[layer2['echo_ratio'] < 1.0]
    if len(invalid_echo) == 0:
        print("✓ PASS")
        checks.append(("echo_ratio >= 1.0", True, 0))
    else:
        print(f"✗ FAIL ({len(invalid_echo)} violations)")
        checks.append(("echo_ratio >= 1.0", False, len(invalid_echo)))
    
    # Check 7: All brands and years represented
    print("Check 7: All brands and years represented...", end=" ", flush=True)
    expected_brands = {'starbucks', 'chipotle', 'wendy', 'krispy kreme', 'deliveroo'}
    expected_years = {2020, 2021, 2022, 2023}
    
    actual_brands = set(layer2['brand'].unique())
    actual_years = set(pd.to_datetime(layer2['date_only']).dt.year.unique())
    
    missing_brands = expected_brands - actual_brands
    missing_years = expected_years - actual_years
    
    if len(missing_brands) == 0 and len(missing_years) == 0:
        print("✓ PASS")
        checks.append(("All brands/years present", True, 0))
    else:
        print(f"✗ FAIL (missing: brands={missing_brands}, years={missing_years})")
        checks.append(("All brands/years present", False, len(missing_brands) + len(missing_years)))
    
    print()
    print("=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print()
    
    passed = sum(1 for _, status, _ in checks if status is True)
    total = sum(1 for _, status, _ in checks if status is not None)
    
    for check_name, status, value in checks:
        if status is True:
            print(f"✓ {check_name}")
        elif status is False:
            print(f"✗ {check_name}")
            if value > 0:
                print(f"    Value: {value}")
        else:
            print(f"⚠️  {check_name} (skipped)")
    
    print()
    print(f"Passed: {passed}/{total} checks")
    
    if passed == total:
        print("✅ All validation checks passed!")
    else:
        print("⚠️  Some checks failed - review before proceeding")
    
    print()
    
    # Create validation report
    create_validation_report(checks, layer2, passed, total)


def create_validation_report(checks, layer2, passed, total):
    """Create human-readable validation report."""
    report_path = OUTPUT_DIR / "BRAND_DAY_PANEL_VALIDATION.md"
    
    report = f"""# Brand-Day Panel Validation Report

**Date:** {pd.Timestamp.now().strftime('%Y-%m-%d')}  
**Step:** 3.2 - Validate brand-day panel

---

## VALIDATION RESULTS

**Status:** {passed}/{total} checks passed

"""
    
    for check_name, status, value in checks:
        if status is True:
            report += f"✅ **{check_name}**\n"
        elif status is False:
            report += f"❌ **{check_name}**"
            if value > 0:
                report += f" (Value: {value})"
            report += "\n"
        else:
            report += f"⚠️  **{check_name}** (skipped)\n"
    
    report += f"""
---

## DATA SUMMARY

**Total Brand-Days:** {len(layer2):,}  
**Date Range:** {layer2['date_only'].min()} to {layer2['date_only'].max()}  
**Brands:** {layer2['brand'].nunique()} ({', '.join(sorted(layer2['brand'].unique()))})

**Total Mentions:** {layer2['total_mentions'].sum():,}  
**Unique Posts:** {layer2['unique_posts'].sum():,}  
**Total Echoes:** {layer2['total_echo'].sum():,}

---

## STATISTICS

**Average mentions per brand-day:** {layer2['total_mentions'].mean():.1f}  
**Median mentions per brand-day:** {layer2['total_mentions'].median():.0f}  
**Max mentions in a single day:** {layer2['total_mentions'].max():,}

**Average echo_ratio:** {layer2['echo_ratio'].mean():.2f}  
**Median echo_ratio:** {layer2['echo_ratio'].median():.2f}

---

## NEXT STEPS

"""
    
    if passed == total:
        report += "✅ **All validation checks passed**\n"
        report += "✅ **Proceed to Phase 4 (Build Layer 3 - Event Flags)**\n"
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

