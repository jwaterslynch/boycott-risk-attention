#!/usr/bin/env python3
"""
Pre-label classifier samples: auto-label obvious cases, leave ambiguous ones blank.

This seeds human_label for:
- Clear true positives (classifier says boycott + has boycott language) → boycott
- Clear true negatives (classifier says non_boycott + no boycott language) → non_boycott
- Ambiguous cases → left blank for manual review
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def has_boycott_language(text: str) -> bool:
    """
    Check if text contains explicit boycott language.
    
    Args:
        text: Text to check
    
    Returns:
        True if text contains boycott keywords
    """
    if not isinstance(text, str):
        return False
    
    t = text.lower()
    keywords = [
        'boycott',
        '#boycott',
        'boycotting',
        'boycotted',
        "don't buy",
        'do not buy',
    ]
    
    return any(k in t for k in keywords)


def row_has_boycott_language(row) -> bool:
    """Check if any text field in row contains boycott language."""
    text_cols = ['title', 'snippet', 'full_text']
    
    for col in text_cols:
        text = row.get(col, '')
        if has_boycott_language(str(text)):
            return True
    
    return False


def main():
    """Pre-label samples with obvious cases."""
    print("=" * 70)
    print("PRE-LABELING CLASSIFIER SAMPLES")
    print("=" * 70)
    print()
    
    input_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples.csv"
    output_path = PROJECT_ROOT / "data" / "processed" / "boycott_classifier_samples_labeled_seed.csv"
    
    if not input_path.exists():
        print(f"❌ Input file not found: {input_path}")
        print("   Run: python scripts/sample_boycott_classifier_examples.py")
        return
    
    df = pd.read_csv(input_path)
    
    # Ensure human_label exists (as string to avoid dtype issues)
    if 'human_label' not in df.columns:
        df['human_label'] = ''
    else:
        # Convert to string to avoid dtype warnings
        df['human_label'] = df['human_label'].astype(str).replace('nan', '')
    
    print(f"Loaded {len(df)} rows")
    print()
    
    # Count existing labels
    existing_labels = df['human_label'].notna() & (df['human_label'] != '')
    n_existing = existing_labels.sum()
    
    if n_existing > 0:
        print(f"⚠️  Found {n_existing} existing labels (will preserve)")
        print()
    
    # Pre-label obvious cases
    print("Pre-labeling obvious cases...")
    print()
    
    n_labeled_boycott = 0
    n_labeled_non_boycott = 0
    n_left_blank = 0
    
    for idx, row in df.iterrows():
        # Don't overwrite existing labels
        existing_label = str(row.get('human_label', '')).strip()
        if existing_label not in ['', 'nan', 'None']:
            continue
        
        classifier_label = str(row.get('classifier_label', '')).strip().lower()
        has_lang = row_has_boycott_language(row)
        
        if classifier_label == 'boycott' and has_lang:
            # Clear true positive: classifier says boycott + has boycott language
            df.at[idx, 'human_label'] = 'boycott'
            n_labeled_boycott += 1
        
        elif classifier_label == 'non_boycott' and not has_lang:
            # Clear true negative: classifier says non_boycott + no boycott language
            df.at[idx, 'human_label'] = 'non_boycott'
            n_labeled_non_boycott += 1
        
        else:
            # Ambiguous / possible error → leave blank for manual review
            df.loc[idx, 'human_label'] = ''
            n_left_blank += 1
    
    # Save seeded file
    df.to_csv(output_path, index=False)
    
    print("=" * 70)
    print("PRE-LABELING COMPLETE")
    print("=" * 70)
    print()
    print(f"Auto-labeled as 'boycott':     {n_labeled_boycott}")
    print(f"Auto-labeled as 'non_boycott':  {n_labeled_non_boycott}")
    print(f"Left blank for manual review:  {n_left_blank}")
    print()
    print(f"✓ Saved: {output_path}")
    print()
    print("Next steps:")
    print("  1. Open the seeded file in Excel/Numbers")
    print("  2. Filter to rows where human_label is blank")
    print("  3. Manually label the ambiguous cases")
    print("  4. Save and run: python scripts/analyze_classifier_accuracy.py")
    print()
    print("To use the seeded file, either:")
    print("  - Point analyze_classifier_accuracy.py at the seeded file, OR")
    print("  - Copy it over the original:")
    print("    cp data/processed/boycott_classifier_samples_labeled_seed.csv \\")
    print("       data/processed/boycott_classifier_samples.csv")


if __name__ == "__main__":
    main()

