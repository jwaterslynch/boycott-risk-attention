#!/usr/bin/env python3
"""Build qualitative vignettes for each coded boycott event."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd

from boycott_risk.config import PROJECT_ROOT


def main():
    """Build event vignettes from coded data."""
    print("=" * 70)
    print("BUILDING EVENT VIGNETTES")
    print("=" * 70)
    print()
    
    # Load coded events
    coded_path = PROJECT_ROOT / "data" / "processed" / "boycott_events_coded.parquet"
    
    if not coded_path.exists():
        print(f"⚠️  Coded events not found: {coded_path}")
        return
    
    events = pd.read_parquet(coded_path)
    
    # Filter to coded events
    coded_events = events[
        events["theme_primary_mode"].notna() & (events["theme_primary_mode"] != "")
    ].copy()
    
    if len(coded_events) == 0:
        print("⚠️  No events have been coded yet.")
        return
    
    # Load text samples
    samples_path = PROJECT_ROOT / "data" / "processed" / "boycott_text_samples.csv"
    
    if not samples_path.exists():
        print(f"⚠️  Text samples not found: {samples_path}")
        return
    
    samples = pd.read_csv(samples_path)
    samples["week_start"] = pd.to_datetime(samples["week_start"]).dt.date
    coded_events["week_start"] = pd.to_datetime(coded_events["week_start"]).dt.date
    
    print(f"Building vignettes for {len(coded_events)} coded events...")
    print()
    
    # Build vignettes
    vignettes = []
    
    for idx, event in coded_events.iterrows():
        brand = event["brand"]
        week_start = event["week_start"]
        
        # Get text samples for this event
        event_samples = samples[
            (samples["brand"] == brand) & (samples["week_start"] == week_start)
        ]
        
        # Get top 5 samples (by timestamp or just first 5)
        top_samples = event_samples.head(5)
        
        # Build vignette
        vignette = f"""## {brand.title()} - {week_start}

**Theme:** {event.get('theme_primary_mode', 'N/A')}  
**Ideology:** {event.get('ideology_mode', 'N/A')}  
**Trigger:** {event.get('trigger_type_mode', 'N/A')}  
**News-backed:** {'Yes' if event.get('news_backed', False) else 'No'} ({event.get('rp_events', 0)} RP events)

**Intensity:**
- Boycott mentions: {event.get('boycott_mentions', 0):.0f}
- Boycott share: {event.get('boycott_share', 0):.2%}
- Negative sentiment: {event.get('neg_share', 0):.2%}

**Price Impact:**
- CAR (+5 days): {event.get('car', 0):.4f} ({event.get('car', 0):.2%})

**Sample Text:**
"""
        
        for i, (_, sample) in enumerate(top_samples.iterrows(), 1):
            text = sample.get("full_text", sample.get("title", sample.get("snippet", "")))
            if text and len(str(text)) > 0:
                # Truncate long text
                text_str = str(text)
                if len(text_str) > 500:
                    text_str = text_str[:500] + "..."
                vignette += f"\n{i}. {text_str}\n"
        
        vignettes.append(vignette)
    
    # Combine all vignettes
    output = "# Boycott Event Vignettes\n\n"
    output += f"Generated from {len(coded_events)} coded events.\n\n"
    output += "---\n\n"
    output += "\n\n---\n\n".join(vignettes)
    
    # Save
    output_path = PROJECT_ROOT / "EVENT_VIGNETTES.md"
    output_path.write_text(output, encoding="utf-8")
    
    print("=" * 70)
    print("VIGNETTES COMPLETE")
    print("=" * 70)
    print(f"\n✓ Saved {output_path}")
    print(f"  Events: {len(coded_events)}")
    print(f"  Total vignettes: {len(vignettes)}")


if __name__ == "__main__":
    main()

