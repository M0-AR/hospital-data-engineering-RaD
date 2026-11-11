from pathlib import Path

from hospital_data_engineering.pdf import extract_pages, search_pages
from hospital_data_engineering.search import (
    format_matches,
    list_patient_ids,
    search_all,
    search_patient,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "demo_data" / "patients"


def test_demo_cohort_is_present():
    ids = list_patient_ids(DATA)
    assert len(ids) == 12
    assert ids[0].startswith("DEMO-")


def test_search_patient_finds_medication():
    matches = search_patient(DATA, "DEMO-0001", "metformin")
    assert matches
    assert matches[0].table == "medicin.xlsx"
    assert "metformin" in matches[0].value.lower()


def test_search_all_respects_limit_and_formatting():
    matches = search_all(DATA, "metformin", limit=5)
    assert len(matches) == 5
    text = format_matches(matches)
    assert "match(es)" in text


def test_search_is_case_insensitive_and_empty_query_is_safe():
    assert search_patient(DATA, "DEMO-0001", "METFORMIN")
    assert search_patient(DATA, "DEMO-0001", "   ") == []


def test_pdf_notes_are_searchable():
    pages = extract_pages(DATA / "DEMO-0001" / "notater.pdf")
    assert len(pages) == 2
    assert "SYNTHETIC DEMO DATA" in pages[0]
    matches = search_pages(pages, "hematuria")
    assert len(matches) == 2
    assert matches[0].page == 1
