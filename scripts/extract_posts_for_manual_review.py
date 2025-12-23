#!/usr/bin/env python3
"""Extract 50 posts (25 boycott, 25 non-boycott) with full text for manual review."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import duckdb

from boycott_risk.brandwatch.connect import connect_brandwatch


def find_csv_for_post(brand: str, date: pd.Timestamp) -> Path | None:
    """Find the CSV file that should contain this post."""
    csv_base = Path("/Volumes/Jules Hardrive/data/brandwatch/csv_out")
    
    year = date.year
    brand_name = brand.title()  # Starbucks, Chipotle, etc.
    
    # Try different year directory formats
    year_dirs = [str(year), f"{year}_py", f"{year}_ss", f"{year} (1)"]
    
    for year_dir in year_dirs:
        csv_file = csv_base / year_dir / f"{brand_name}.csv"
        if csv_file.exists():
            return csv_file
    
    # Try 2023 directory (might be named differently)
    if year == 2023:
        csv_file = csv_base / "Brandwatch 2023" / f"{brand_name}.csv"
        if csv_file.exists():
            return csv_file
    
    return None


def extract_full_text_from_csv(csv_file: Path, url: str, mention_id: str = None) -> dict | None:
    """Extract full text for a post from CSV file."""
    try:
        # Read CSV in chunks to avoid memory issues
        chunk_size = 10000
        
        for chunk in pd.read_csv(csv_file, chunksize=chunk_size, low_memory=False):
            # Try to match by URL
            if 'Url' in chunk.columns or 'url' in chunk.columns:
                url_col = 'Url' if 'Url' in chunk.columns else 'url'
                # Extract post ID from URL
                url_parts = url.split('/')
                post_id = url_parts[-1] if url_parts else None
                
                if post_id:
                    matches = chunk[chunk[url_col].str.contains(post_id, na=False, regex=False)]
                    if len(matches) > 0:
                        row = matches.iloc[0]
                        return {
                            'Full Text': str(row.get('Full Text', '')),
                            'Title': str(row.get('Title', '')),
                            'Snippet': str(row.get('Snippet', '')),
                        }
            
            # Try to match by mention_id if available
            if mention_id and 'Mention Id' in chunk.columns:
                matches = chunk[chunk['Mention Id'] == mention_id]
                if len(matches) > 0:
                    row = matches.iloc[0]
                    return {
                        'Full Text': str(row.get('Full Text', '')),
                        'Title': str(row.get('Title', '')),
                        'Snippet': str(row.get('Snippet', '')),
                    }
    except Exception as e:
        print(f"    Error reading CSV: {e}")
        return None
    
    return None


def main():
    """Extract 50 posts with full text for manual review."""
    
    print("=" * 70)
    print("EXTRACTING POSTS WITH FULL TEXT FOR MANUAL REVIEW")
    print("=" * 70)
    print()
    
    con = connect_brandwatch(read_only=True)
    
    # Get 25 boycott-flagged posts (stratified)
    print("1. Sampling boycott-flagged posts...")
    print("-" * 70)
    
    # Starbucks Gaza period
    query_gaza = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        url,
        mention_id,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND is_boycott = TRUE
      AND ts >= '2023-10-15'
      AND ts < '2023-11-15'
    ORDER BY RANDOM()
    LIMIT 5
    """
    starbucks_gaza = con.execute(query_gaza).df()
    
    # Starbucks other
    query_starbucks = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        url,
        mention_id,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'starbucks'
      AND is_boycott = TRUE
      AND NOT (ts >= '2023-10-15' AND ts < '2023-11-15')
    ORDER BY RANDOM()
    LIMIT 5
    """
    starbucks_other = con.execute(query_starbucks).df()
    
    # Chipotle
    query_chipotle = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        url,
        mention_id,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'chipotle'
      AND is_boycott = TRUE
    ORDER BY RANDOM()
    LIMIT 5
    """
    chipotle = con.execute(query_chipotle).df()
    
    # Wendy's June 2021
    query_wendy_june = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        url,
        mention_id,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'wendy'
      AND is_boycott = TRUE
      AND ts >= '2021-06-01'
      AND ts < '2021-07-01'
    ORDER BY RANDOM()
    LIMIT 5
    """
    wendy_june = con.execute(query_wendy_june).df()
    
    # Wendy's other
    query_wendy = """
    SELECT 
        brand,
        ts as date,
        page_type as platform,
        url,
        mention_id,
        sentiment,
        language,
        country_code
    FROM silver.brandwatch_mentions
    WHERE brand = 'wendy'
      AND is_boycott = TRUE
      AND NOT (ts >= '2021-06-01' AND ts < '2021-07-01')
    ORDER BY RANDOM()
    LIMIT 5
    """
    wendy_other = con.execute(query_wendy).df()
    
    boycott_posts = pd.concat([
        starbucks_gaza,
        starbucks_other,
        chipotle,
        wendy_june,
        wendy_other
    ], ignore_index=True)
    boycott_posts['date'] = pd.to_datetime(boycott_posts['date'])
    boycott_posts['is_boycott'] = True
    
    print(f"  Selected {len(boycott_posts)} boycott-flagged posts")
    print()
    
    # Get 25 non-boycott posts from high-boycott weeks
    print("2. Sampling non-boycott posts from boycott weeks...")
    print("-" * 70)
    
    query_non = """
    WITH high_boycott_weeks AS (
        SELECT DISTINCT
            brand,
            DATE_TRUNC('week', ts) as week_start
        FROM silver.brandwatch_mentions
        WHERE is_boycott = TRUE
        GROUP BY brand, DATE_TRUNC('week', ts)
        HAVING COUNT(*) >= 10
        ORDER BY RANDOM()
        LIMIT 10
    )
    SELECT 
        m.brand,
        m.ts as date,
        m.page_type as platform,
        m.url,
        m.mention_id,
        m.sentiment,
        m.language,
        m.country_code
    FROM silver.brandwatch_mentions m
    INNER JOIN high_boycott_weeks bw 
        ON m.brand = bw.brand
        AND DATE_TRUNC('week', m.ts) = bw.week_start
    WHERE m.is_boycott = FALSE
    ORDER BY RANDOM()
    LIMIT 25
    """
    
    non_boycott_posts = con.execute(query_non).df()
    non_boycott_posts['date'] = pd.to_datetime(non_boycott_posts['date'])
    non_boycott_posts['is_boycott'] = False
    
    print(f"  Selected {len(non_boycott_posts)} non-boycott posts")
    print()
    
    con.close()
    
    # Combine and extract full text
    all_posts = pd.concat([boycott_posts, non_boycott_posts], ignore_index=True)
    
    print("3. Extracting full text from CSV files...")
    print("-" * 70)
    
    results = []
    found_count = 0
    not_found_count = 0
    
    for idx, post in all_posts.iterrows():
        brand = post['brand']
        date = post['date']
        url = post['url']
        mention_id = post.get('mention_id', None)
        
        csv_file = find_csv_for_post(brand, date)
        
        result = {
            'sample_id': idx + 1,
            'is_boycott': post['is_boycott'],
            'brand': brand,
            'date': date,
            'platform': post['platform'],
            'url': url,
            'sentiment': post['sentiment'],
            'language': post.get('language', ''),
            'country': post.get('country_code', ''),
            'csv_file': str(csv_file) if csv_file else 'NOT FOUND',
            'full_text': '',
            'title': '',
            'snippet': '',
        }
        
        if csv_file:
            text_data = extract_full_text_from_csv(csv_file, url, mention_id)
            if text_data:
                result['full_text'] = text_data.get('Full Text', '')
                result['title'] = text_data.get('Title', '')
                result['snippet'] = text_data.get('Snippet', '')
                found_count += 1
            else:
                not_found_count += 1
                result['full_text'] = '[NOT FOUND IN CSV]'
        else:
            not_found_count += 1
            result['full_text'] = '[CSV FILE NOT FOUND]'
        
        results.append(result)
        
        if (idx + 1) % 10 == 0:
            print(f"  Processed {idx + 1}/{len(all_posts)} posts...")
    
    print()
    print(f"  ✓ Found full text for {found_count} posts")
    print(f"  ⚠️  Could not find {not_found_count} posts")
    print()
    
    # Save to CSV for manual review
    output_df = pd.DataFrame(results)
    output_path = PROJECT_ROOT / "data" / "processed" / "posts_for_manual_review.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_df.to_csv(output_path, index=False)
    
    print("4. Saving results...")
    print("-" * 70)
    print(f"  Saved to: {output_path}")
    print()
    
    # Print summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print(f"Total posts extracted: {len(results)}")
    print(f"  Boycott-flagged: {len(boycott_posts)}")
    print(f"  Non-boycott: {len(non_boycott_posts)}")
    print()
    print(f"Full text found: {found_count}")
    print(f"Full text missing: {not_found_count}")
    print()
    print("Next steps:")
    print("  1. Open data/processed/posts_for_manual_review.csv")
    print("  2. Review 'full_text' column for each post")
    print("  3. Verify: Are boycott-flagged posts actually boycott discourse?")
    print("  4. Verify: Are non-boycott posts false negatives?")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()

