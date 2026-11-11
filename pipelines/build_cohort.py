#!/usr/bin/env python3
"""CLI wrapper: build tidy cohort tables from per-patient spreadsheets."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hospital_data_engineering.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["cohort", *sys.argv[1:]]))
