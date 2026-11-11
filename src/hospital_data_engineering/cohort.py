"""Build a tidy, analysis-ready cohort from per-patient spreadsheets.

Input layout (synthetic demo or a private de-identified export)::

    <data_root>/
        DEMO-0001/
            blood_test.xlsx
            diagnose_list.xlsx
            medicin.xlsx
            miba.xlsx
            pato_bank.xlsx
            vitale.xlsx
        DEMO-0002/
            ...

The builder never needs a database. It is deliberately file-based so it can
run inside a hospital network without cloud access.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import openpyxl
import pandas as pd

from hospital_data_engineering.search import list_patient_ids

DATE_PATTERN = re.compile(r"\d{2}-\d{2}-\d{4}")
DATE_TIME_PATTERN = re.compile(r"\d{2}-\d{2}-\d{4} \d{2}:\d{2}")
BLOOD_HEADER_PATTERN = re.compile(r"^\d{2}-\d{2}-\d{2}\s")

VITAL_COLUMNS = {
    "Blodtryk": "vital_blood_pressure",
    "Puls": "vital_pulse",
    "Resp.frekv.": "vital_respiratory_rate",
    "Temperatur": "vital_temperature",
    "Temp.kilde": "vital_temperature_source",
    "Saturation": "vital_saturation",
    "Hovedomfang (cm)": "vital_head_circumference",
    "Vægt": "vital_weight",
    "Højde": "vital_height",
    "Body Mass Index": "vital_bmi",
}

TABLE_RENAMES = {
    "miba.xlsx": {
        "Prøvens art": "miba_sample_type",
        "Taget d.": "miba_collection_date",
        "Kvantitet": "miba_quantity",
        "Analyser": "miba_analysis",
        "Resistens": "miba_resistance",
        "Mikroskopi": "miba_microscopy",
    },
    "medicin.xlsx": {
        "Medication": "medicine_name",
        "Start-Date": "medicine_start_date",
        "End-Date": "medicine_end_date",
    },
    "diagnose_list.xlsx": {
        "note": "diagnose_note",
        "date": "diagnose_date",
    },
    "pato_bank.xlsx": {
        "Modtaget": "pato_received_date",
        "Serviceyder": "pato_service_provider",
        "Rekv.nr.": "pato_request_number",
        "Kategori": "pato_category",
        "Diagnoser": "pato_diagnoses",
        "Mat.nr.\tBeskrivelse af materiale/prøve": "pato_material",
        "Konklusion": "pato_conclusion",
        "Mikroskopi": "pato_microscopy",
        "Andre undersøgelser": "pato_other_investigations",
        "Makroskopi": "pato_macroscopy",
        "Kliniske oplysninger": "pato_clinical_information",
    },
}

DATE_COLUMNS = {
    "miba": ["miba_collection_date"],
    "medicin": ["medicine_start_date", "medicine_end_date"],
    "diagnose": ["diagnose_date"],
    "pato": ["pato_received_date"],
    "vital": ["vital_measurement_date"],
    "blood": ["blood_date"],
}

SECTION_FOR_FILE = {
    "miba.xlsx": "miba",
    "medicin.xlsx": "medicin",
    "diagnose_list.xlsx": "diagnose",
    "pato_bank.xlsx": "pato",
    "vitale.xlsx": "vital",
    "blood_test.xlsx": "blood",
}


def _normalise_text(value: object) -> object:
    if isinstance(value, str):
        return value.replace("_x000D_", "").replace("\xa0", " ").strip()
    return value


def read_table(data_root: str | Path, filename: str) -> pd.DataFrame:
    """Read one table from every patient folder and prepend ``patient_id``."""
    root = Path(data_root)
    frames: list[pd.DataFrame] = []
    for patient_id in list_patient_ids(root):
        path = root / patient_id / filename
        if not path.is_file():
            continue
        try:
            frame = pd.read_excel(path, header=0)
        except Exception:
            continue
        if frame.empty:
            continue
        frame.insert(0, "patient_id", patient_id)
        frames.append(frame)
    if not frames:
        return pd.DataFrame(columns=["patient_id"])
    combined = pd.concat(frames, ignore_index=True)
    for column in combined.columns:
        combined[column] = combined[column].map(_normalise_text)
    return combined


def read_blood_tests(data_root: str | Path) -> pd.DataFrame:
    """Parse the one-column ``blood_test.xlsx`` export into tidy rows."""
    root = Path(data_root)
    rows: list[dict] = []
    for patient_id in list_patient_ids(root):
        path = root / patient_id / "blood_test.xlsx"
        if not path.is_file():
            continue
        workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheet = workbook.active
        current_date: str | None = None
        for (cell_value,) in sheet.iter_rows(min_col=1, max_col=1, values_only=True):
            content = _normalise_text(cell_value)
            if not content:
                continue
            text = str(content)
            if BLOOD_HEADER_PATTERN.match(text):
                current_date = text.strip()
            elif current_date:
                rows.append(
                    {
                        "patient_id": patient_id,
                        "blood_date": current_date,
                        "blood_content": text,
                    }
                )
        workbook.close()
    return pd.DataFrame(rows)


def transform_vitals(frame: pd.DataFrame) -> pd.DataFrame:
    """Pivot the wide vitals export into one row per patient and timestamp."""
    if frame.empty:
        return pd.DataFrame(columns=["patient_id", "vital_measurement_date"])
    tidy: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
    value_column = "værdier" if "værdier" in frame.columns else frame.columns[1]
    date_columns = [
        column
        for column in frame.columns
        if column not in {"patient_id", value_column}
    ]
    for _, row in frame.iterrows():
        patient_id = str(row["patient_id"])
        measurement = str(row[value_column]).replace(":", "").strip()
        target = VITAL_COLUMNS.get(measurement)
        if not target:
            continue
        for column in date_columns:
            raw_value = _normalise_text(row[column])
            if raw_value is None or str(raw_value).lower() == "nan":
                continue
            match = DATE_TIME_PATTERN.search(str(column)) or DATE_PATTERN.search(str(column))
            measurement_date = match.group() if match else str(column)
            tidy[(patient_id, measurement_date)][target] = str(raw_value)
    if not tidy:
        return pd.DataFrame(columns=["patient_id", "vital_measurement_date"])
    rows = [
        {"patient_id": patient_id, "vital_measurement_date": measurement_date, **values}
        for (patient_id, measurement_date), values in tidy.items()
    ]
    return pd.DataFrame(rows)


def section_events(data_root: str | Path) -> dict[str, pd.DataFrame]:
    """Return one tidy event table per clinical section."""
    events: dict[str, pd.DataFrame] = {}
    for filename, section in SECTION_FOR_FILE.items():
        if filename == "blood_test.xlsx":
            frame = read_blood_tests(data_root)
        else:
            frame = read_table(data_root, filename)
            frame = frame.rename(columns=TABLE_RENAMES.get(filename, {}))
            if section == "vital":
                frame = transform_vitals(frame)
        for column in DATE_COLUMNS.get(section, []):
            if column in frame.columns:
                frame[column] = pd.to_datetime(frame[column], dayfirst=True, format="mixed", errors="coerce")
        events[section] = frame
    return events


def summarise(events: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per patient, with each event list serialised as JSON."""
    patient_ids: set[str] = set()
    for frame in events.values():
        if "patient_id" in frame.columns:
            patient_ids.update(frame["patient_id"].astype(str).unique())

    summary = pd.DataFrame({"patient_id": sorted(patient_ids)})
    for section, frame in events.items():
        if frame.empty or "patient_id" not in frame.columns:
            continue
        columns = [column for column in frame.columns if column != "patient_id"]
        grouped = frame.groupby("patient_id")[columns].agg(
            lambda series: json.dumps(
                [str(value) if not pd.isna(value) else "" for value in series],
                ensure_ascii=False,
            )
        )
        grouped.columns = [
            column if column.startswith(section) else f"{section}_{column}"
            for column in grouped.columns
        ]
        summary = summary.merge(grouped, on="patient_id", how="left")
    return summary


def write_cohort(data_root: str | Path, out_dir: str | Path) -> dict[str, Path]:
    """Build events and summary tables; return the written paths."""
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)
    events = section_events(data_root)
    paths: dict[str, Path] = {}
    for section, frame in events.items():
        path = output / f"{section}_events.csv"
        frame.to_csv(path, index=False)
        paths[f"{section}_events"] = path
    summary = summarise(events)
    summary_csv = output / "cohort_summary.csv"
    summary.to_csv(summary_csv, index=False)
    summary_xlsx = output / "cohort_summary.xlsx"
    summary.to_excel(summary_xlsx, index=False)
    paths["summary_csv"] = summary_csv
    paths["summary_xlsx"] = summary_xlsx
    return paths
