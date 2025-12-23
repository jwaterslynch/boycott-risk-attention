#!/usr/bin/env python3
"""Build combined boycott + news panel."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from boycott_risk.config import PROJECT_ROOT as PROJ_ROOT
from boycott_risk.features.combined_panel import save_combined_panel


def main() -> None:
    """Build and save combined boycott + news panel."""
    output_dir = PROJ_ROOT / "data" / "processed"
    save_combined_panel(output_dir=output_dir)


if __name__ == "__main__":
    main()

