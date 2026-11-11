#!/usr/bin/env python3
"""Generate a fully synthetic demo cohort for RenalInsight.

No real patient data is used. Every identifier is obviously fictional
(DEMO-0001 ...), every name is omitted, and every generated note is stamped
"SYNTHETIC DEMO DATA".

Usage:
    python tools/generate_demo_data.py
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo_data"
PATIENTS_DIR = DEMO / "patients"
DOCS_DATA = ROOT / "docs" / "data"

SEED = 20261111
rng = random.Random(SEED)


@dataclass
class DemoPatient:
    pid: str
    age: int
    sex: str
    stage: str
    grade: str
    leibovich: int
    subtype: str
    recurrence: bool
    diagnosis: date
    tumor_mm: int
    smoking: str
    hypertension: bool
    asa: int
    notes: list[str] = field(default_factory=list)


PATIENT_SEEDS = [
    ("DEMO-0001", 64, "Male", "pT1a", "G2", 2, "Clear cell RCC", False, date(2021, 3, 14), 28, "Former", True, 2),
    ("DEMO-0002", 71, "Female", "pT3a", "G3", 6, "Clear cell RCC", True, date(2020, 9, 2), 61, "Never", False, 2),
    ("DEMO-0003", 58, "Male", "pT1b", "G2", 3, "Papillary RCC", False, date(2022, 1, 20), 41, "Current", True, 3),
    ("DEMO-0004", 66, "Female", "pT2a", "G3", 5, "Clear cell RCC", False, date(2019, 6, 11), 74, "Former", False, 2),
    ("DEMO-0005", 74, "Male", "pT4", "G4", 9, "Clear cell RCC", True, date(2020, 2, 6), 96, "Former", True, 3),
    ("DEMO-0006", 49, "Female", "pT1a", "G1", 1, "Chromophobe RCC", False, date(2023, 4, 27), 22, "Never", False, 1),
    ("DEMO-0007", 62, "Male", "pT3b", "G3", 7, "Clear cell RCC", True, date(2019, 11, 8), 83, "Current", True, 3),
    ("DEMO-0008", 69, "Female", "pT2b", "G2", 4, "Papillary RCC", False, date(2022, 7, 15), 68, "Former", True, 2),
    ("DEMO-0009", 55, "Male", "pT1b", "G2", 3, "Clear cell RCC", False, date(2023, 2, 3), 45, "Never", False, 1),
    ("DEMO-0010", 77, "Female", "pT3a", "G4", 8, "Clear cell RCC", True, date(2018, 8, 21), 88, "Former", True, 4),
    ("DEMO-0011", 60, "Male", "pT1a", "G1", 0, "Oncocytoma", False, date(2024, 1, 12), 19, "Never", False, 1),
    ("DEMO-0012", 63, "Female", "pT2a", "G3", 5, "Clear cell RCC", False, date(2021, 10, 5), 70, "Former", True, 2),
]


def build_patients() -> list[DemoPatient]:
    patients = []
    for pid, age, sex, stage, grade, leib, subtype, rec, dx, size, smoke, htn, asa in PATIENT_SEEDS:
        notes = [
            "Synthetic follow-up note. No real person is represented.",
            f"Pathology review: {subtype}, {stage}, {grade}, tumour size {size} mm.",
            "Plan discussed at multidisciplinary team meeting; surveillance imaging scheduled.",
        ]
        patients.append(
            DemoPatient(pid, age, sex, stage, grade, leib, subtype, rec, dx, size, smoke, htn, asa, notes)
        )
    return patients


def write_blood_tests(patient: DemoPatient, out: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Blodprøver"
    labs = {
        "Hemoglobin": (11.5, 15.5, 1),
        "Leukocytes": (3.5, 9.5, 1),
        "Thrombocytes": (150, 400, 0),
        "Creatinine": (55, 105, 0),
        "eGFR": (55, 95, 0),
        "CRP": (1, 12, 1),
        "LDH": (120, 240, 0),
        "Calcium": (2.10, 2.55, 2),
        "Albumin": (34, 48, 0),
        "ALP": (40, 130, 0),
    }
    start = datetime.combine(patient.diagnosis, time()) - timedelta(days=120)
    for i in range(6):
        stamp = start + timedelta(days=95 * i, hours=8 + i)
        ws.append([f"{stamp:%d-%m-%y %H:%M}_x000D_"])
        for name, (lo, hi, decimals) in labs.items():
            value = round(rng.uniform(lo, hi), decimals)
            ws.append([f"{name}: {value}_x000D_"])
        ws.append(["_x000D_"])
    wb.save(out / "blood_test.xlsx")


def write_diagnoses(patient: DemoPatient, out: Path) -> None:
    rows = [
        ("Renal cell carcinoma, primary diagnosis (DC64)", f"{patient.diagnosis:%d-%m-%Y}"),
        ("Hypertension (DI10)", f"{patient.diagnosis - timedelta(days=400):%d-%m-%Y}"),
        ("Type 2 diabetes without complications (DE119)", f"{patient.diagnosis - timedelta(days=250):%d-%m-%Y}"),
    ]
    pd.DataFrame(rows, columns=["note", "date"]).to_excel(out / "diagnose_list.xlsx", index=False)


def write_medication(patient: DemoPatient, out: Path) -> None:
    meds = [
        ("Metformin 500 mg", "2021-02-11", "--"),
        ("Amlodipine 5 mg", "2020-06-18", "--"),
        ("Paracetamol 500 mg", "2023-01-08", "2023-01-18"),
        ("Ondansetron 4 mg", "2022-05-02", "2022-05-06"),
    ]
    pd.DataFrame(meds, columns=["Medication", "Start-Date", "End-Date"]).to_excel(
        out / "medicin.xlsx", index=False
    )


def write_microbiology(patient: DemoPatient, out: Path) -> None:
    rows = [
        ("Urine - midstream", "2023-03-04", "1. 10,000 CFU/mL", "Escherichia coli", "Ampicillin R; Nitrofurantoin S", "Mixed flora"),
        ("Blood culture", "2022-11-19", "No growth", "No growth", "-", "-"),
    ]
    pd.DataFrame(
        rows,
        columns=["Prøvens art", "Taget d.", "Kvantitet", "Analyser", "Resistens", "Mikroskopi"],
    ).to_excel(out / "miba.xlsx", index=False)


def write_pathology(patient: DemoPatient, out: Path) -> None:
    grade = patient.grade.replace("G", "")
    rows = [
        (
            "2022-04-12",
            "Synthetic Pathology Lab",
            f"SYN-{patient.pid[-4:]}-01",
            "Nephrectomy",
            f"{patient.subtype}; Fuhrman grade {grade}",
            "Kidney, left, partial nephrectomy",
            f"Renal cell carcinoma, {patient.stage}, Fuhrman grade {grade}.",
            "Clear cytoplasm, nested architecture, no sarcomatoid change.",
            "Immunohistochemistry consistent with the stated subtype.",
            f"Tumour size {patient.tumor_mm} mm; resection margin free.",
            "Synthetic specimen. No real patient material.",
        )
    ]
    pd.DataFrame(
        rows,
        columns=[
            "Modtaget",
            "Serviceyder",
            "Rekv.nr.",
            "Kategori",
            "Diagnoser",
            "Mat.nr.\tBeskrivelse af materiale/prøve",
            "Konklusion",
            "Mikroskopi",
            "Andre undersøgelser",
            "Makroskopi",
            "Kliniske oplysninger",
        ],
    ).to_excel(out / "pato_bank.xlsx", index=False)


def write_vitals(patient: DemoPatient, out: Path) -> None:
    dates = [f"{(patient.diagnosis + timedelta(days=30 * i)):%d-%m-%y %H:%M}" for i in range(4)]
    columns = ["værdier"] + dates
    rows = []
    measurements = {
        "Blodtryk": lambda: f"{rng.randint(112, 148)}/{rng.randint(68, 92)}",
        "Puls": lambda: str(rng.randint(58, 92)),
        "Resp.frekv.": lambda: str(rng.randint(12, 20)),
        "Temperatur": lambda: f"{rng.uniform(36.2, 37.4):.1f}",
        "Saturation": lambda: f"{rng.randint(94, 100)}",
        "Vægt": lambda: f"{rng.uniform(62, 96):.1f}",
        "Højde": lambda: f"{rng.uniform(160, 188):.0f}",
        "Body Mass Index": lambda: f"{rng.uniform(21, 31):.1f}",
    }
    for name, fn in measurements.items():
        rows.append([name] + [fn() for _ in dates])
    pd.DataFrame(rows, columns=columns).to_excel(out / "vitale.xlsx", index=False)


def write_notes_pdf(patient: DemoPatient, out: Path) -> None:
    pages = []
    for _ in range(1, 3):
        pages.append(
            [
                "SYNTHETIC DEMO DATA - NOT A REAL PATIENT RECORD",
                "",
                f"Patient: {patient.pid}",
                f"Age: {patient.age}    Sex: {patient.sex}",
                f"Diagnosis date: {patient.diagnosis:%d %B %Y}",
                f"Histology: {patient.subtype}",
                f"Stage: {patient.stage}    Grade: {patient.grade}",
                "",
                "Clinical summary",
                "The patient was referred after an incidental renal mass was found during",
                "an abdominal imaging study. Staging imaging showed a solitary renal tumour",
                "without distant metastases. The case was discussed at the multidisciplinary",
                "team meeting and a partial nephrectomy was recommended.",
                "",
                "Pathology",
                f"The specimen measured {patient.tumor_mm} mm. Histology confirmed {patient.subtype}.",
                f"Fuhrman grade {patient.grade.replace('G', '')}. Resection margins were free.",
                f"Leibovich recurrence score: {patient.leibovich}.",
                "",
                "Follow-up plan",
                "Surveillance with contrast-enhanced imaging at 6 and 12 months, then yearly.",
                "Blood pressure and renal function monitored in primary care.",
                "",
                "Keywords: hematuria, renal mass, nephrectomy, surveillance, oncology",
                "This document is generated for product demonstration only.",
            ]
        )

    with PdfPages(out / "notater.pdf") as pdf:
        for page, lines in enumerate(pages, start=1):
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.patch.set_facecolor("white")
            fig.text(0.08, 0.95, lines[0], fontsize=9, color="#b91c1c", weight="bold")
            fig.text(0.08, 0.90, "\n".join(lines[2:]), fontsize=10.5, va="top", family="DejaVu Sans")
            fig.text(0.08, 0.03, f"{patient.pid} | synthetic | page {page}", fontsize=8, color="#64748b")
            pdf.savefig(fig)
            plt.close(fig)


def write_redcap(patients: list[DemoPatient], out: Path) -> None:
    rows = []
    for idx, p in enumerate(patients, start=1):
        n_visits = rng.randint(2, 4)
        miba_sample = [rng.choice(["Urine - midstream", "Blood culture", "Wound swab"]) for _ in range(n_visits)]
        miba_date = [f"{(p.diagnosis + timedelta(days=40 * i)):%d.%m.%Y}" for i in range(n_visits)]
        meds = ["Metformin 500 mg", "Amlodipine 5 mg", "Paracetamol 500 mg"]
        diag = ["Renal cell carcinoma (DC64)", "Hypertension (DI10)"]
        blood_dates = [f"{(p.diagnosis + timedelta(days=30 * i)):%Y-%m-%d}" for i in range(4)]
        rows.append(
            {
                "record_id": 1000 + idx,
                "cpr": p.pid,
                "miba_sample_type": str(miba_sample),
                "miba_collection_date": str(miba_date),
                "miba_quantity": str(["1. 10,000 CFU/mL"] * n_visits),
                "miba_analysis": str(["Escherichia coli"] + ["No growth"] * (n_visits - 1)),
                "miba_resistance": str(["Ampicillin R|Nitrofurantoin S"] * n_visits),
                "miba_microscopy": str(["Mixed flora"] * n_visits),
                "medicines_name": str(meds),
                "medicine_start_date": str(["2021-02-11", "2020-06-18", "2023-01-08"]),
                "medicine_end_date": str(["--", "--", "2023-01-18"]),
                "diagnose_note": str(diag),
                "diagnose_date": str([f"{p.diagnosis:%d-%m-%Y}"] * 2),
                "pato_received_date": f"{p.diagnosis + timedelta(days=9):%d-%m-%Y}",
                "pato_service_provider": "Synthetic Pathology Lab",
                "pato_request_number": f"SYN-{p.pid[-4:]}-01",
                "pato_category": "Nephrectomy",
                "pato_diagnoses": f"{p.subtype}; Fuhrman grade {p.grade.replace('G','')}",
                "pato_material_description_of_smple": "Kidney, partial nephrectomy",
                "pato_conclusion": f"Renal cell carcinoma, {p.stage}",
                "pato_microscopy": "Nested architecture; no sarcomatoid change.",
                "pato_other_investigations": "Immunohistochemistry consistent.",
                "pato_macroscopy": f"Tumour size {p.tumor_mm} mm.",
                "pato_clinical_information": "Synthetic specimen.",
                "vitale_measurement_date": str(blood_dates[:2]),
                "vital_blood_pressure": str(["128/78", "134/82"]),
                "vital_pulse": str(["72", "76"]),
                "vital_respiratory_rate": str(["16", "16"]),
                "vital_temperature": str(["36.8", "36.7"]),
                "vital_saturation": str(["98", "97"]),
                "vital_weight": str(["78.4", "78.1"]),
                "vital_height": str(["174", "174"]),
                "vital_bodymassindex": str(["25.9", "25.8"]),
                "blood_date": str(blood_dates),
                "blood_hemoglobin": str([round(rng.uniform(11.8, 15.2), 1) for _ in range(4)]),
                "blood_leukocytes": str([round(rng.uniform(4.0, 8.8), 1) for _ in range(4)]),
                "blood_creatinine": str([round(rng.uniform(60, 100)) for _ in range(4)]),
                "blood_egfr": str([round(rng.uniform(58, 92)) for _ in range(4)]),
                "blood_crp": str([round(rng.uniform(1, 9), 1) for _ in range(4)]),
                "blood_ldh": str([round(rng.uniform(130, 220)) for _ in range(4)]),
            }
        )
    pd.DataFrame(rows).to_csv(out / "redcap_snapshot.csv", index=False)


def build_site_json(patients: list[DemoPatient], out: Path) -> None:
    stage_counts: dict[str, int] = {}
    subtype_counts: dict[str, int] = {}
    recurrence = 0
    for p in patients:
        stage_counts[p.stage] = stage_counts.get(p.stage, 0) + 1
        subtype_counts[p.subtype] = subtype_counts.get(p.subtype, 0) + 1
        recurrence += int(p.recurrence)

    series = []
    for i in range(12):
        series.append(
            {
                "month": f"2025-{i + 1:02d}",
                "cohort": 120 + i * 14 + (i % 3) * 6,
                "hours_saved": 40 + i * 9,
            }
        )

    payload = {
        "generated": "synthetic",
        "cohort_size": len(patients),
        "recurrence_rate": round(recurrence / len(patients) * 100, 1),
        "stage_counts": stage_counts,
        "subtype_counts": subtype_counts,
        "patients": [
            {
                "id": p.pid,
                "age": p.age,
                "sex": p.sex,
                "stage": p.stage,
                "grade": p.grade,
                "leibovich": p.leibovich,
                "subtype": p.subtype,
                "recurrence": p.recurrence,
                "tumour_mm": p.tumor_mm,
                "diagnosis": p.diagnosis.isoformat(),
                "diagnosis_label": f"{p.diagnosis:%B %Y}",
                "note_pages": 2,
                "summary": (
                    f"{p.subtype}, {p.stage}, Fuhrman {p.grade}. "
                    f"Tumour {p.tumor_mm} mm. Leibovich score {p.leibovich}."
                ),
                "visits": [
                    {
                        "date": (p.diagnosis + timedelta(days=offset)).isoformat(),
                        "label": label,
                    }
                    for offset, label in (
                        (0, "Diagnosis"),
                        (21, "MDT decision"),
                        (45, "Surgery"),
                        (180, "Follow-up"),
                        (365, "Surveillance"),
                    )
                ],
            }
            for p in patients
        ],
        "series": series,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "demo.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> None:
    if PATIENTS_DIR.exists():
        import shutil

        shutil.rmtree(PATIENTS_DIR)
    PATIENTS_DIR.mkdir(parents=True)

    patients = build_patients()
    for patient in patients:
        out = PATIENTS_DIR / patient.pid
        out.mkdir()
        write_blood_tests(patient, out)
        write_diagnoses(patient, out)
        write_medication(patient, out)
        write_microbiology(patient, out)
        write_pathology(patient, out)
        write_vitals(patient, out)
        write_notes_pdf(patient, out)

    write_redcap(patients, DEMO)
    build_site_json(patients, DOCS_DATA)
    print(f"Generated {len(patients)} synthetic patients in {PATIENTS_DIR}")
    print(f"Generated {DEMO / 'redcap_snapshot.csv'}")
    print(f"Generated {DOCS_DATA / 'demo.json'}")


if __name__ == "__main__":
    main()
