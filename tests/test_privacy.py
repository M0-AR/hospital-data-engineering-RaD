import re
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "demo_data"
CPR_LIKE = re.compile(r"\b\d{6}-\d{4}\b")


def test_no_cpr_like_identifiers_in_demo_tables():
    for path in sorted((DATA / "patients").glob("*/*.xlsx")):
        frame = pd.read_excel(path, header=None)
        text = frame.astype(str).to_string()
        assert not CPR_LIKE.search(text), f"CPR-like identifier in {path}"


def test_no_cpr_like_identifiers_in_demo_notes():
    for path in sorted((DATA / "patients").glob("*/notater.pdf")):
        reader = PdfReader(path)
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        assert "SYNTHETIC DEMO DATA" in text
        assert not CPR_LIKE.search(text), f"CPR-like identifier in {path}"


def test_demo_patients_have_complete_file_sets():
    expected = {
        "blood_test.xlsx",
        "diagnose_list.xlsx",
        "medicin.xlsx",
        "miba.xlsx",
        "pato_bank.xlsx",
        "vitale.xlsx",
        "notater.pdf",
    }
    for patient in sorted((DATA / "patients").glob("*")):
        assert {path.name for path in patient.iterdir()} == expected
