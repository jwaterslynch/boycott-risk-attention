#!/usr/bin/env python3
"""Analyze classifier accuracy from human-labeled samples."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Analyze human labels vs classifier labels."""
    print("=" * 70)
    print("ANALYZING CLASSIFIER ACCURACY")
    print("=" * 70)
    print()
    
    # Load labeled samples (try seeded file first, then original)
    seeded_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples_labeled_seed.csv"
    original_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples.csv"
    
    if seeded_path.exists():
        samples_path = seeded_path
        print(f"Using seeded file: {samples_path}")
    elif original_path.exists():
        samples_path = original_path
    else:
        print(f"❌ Samples file not found: {original_path}")
        print("   Run: python scripts/sample_boycott_classifier_examples.py")
        return
    
    df = pd.read_csv(samples_path)
    
    # Check if human_label exists
    if "human_label" not in df.columns:
        print("⚠️  No 'human_label' column found.")
        print("   Please add a 'human_label' column with values: boycott, non_boycott, unclear")
        print("   Then save the CSV and run this script again.")
        return
    
    # Filter to labeled rows
    labeled = df[df["human_label"].notna() & (df["human_label"] != "")].copy()
    
    if len(labeled) == 0:
        print("⚠️  No rows have been labeled yet.")
        print("   Please add 'human_label' values to the CSV and save.")
        return
    
    print(f"Analyzing {len(labeled)} labeled rows (out of {len(df)} total)")
    print()
    
    # Filter out "unclear" for accuracy calculation
    clear_labels = labeled[labeled["human_label"] != "unclear"].copy()
    
    if len(clear_labels) == 0:
        print("⚠️  All labels are 'unclear'. Need clear labels for accuracy calculation.")
        return
    
    print(f"Clear labels: {len(clear_labels)} (excluding 'unclear')")
    print()
    
    # Compute confusion matrix
    clear_labels["match"] = (
        clear_labels["classifier_label"] == clear_labels["human_label"]
    )
    
    # Breakdown
    print("=" * 70)
    print("CONFUSION MATRIX")
    print("=" * 70)
    print()
    
    confusion = pd.crosstab(
        clear_labels["classifier_label"],
        clear_labels["human_label"],
        margins=True,
    )
    print(confusion)
    print()
    
    # Accuracy metrics
    print("=" * 70)
    print("ACCURACY METRICS")
    print("=" * 70)
    print()
    
    overall_accuracy = clear_labels["match"].mean()
    print(f"Overall Accuracy: {overall_accuracy:.1%} ({clear_labels['match'].sum()}/{len(clear_labels)})")
    print()
    
    # Precision and Recall for "boycott" class
    tp = len(
        clear_labels[
            (clear_labels["classifier_label"] == "boycott")
            & (clear_labels["human_label"] == "boycott")
        ]
    )
    fp = len(
        clear_labels[
            (clear_labels["classifier_label"] == "boycott")
            & (clear_labels["human_label"] == "non_boycott")
        ]
    )
    fn = len(
        clear_labels[
            (clear_labels["classifier_label"] == "non_boycott")
            & (clear_labels["human_label"] == "boycott")
        ]
    )
    tn = len(
        clear_labels[
            (clear_labels["classifier_label"] == "non_boycott")
            & (clear_labels["human_label"] == "non_boycott")
        ]
    )
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    print("For 'boycott' class:")
    print(f"  True Positives (TP):  {tp}")
    print(f"  False Positives (FP): {fp}")
    print(f"  False Negatives (FN): {fn}")
    print(f"  True Negatives (TN):  {tn}")
    print()
    print(f"  Precision: {precision:.1%} (TP / (TP + FP))")
    print(f"  Recall:    {recall:.1%} (TP / (TP + FN))")
    print(f"  F1 Score:  {f1:.1%}")
    print()
    
    # Error analysis
    print("=" * 70)
    print("ERROR ANALYSIS")
    print("=" * 70)
    print()
    
    # False positives
    false_positives = clear_labels[
        (clear_labels["classifier_label"] == "boycott")
        & (clear_labels["human_label"] == "non_boycott")
    ]
    
    if len(false_positives) > 0:
        print(f"False Positives ({len(false_positives)}):")
        print("  (Classifier says boycott, but human says non_boycott)")
        for idx, row in false_positives.head(10).iterrows():
            print(f"    - {row['brand']} | {row['page_type']} | {row.get('url', '')[:60]}")
        if len(false_positives) > 10:
            print(f"    ... and {len(false_positives) - 10} more")
        print()
    
    # False negatives
    false_negatives = clear_labels[
        (clear_labels["classifier_label"] == "non_boycott")
        & (clear_labels["human_label"] == "boycott")
    ]
    
    if len(false_negatives) > 0:
        print(f"False Negatives ({len(false_negatives)}):")
        print("  (Classifier says non_boycott, but human says boycott)")
        for idx, row in false_negatives.head(10).iterrows():
            print(f"    - {row['brand']} | {row['page_type']} | {row.get('url', '')[:60]}")
        if len(false_negatives) > 10:
            print(f"    ... and {len(false_negatives) - 10} more")
        print()
    
    # Unclear labels
    unclear = labeled[labeled["human_label"] == "unclear"]
    if len(unclear) > 0:
        print(f"Unclear labels: {len(unclear)}")
        print("  (These were excluded from accuracy calculation)")
        print()
    
    # Save summary
    summary_path = PROJECT_ROOT / "data" / "processed" / "classifier_accuracy_summary.csv"
    
    summary = pd.DataFrame({
        "metric": [
            "overall_accuracy",
            "precision",
            "recall",
            "f1_score",
            "true_positives",
            "false_positives",
            "false_negatives",
            "true_negatives",
            "total_labeled",
            "unclear_labels",
        ],
        "value": [
            overall_accuracy,
            precision,
            recall,
            f1,
            tp,
            fp,
            fn,
            tn,
            len(labeled),
            len(unclear),
        ],
    })
    
    summary.to_csv(summary_path, index=False)
    print(f"✓ Saved accuracy summary: {summary_path}")
    print()
    
    print("=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  1. Review false positives/negatives to identify patterns")
    print("  2. Propose classifier improvements based on errors")
    print("  3. Update classifier patterns and re-run ETL if needed")


if __name__ == "__main__":
    main()

