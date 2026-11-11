"""Search structured per-patient tables without a GUI.

The public demo uses :mod:`hospital_data_engineering.config` to locate
``demo_data/patients``. Point ``HDE_DATA_DIR`` at a private, de-identified
export to use the same functions on real cohorts.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

TABLE_SUFFIXES = {".xlsx", ".xls"}


@dataclass(frozen=True)
class Match:
    patient_id: str
    table: str
    row: int
    column: str
    value: str

    def as_dict(self) -> dict:
        return {
            "patient_id": self.patient_id,
            "table": self.table,
            "row": self.row,
            "column": self.column,
            "value": self.value,
        }


def list_patient_ids(root: str | Path) -> list[str]:
    """Return sorted patient folder names, ignoring hidden folders."""
    base = Path(root)
    if not base.is_dir():
        return []
    return sorted(
        child.name
        for child in base.iterdir()
        if child.is_dir() and not child.name.startswith(".")
    )


def iter_tables(patient_dir: str | Path) -> Iterator[tuple[str, pd.DataFrame]]:
    """Yield ``(filename, dataframe)`` for every spreadsheet in a patient folder."""
    directory = Path(patient_dir)
    if not directory.is_dir():
        return
    for path in sorted(directory.iterdir()):
        if path.suffix.lower() in TABLE_SUFFIXES and not path.name.startswith("~$"):
            try:
                yield path.name, pd.read_excel(path, header=0)
            except Exception:
                continue


def load_patient_tables(patient_dir: str | Path) -> dict[str, pd.DataFrame]:
    return dict(iter_tables(patient_dir))


def search_tables(
    tables: dict[str, pd.DataFrame],
    keyword: str,
    patient_id: str = "",
    *,
    limit: int | None = None,
) -> list[Match]:
    """Find a case-insensitive keyword in every cell of every table."""
    needle = (keyword or "").strip().lower()
    if not needle:
        return []
    matches: list[Match] = []
    for table_name, frame in tables.items():
        for row_index, row in frame.iterrows():
            for column in frame.columns:
                value = row[column]
                if pd.isna(value):
                    continue
                text = str(value)
                if needle in text.lower():
                    matches.append(
                        Match(
                            patient_id=patient_id,
                            table=table_name,
                            row=int(row_index) if str(row_index).isdigit() else 0,
                            column=str(column),
                            value=text,
                        )
                    )
                    if limit is not None and len(matches) >= limit:
                        return matches
    return matches


def search_patient(
    data_root: str | Path,
    patient_id: str,
    keyword: str,
    *,
    limit: int | None = None,
) -> list[Match]:
    patient_dir = Path(data_root) / patient_id
    return search_tables(load_patient_tables(patient_dir), keyword, patient_id, limit=limit)


def search_all(
    data_root: str | Path,
    keyword: str,
    *,
    patient_ids: Iterable[str] | None = None,
    limit: int | None = None,
) -> list[Match]:
    """Search every patient folder; stop at ``limit`` matches when supplied."""
    root = Path(data_root)
    ids = list(patient_ids) if patient_ids is not None else list_patient_ids(root)
    matches: list[Match] = []
    for patient_id in ids:
        remaining = None if limit is None else max(limit - len(matches), 0)
        if remaining == 0:
            break
        matches.extend(search_patient(root, patient_id, keyword, limit=remaining))
    return matches


def format_matches(matches: list[Match]) -> str:
    """Render matches as readable text for a terminal."""
    if not matches:
        return "No matches found."
    lines = [f"{len(matches)} match(es)"]
    for match in matches:
        snippet = " ".join(match.value.split())
        if len(snippet) > 180:
            snippet = snippet[:177] + "..."
        lines.append(
            f"- {match.patient_id} | {match.table} | row {match.row + 1} | {match.column}: {snippet}"
        )
    return "\n".join(lines)
