"""Expand a REDCap-style snapshot into tidy, auditable long tables.

A REDCap export often stores repeated events as list-like strings inside a
single cell. That is convenient for data entry and painful for analysis. This
module turns each section (microbiology, medication, diagnosis, pathology,
vitals, blood tests) into its own long table, one event per row, while keeping
the original patient identifier.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pandas as pd

SECTION_PREFIXES = {
    "miba": "miba",
    "medicine": "medicine",
    "diagnose": "diagnose",
    "pathology": "pato",
    "vitals": "vital",
    "blood": "blood",
}

DATE_PATTERN = re.compile(r"^(\d{2})[-./](\d{2})[-./](\d{4})$")


def parse_list(value: object) -> list[str]:
    """Parse a list-like cell into a list of strings, defensively."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return []
    try:
        parsed = ast.literal_eval(text)
        if isinstance(parsed, (list, tuple)):
            return [str(item) for item in parsed]
        return [str(parsed)]
    except (ValueError, SyntaxError):
        return [part.strip() for part in text.split(",") if part.strip()]


def normalise_date(value: object) -> object:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return value
    text = str(value).strip()
    match = DATE_PATTERN.match(text)
    if match:
        day, month, year = match.groups()
        return f"{year}-{month}-{day}"
    try:
        return pd.to_datetime(text, dayfirst=True, format="mixed", errors="coerce")
    except Exception:
        return value


def load_snapshot(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if "record_id" not in frame.columns:
        raise ValueError("Snapshot must contain a record_id column")
    if "patient_id" not in frame.columns:
        if "cpr" in frame.columns:
            frame = frame.rename(columns={"cpr": "patient_id"})
        else:
            frame["patient_id"] = frame["record_id"]
    return frame


def section_columns(frame: pd.DataFrame, prefix: str) -> list[str]:
    return [column for column in frame.columns if column.startswith(prefix)]


def expand_section(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
    """Explode every list column belonging to one section in lock-step."""
    columns = section_columns(frame, prefix)
    if not columns:
        return pd.DataFrame(columns=["record_id", "patient_id"])
    working = frame[["record_id", "patient_id", *columns]].copy()
    for column in columns:
        working[column] = working[column].map(parse_list)
    lengths = working[columns].map(len).max(axis=1)
    rows: list[dict] = []
    for _, row in working.iterrows():
        for index in range(int(lengths.loc[row.name])):
            record = {"record_id": row["record_id"], "patient_id": row["patient_id"]}
            for column in columns:
                values = row[column]
                record[column] = values[index] if index < len(values) else ""
            rows.append(record)
    return pd.DataFrame(rows)


def build_sections(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {name: expand_section(frame, prefix) for name, prefix in SECTION_PREFIXES.items()}


def normalise_sections(sections: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    for table in sections.values():
        for column in table.columns:
            if "date" in column:
                table[column] = table[column].map(normalise_date)
            elif table[column].dtype == object:
                table[column] = table[column].map(
                    lambda value: value.strip().lower() if isinstance(value, str) else value
                )
    return sections


def summarise(frame: pd.DataFrame, sections: dict[str, pd.DataFrame]) -> dict:
    summary = {
        "patients": int(frame["patient_id"].nunique()) if "patient_id" in frame else 0,
        "records": int(len(frame)),
        "sections": {name: int(len(table)) for name, table in sections.items()},
        "columns": list(frame.columns),
    }
    return summary


def write_outputs(
    snapshot_path: str | Path,
    out_dir: str | Path,
) -> dict[str, Path]:
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)
    frame = load_snapshot(snapshot_path)
    sections = normalise_sections(build_sections(frame))
    paths: dict[str, Path] = {}
    for section, table in sections.items():
        path = output / f"redcap_{section}.csv"
        table.to_csv(path, index=False)
        paths[section] = path
    summary_path = output / "redcap_summary.json"
    summary_path.write_text(
        json.dumps(summarise(frame, sections), indent=2),
        encoding="utf-8",
    )
    paths["summary"] = summary_path
    return paths
