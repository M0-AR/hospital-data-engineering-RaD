# Research archive

These scripts are kept for transparency and historical context. They document how the clinical questions were explored before the tested package in `src/hospital_data_engineering/` was written.

## Status

- **Not maintained and not covered by the test suite.**
- Some imports refer to sibling modules that existed in the original folder layout.
- Some scripts expect a folder of de-identified patient files and may need small adjustments before they run.
- Data paths now read `HDE_DATA_DIR`, defaulting to the synthetic demo cohort. Never point them at ungoverned real data.

## What is here

| Folder | Topic |
|---|---|
| `archive/` | First-generation extraction and correction scripts |
| `bladder_infection/` | Exploratory microbiology analysis |
| `pipelines/` | Early blood-test, pathology, vitals, note and merge pipelines |
| `llm/` | Early language-model experiments |

## Where to look instead

- For supported search: `src/hospital_data_engineering/search.py`
- For PDF notes: `src/hospital_data_engineering/pdf.py`
- For cohort tables: `src/hospital_data_engineering/cohort.py`
- For REDCap expansion: `src/hospital_data_engineering/redcap.py`
- For clinical scoring: `src/hospital_data_engineering/models/`

If you want to promote one of these scripts into the supported package, add tests and a clear data contract first.
