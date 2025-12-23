#!/usr/bin/env python3
"""Step 4.2: Create sample posts for manual classifier validation."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import numpy as np

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
LAYER1_FILE = OUTPUT_DIR / "layer1_clean_posts.parquet"
SAMPLE_OUTPUT = OUTPUT_DIR / "classifier_validation_sample.csv"


def main():
    """Create stratified sample for manual validation."""
    print("=" * 70)
    print("STEP 4.2: CREATE CLASSIFIER VALIDATION SAMPLE")
    print("=" * 70)
    print()
    
    # Load Layer 1
    print("Loading Layer 1...", end=" ", flush=True)
    df = pd.read_parquet(LAYER1_FILE)
    print(f"✓ {len(df):,} posts")
    print()
    
    # Separate boycott and non-boycott
    boycott_posts = df[df['is_boycott'] == True].copy()
    non_boycott_posts = df[df['is_boycott'] == False].copy()
    
    print(f"Boycott-flagged posts: {len(boycott_posts):,}")
    print(f"Non-boycott posts: {len(non_boycott_posts):,}")
    print()
    
    # Sample strategy: 50 posts total
    # - 25 boycott-flagged (stratified by match_type)
    # - 25 non-boycott (from high-activity days to catch false negatives)
    
    samples = []
    
    # Sample 1: Boycott-flagged posts (25 total)
    print("Sampling boycott-flagged posts...")
    boycott_match_types = boycott_posts['boycott_match_type'].value_counts()
    
    # Proportional sampling by match type
    target_boycott = 25
    for match_type, count in boycott_match_types.items():
        if match_type is None:
            continue
        proportion = count / len(boycott_posts)
        n_sample = max(1, int(target_boycott * proportion))
        
        match_posts = boycott_posts[boycott_posts['boycott_match_type'] == match_type]
        if len(match_posts) > 0:
            sampled = match_posts.sample(n=min(n_sample, len(match_posts)), random_state=42)
            samples.append(sampled)
            print(f"  {match_type:20s}: {len(sampled):>3} posts")
    
    # If we don't have 25, fill with random
    total_sampled = sum(len(s) for s in samples)
    if total_sampled < target_boycott:
        remaining = boycott_posts[~boycott_posts.index.isin(
            pd.concat(samples).index
        )].sample(n=target_boycott - total_sampled, random_state=42)
        samples.append(remaining)
        print(f"  {'random':20s}: {len(remaining):>3} posts")
    
    boycott_sample = pd.concat(samples).head(target_boycott)
    
    # Sample 2: Non-boycott posts from high-activity days (25 total)
    print()
    print("Sampling non-boycott posts from high-activity days...")
    
    # Find days with high boycott activity (potential false negatives)
    high_activity_days = boycott_posts.groupby(['brand', 'date_only']).size().nlargest(20).index
    
    # Get non-boycott posts from those same days
    non_boycott_high_activity = non_boycott_posts[
        non_boycott_posts.set_index(['brand', 'date_only']).index.isin(high_activity_days)
    ]
    
    if len(non_boycott_high_activity) >= 25:
        non_boycott_sample = non_boycott_high_activity.sample(n=25, random_state=42)
        print(f"  From high-activity days: {len(non_boycott_sample)} posts")
    else:
        # If not enough, supplement with random
        non_boycott_sample = non_boycott_high_activity.copy()
        remaining = non_boycott_posts[~non_boycott_posts.index.isin(non_boycott_sample.index)].sample(
            n=25 - len(non_boycott_sample), random_state=42
        )
        non_boycott_sample = pd.concat([non_boycott_sample, remaining])
        print(f"  From high-activity days: {len(non_boycott_high_activity)} posts")
        print(f"  Random supplement: {len(remaining)} posts")
    
    # Combine samples
    print()
    print("Combining samples...")
    all_samples = pd.concat([
        boycott_sample.assign(sample_type='boycott_flagged'),
        non_boycott_sample.assign(sample_type='non_boycott')
    ])
    
    # Select columns for review
    review_cols = [
        'sample_type',
        'brand',
        'date_only',
        'platform',
        'boycott_match_type',
        'is_boycott',
        'echo_count',
        'full_text',
        'sentiment',
        'country_code',
    ]
    
    review_cols = [c for c in review_cols if c in all_samples.columns]
    review_sample = all_samples[review_cols].copy()
    
    # Add review columns
    review_sample['manual_label'] = ''  # For manual labeling
    review_sample['notes'] = ''  # For notes
    
    # Sort by sample_type, then brand, then date
    review_sample = review_sample.sort_values(['sample_type', 'brand', 'date_only']).reset_index(drop=True)
    
    # Save
    print(f"Saving validation sample...", end=" ", flush=True)
    review_sample.to_csv(SAMPLE_OUTPUT, index=False)
    print(f"✓")
    print()
    
    print(f"✓ Saved {len(review_sample)} posts to: {SAMPLE_OUTPUT}")
    print()
    print("Sample breakdown:")
    print(f"  Boycott-flagged: {len(boycott_sample)} posts")
    print(f"  Non-boycott: {len(non_boycott_sample)} posts")
    print()
    print("=" * 70)
    print("MANUAL VALIDATION INSTRUCTIONS")
    print("=" * 70)
    print()
    print("1. Open the CSV file in Excel/Google Sheets")
    print("2. For each post, fill in 'manual_label':")
    print("   - 'TRUE' if it's genuinely boycott-related")
    print("   - 'FALSE' if it's not boycott-related")
    print("   - Add notes in 'notes' column if needed")
    print()
    print("3. After review, we'll calculate:")
    print("   - Precision: % of flagged posts that are TRUE")
    print("   - Recall (estimated): % of boycott posts that were flagged")
    print()
    print("4. Target: Precision >= 85%")
    print()
    print(f"File: {SAMPLE_OUTPUT}")
    print()


if __name__ == "__main__":
    main()

