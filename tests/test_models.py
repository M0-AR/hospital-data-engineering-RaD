from datetime import date

import pytest

from hospital_data_engineering.models.patient import (
    FuhrmanGrade,
    Gender,
    LeibovichScore,
    Patient,
    determine_fuhrman_grade,
    determine_leibovich_score,
)
from hospital_data_engineering.models.recurrence import PatientRecurrenceData


def test_patient_accepts_valid_demographics():
    patient = Patient()
    patient.age = 64
    patient.bmi = 27.4
    patient.gender = Gender.FEMALE
    patient.diagnosis_date = date(2021, 3, 14)
    assert patient.age == 64
    assert patient.gender is Gender.FEMALE
    assert patient.to_dict()["diagnosis_date"] == date(2021, 3, 14)


@pytest.mark.parametrize("value", [-1, 121])
def test_patient_rejects_invalid_age(value):
    with pytest.raises(ValueError):
        Patient().age = value


@pytest.mark.parametrize("value", [9, 101])
def test_patient_rejects_invalid_bmi(value):
    with pytest.raises(ValueError):
        Patient().bmi = value


def test_fuhrman_grouping():
    assert determine_fuhrman_grade(1) is FuhrmanGrade.GRADE_1_2
    assert determine_fuhrman_grade(2) is FuhrmanGrade.GRADE_1_2
    assert determine_fuhrman_grade(3) is FuhrmanGrade.GRADE_3_4
    assert determine_fuhrman_grade(4) is FuhrmanGrade.GRADE_3_4


def test_leibovich_grouping_includes_boundary_six():
    assert determine_leibovich_score(0) is LeibovichScore.SCORE_0_3
    assert determine_leibovich_score(5) is LeibovichScore.SCORE_4_5
    assert determine_leibovich_score(6) is LeibovichScore.SCORE_ABOVE_6
    assert determine_leibovich_score(11) is LeibovichScore.SCORE_ABOVE_6


def test_recurrence_model_validates_charlson_and_biochemistry():
    recurrence = PatientRecurrenceData()
    recurrence.charlson_score = 3
    recurrence.tumor_size = 41.5
    recurrence.set_biochemistry_value("crp", 8.2)
    assert recurrence.charlson_score == 3
    assert recurrence.biochemistry["crp"] == 8.2
    with pytest.raises(ValueError):
        recurrence.charlson_score = 9
    with pytest.raises(KeyError):
        recurrence.set_biochemistry_value("unknown", 1)
