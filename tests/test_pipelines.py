from pathlib import Path

import pandas as pd

from hospital_data_engineering.cohort import section_events, summarise, write_cohort
from hospital_data_engineering.redcap import parse_list, write_outputs

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "demo_data" / "patients"
SNAPSHOT = ROOT / "demo_data" / "redcap_snapshot.csv"


def test_section_events_are_tidy():
    events = section_events(DATA)
    assert set(events) == {"miba", "medicin", "diagnose", "pato", "vital", "blood"}
    assert not events["miba"].empty
    assert not events["blood"].empty
    assert "patient_id" in events["miba"].columns


def test_summary_has_one_row_per_patient():
    summary = summarise(section_events(DATA))
    assert len(summary) == 12
    assert summary["patient_id"].is_unique


def test_write_cohort_creates_expected_files(tmp_path):
    paths = write_cohort(DATA, tmp_path)
    assert paths["summary_csv"].is_file()
    summary = pd.read_csv(paths["summary_csv"])
    assert len(summary) == 12


def test_redcap_parse_list_handles_python_and_plain_values():
    assert parse_list("['a', 'b']") == ["a", "b"]
    assert parse_list("a, b") == ["a", "b"]
    assert parse_list(float("nan")) == []


def test_redcap_expansion_writes_sections(tmp_path):
    paths = write_outputs(SNAPSHOT, tmp_path)
    for section in ("miba", "medicine", "diagnose", "pathology", "vitals", "blood"):
        table = pd.read_csv(paths[section])
        assert not table.empty
        assert "patient_id" in table.columns
