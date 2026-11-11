"""Central configuration for paths used by the demo applications."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "demo_data" / "patients"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"


def data_dir(value: str | os.PathLike[str] | None = None) -> Path:
    """Return the patient-data directory, honouring HDE_DATA_DIR."""
    if value is not None:
        return Path(value).expanduser().resolve()
    return Path(os.environ.get("HDE_DATA_DIR", DEFAULT_DATA_DIR)).expanduser().resolve()


def output_dir(value: str | os.PathLike[str] | None = None) -> Path:
    """Return the output directory, honouring HDE_OUTPUT_DIR."""
    if value is not None:
        return Path(value).expanduser().resolve()
    return Path(os.environ.get("HDE_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)).expanduser().resolve()
