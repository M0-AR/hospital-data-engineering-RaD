# RenalInsight

**Clinical data engineering for renal-cancer research — searchable, reproducible and privacy-first.**

[![CI](https://github.com/M0-AR/hospital-data-engineering-RaD/actions/workflows/ci.yml/badge.svg)](https://github.com/M0-AR/hospital-data-engineering-RaD/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2dd4bf.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-38bdf8.svg)](pyproject.toml)
[![Tests](https://img.shields.io/badge/tests-21%20passing-2dd4bf.svg)](tests)
[![Demo](https://img.shields.io/badge/demo-synthetic%20cohort-fb7185.svg)](docs/index.html)

[**Live interactive demo**](https://m0-ar.github.io/hospital-data-engineering-RaD/) · [**Beginner guide**](#-beginner-guide) · [**Quick start**](#quick-start) · [**Architecture**](#architecture)

![RenalInsight home page](assets/readme/hero.png)

## Abstract

Hospitals generate renal-cancer data in dozens of incompatible shapes: one Excel workbook per patient, PDF clinical notes, microbiology results, pathology reports, blood-test timelines and REDCap exports with repeated events squeezed into single cells. Analysing a cohort usually means weeks of manual copying, inconsistent column names and silent transcription errors.

**RenalInsight** is a small, open-source Python toolkit that turns that mess into clean, analysis-ready tables. It provides unified search across structured files, full-text search inside clinical-note PDFs, a cohort builder that writes tidy event tables plus a one-row-per-patient summary, a REDCap expansion module, and validated clinical models for stage, grade and recurrence risk. Three desktop apps make the same capabilities usable without a command line.

The repository ships with a **fully synthetic 12-patient demo cohort**, an interactive 3D website, a beginner guide, automated privacy checks and a test suite. No real patient data is included, and no data leaves the machine.

> **Who is this for?** Clinical researchers, hospital innovation teams, data-engineering students, health-tech founders and anyone who has ever received a folder of spreadsheets and been asked to “make a cohort”.

---

## 🌱 Beginner guide

**Read this and you are a professional. You will know more than most interview candidates.**

You do not need a medical degree or a computer-science degree. If you can copy a command into a terminal, you can run this project. The guide below explains every idea in plain language, in the order you need it.

### What you are building

You are building a **cohort**: a clean list of patients with the same condition, described by consistent columns. In this project the condition is renal-cell carcinoma (kidney cancer). A cohort lets a researcher ask questions such as:

- How many patients had a recurrence within two years?
- Which stage and grade combinations are most common?
- What medication was prescribed after surgery?
- Which clinical notes mention a specific symptom?

### The five ideas that matter

| Idea | Plain-language meaning |
|---|---|
| **PHI** | Protected health information — anything that can identify a person, such as a national ID number, name, address or exact date of birth. |
| **Synthetic data** | Fake data with realistic structure. It is safe to publish, share and practise on. Every patient here is invented. |
| **Tidy data** | One row per event, one column per variable. A table of medications has one row per prescription, not five prescriptions in one cell. |
| **Cohort** | The group of patients you are studying, assembled with consistent inclusion rules. |
| **Reproducible** | Anyone can run the same commands on the same inputs and get the same outputs. |

### Your first ten steps

1. **Install Python 3.10 or newer.** On Windows, tick “Add Python to PATH” during installation. On macOS or Linux, use your package manager or python.org.
2. **Get the project.**
   ```bash
   git clone https://github.com/M0-AR/hospital-data-engineering-RaD.git
   cd hospital-data-engineering-RaD
   ```
3. **Create an isolated environment.** This keeps the project’s libraries separate from the rest of your computer.
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # macOS / Linux
   .venv\Scripts\activate           # Windows PowerShell
   ```
4. **Install the toolkit.**
   ```bash
   pip install -e .
   ```
5. **Look at the demo cohort.** The repository already contains twelve synthetic patients. You can regenerate them at any time:
   ```bash
   python tools/generate_demo_data.py
   ```
6. **Search every table at once.**
   ```bash
   renalinsight search --query metformin --limit 5
   ```
7. **Search inside a PDF note.**
   ```bash
   renalinsight pdf-search --patient DEMO-0001 --query hematuria
   ```
8. **Build the analysis tables.**
   ```bash
   renalinsight cohort --out outputs/cohort
   ```
   Open `outputs/cohort/cohort_summary.csv` in Excel. You now have one row per patient.
9. **Try a desktop app.**
   ```bash
   python apps/search_app.py
   ```
   On Linux you may need `sudo apt install python3-tk` first.
10. **Prove it works.**
    ```bash
    pip install -e ".[dev]"
    pytest
    ```

### Words you will hear in interviews

- **Stage** describes how far the tumour has spread. `pT1a` means a pathologically confirmed T1 tumour of 4 cm or less, confined to the kidney.
- **Grade** describes how abnormal the cells look under a microscope. Fuhrman grades 1–4 are grouped here into 1–2 and 3–4.
- **Leibovich score** estimates recurrence risk after surgery for clear-cell kidney cancer. It is a conversation aid, not a diagnosis.
- **REDCap** is a widely used clinical data-capture platform. Its exports often store repeated events as list-like text.
- **ETL** means extract, transform, load: taking raw files, cleaning them and writing analysis-ready tables.
- **Data dictionary** is the document that explains what every column means.

### What you can honestly claim afterwards

You will have run a reproducible clinical-data pipeline, handled spreadsheet and PDF inputs, expanded repeated events, applied validated clinical scoring, written automated privacy tests, and published a static demo site. That is a real portfolio project — not a tutorial you copied.

[Back to top](#renalinsight)

---

## Table of contents

- [Abstract](#abstract)
- [Beginner guide](#-beginner-guide)
- [What it does](#what-it-does)
- [See it in action](#see-it-in-action)
- [Quick start](#quick-start)
- [Command line](#command-line)
- [Desktop apps](#desktop-apps)
- [Architecture](#architecture)
- [Data model](#data-model)
- [Clinical model](#clinical-model)
- [Privacy and governance](#privacy-and-governance)
- [Testing and CI](#testing-and-ci)
- [Publishing the website](#publishing-the-website)
- [Project structure](#project-structure)
- [Use cases](#use-cases)
- [Limitations](#limitations)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Citation](#citation)

---

## What it does

| Capability | What it means for you |
|---|---|
| **Unified search** | One query searches medication, microbiology, pathology, vitals, diagnoses and blood tests across every patient folder. |
| **PDF note search** | Finds a phrase inside clinical notes and tells you the patient and page number. |
| **Cohort builder** | Writes one tidy event table per data type plus a one-row-per-patient summary. |
| **REDCap expansion** | Converts list-like REDCap cells into one row per event, aligned across fields. |
| **Clinical scoring** | Validates patient fields and calculates Fuhrman grouping and Leibovich recurrence scores. |
| **Desktop apps** | Three Tkinter tools for people who prefer buttons to commands. |
| **Privacy checks** | A test fails if CPR-like identifiers appear in the synthetic cohort. |
| **Static demo site** | An interactive 3D page with a cohort explorer, learning path, quiz and ROI calculator. |

### Before and after

**Before:** twelve folders, seven file types, repeated events inside cells, notes locked in PDFs, and no consistent patient summary.

**After:** six tidy CSV tables and one summary table with twelve rows — ready for Excel, pandas, R or a BI tool.

```text
outputs/cohort/
├── miba_events.csv          # one row per microbiology event
├── medicin_events.csv       # one row per medication
├── diagnose_events.csv      # one row per diagnosis
├── pato_events.csv          # one row per pathology report
├── vital_events.csv         # one row per vital-sign measurement
├── blood_events.csv         # one row per blood-test panel
├── cohort_summary.csv       # one row per patient
└── cohort_summary.xlsx      # the same summary for Excel users
```

---

## See it in action

![Cohort explorer](assets/readme/demo.gif)

*Filter the synthetic cohort, open a patient and inspect the care timeline.*

![Quiz](assets/readme/quiz.gif)

*Six questions with explanations. A score of 5 or 6 means you understand the essentials.*

| Cohort explorer | Learning path | Quiz |
|---|---|---|
| ![Cohort explorer](assets/readme/cohort.png) | ![Learning path](assets/readme/learning.png) | ![Quiz](assets/readme/quiz.png) |

![Mobile view](assets/readme/mobile.png)

The site is fully static. It loads `docs/data/demo.json`, works on GitHub Pages, and can be opened locally with any static web server.

---

## Quick start

### Requirements

- Python 3.10 or newer
- pip
- No database, cloud account or API key

### Install

```bash
git clone https://github.com/M0-AR/hospital-data-engineering-RaD.git
cd hospital-data-engineering-RaD
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows PowerShell
pip install -e .
```

### Run against the included synthetic cohort

```bash
# 1. Search every structured table
renalinsight search --query metformin --limit 5

# 2. Search inside clinical-note PDFs
renalinsight pdf-search --patient DEMO-0001 --query hematuria

# 3. Build tidy cohort tables
renalinsight cohort --out outputs/cohort

# 4. Expand a REDCap snapshot
renalinsight redcap --input demo_data/redcap_snapshot.csv --out outputs/redcap
```

All commands accept `--json` where it makes sense, so the output can feed another script.

### Regenerate the demo data

The synthetic cohort is committed so the project works immediately. To rebuild it:

```bash
python tools/generate_demo_data.py
```

This rewrites `demo_data/patients/`, `demo_data/redcap_snapshot.csv` and `docs/data/demo.json`. Every note is stamped **SYNTHETIC DEMO DATA**.

### Run the tests

```bash
pip install -e ".[dev]"
pytest
```

Expected: **21 passed**. The suite covers the clinical models, search, PDF extraction, cohort output, REDCap expansion and a privacy scan for CPR-like identifiers.

---

## Command line

```text
renalinsight --help
renalinsight search   --query TEXT [--patient ID] [--data PATH] [--limit N] [--json]
renalinsight pdf-search --query TEXT --patient ID [--data PATH] [--json]
renalinsight cohort   [--data PATH] [--out PATH]
renalinsight redcap   --input CSV [--out PATH]
renalinsight --version
```

| Command | Input | Output |
|---|---|---|
| `search` | keyword | matching cells with patient, file, row and field |
| `pdf-search` | keyword + patient | matching pages with a text preview |
| `cohort` | patient folders | six event CSVs + summary CSV/XLSX |
| `redcap` | one REDCap CSV | six long CSVs + `redcap_summary.json` |

By default `--data` points to `demo_data/patients`. Point it at any folder that follows the same layout when you have governed, non-public data.

---

## Desktop apps

| App | Launch | What it does |
|---|---|---|
| Table search | `python apps/search_app.py` | Searches all structured tables for a keyword. |
| Blood-test timeline | `python apps/blood_test_app.py` | Plots haemoglobin, leukocytes and creatinine over time. |
| Note search | `python apps/pdf_search_app.py` | Searches PDF notes and shows the matching page. |

The apps read the same `demo_data/patients` folder. On a headless server they will not open a window; use the command line instead.

---

## Architecture

```text
patient folders (xlsx + pdf)          REDCap CSV
        │                                 │
        ▼                                 ▼
  search / pdf modules              redcap module
        │                                 │
        ├──────────────┬──────────────────┤
        ▼              ▼                  ▼
   cohort builder   clinical models   summary.json
        │              │                  │
        └──────────────┴─────────┬────────┘
                                 ▼
                   CSV · XLSX · JSON · tests
```

| Layer | Location | Responsibility |
|---|---|---|
| Domain models | `src/hospital_data_engineering/models/` | Patient, recurrence and analyzer objects with validation |
| Clinical mappings | `src/hospital_data_engineering/clinical/` | Stage, grade, subtype and score mappings |
| Readers | `search.py`, `pdf.py` | Excel, CSV and PDF extraction |
| Transformers | `cohort.py`, `redcap.py` | Tidy event tables and summaries |
| Interfaces | `cli.py`, `apps/` | Command line and desktop GUIs |
| Demo | `tools/generate_demo_data.py` | Deterministic synthetic cohort |
| Website | `docs/` | Static interactive demo |

The package uses a `src/` layout so tests run against the installed package, not against stray files in the repository root.

---

## Data model

Each patient folder contains the same file names:

```text
DEMO-0001/
├── blood_test.xlsx
├── diagnose_list.xlsx
├── medicin.xlsx
├── miba.xlsx
├── pato_bank.xlsx
├── vitale.xlsx
└── notater.pdf
```

The cohort builder reads each file into a typed event frame:

- `miba_events` — sample type, collection date, quantity, analysis, resistance, microscopy
- `medicin_events` — medicine name, start date, end date
- `diagnose_events` — diagnosis text, date
- `pato_events` — received date, provider, request number, category, diagnosis, conclusion and microscopy fields
- `vital_events` — measurement date, blood pressure, pulse, respiration, temperature, saturation, weight, height, BMI
- `blood_events` — date plus haemoglobin, leukocytes, creatinine, eGFR, CRP and LDH
- `cohort_summary` — one row per patient, joining the first event of each section

The REDCap module applies the same idea to a single CSV. It parses Python-style lists, JSON-style lists and comma-separated text, then expands each section in lock-step so a microbiology sample keeps its matching date and resistance result.

### Data dictionary conventions

- Dates are normalised to ISO `YYYY-MM-DD` where a date is detected.
- Text values are trimmed and lower-cased for matching, while the source files remain untouched.
- Patient identifiers are repeated in every event table so joins are explicit.
- No output file contains a national ID number; the demo uses `DEMO-0001`-style identifiers.

---

## Clinical model

The package exposes simple, validated objects rather than free-floating dictionaries.

```python
from hospital_data_engineering.models.patient import Patient, Gender
from hospital_data_engineering.models.recurrence import PatientRecurrenceData

patient = Patient()
patient.age = 64
patient.bmi = 27.4
patient.gender = Gender.MALE
patient.diagnosis_date = "2021-03-14"

recurrence = PatientRecurrenceData()
recurrence.charlson_score = 3
recurrence.tumor_size = 28.0
recurrence.set_biochemistry_value("crp", 8.2)
```

| Model | Validates | Used for |
|---|---|---|
| `Patient` | age, BMI, dates, sex, stage/grade, symptoms and comorbidities | cohort description |
| `PatientRecurrenceData` | Charlson score, tumour size, biochemistry keys, recurrence site | recurrence analysis |
| `PatientAnalyzer` | combines the two | derived clinical summaries |

Fuhrman grade is grouped into **1–2** and **3–4**. The Leibovich score is grouped into **0–3**, **4–5** and **6+** (the published upper group includes 6 and above). Invalid values raise an error instead of silently producing a wrong table.

> **Clinical safety:** this is research software. It is not a medical device, does not provide a diagnosis, and has not been validated for clinical decision-making. Stage, grade and recurrence risk must always be confirmed by a qualified clinician.

---

## Privacy and governance

This repository contains **synthetic data only**.

- All twelve patients are invented. Identifiers are `DEMO-0001` to `DEMO-0012`.
- Clinical notes are generated PDFs stamped **SYNTHETIC DEMO DATA**.
- `tests/test_privacy.py` scans every demo workbook and PDF for CPR-like patterns (`ddmmyy-dddd`).
- The site fetches only aggregate demo JSON; there is no backend and no analytics.
- The command-line tools read local files and write local files. Nothing is uploaded.

If you use the toolkit with real data:

1. Keep the data in an approved, access-controlled environment.
2. Do not commit it to git, even to a private repository, unless your governance policy explicitly allows it.
3. De-identification is more than deleting names. Dates, free text and rare combinations can re-identify people.
4. Complete your local information-governance, security and validation review before clinical use.
5. Report a suspected data exposure privately — see [SECURITY.md](SECURITY.md).

The `.gitignore` ignores spreadsheets, CSVs and PDFs by default, and re-includes only the synthetic demo cohort. This is a safety net, not a substitute for review.

---

## Testing and CI

```bash
pytest
```

The suite is intentionally small and readable:

| Test file | Covers |
|---|---|
| `tests/test_models.py` | validation, Fuhrman grouping, Leibovich boundary at 6, recurrence fields |
| `tests/test_search.py` | patient discovery, structured search, PDF extraction and page matching |
| `tests/test_pipelines.py` | tidy cohort output, summary shape, REDCap list parsing and expansion |
| `tests/test_privacy.py` | CPR-like identifier scan and complete demo file sets |

Continuous integration runs the suite on Python 3.10, 3.11 and 3.12. The workflow lives in `.github/workflows/ci.yml`.

---

## Publishing the website

The site is plain HTML, CSS and JavaScript in `docs/`. `docs/.nojekyll` tells GitHub Pages to serve the files as-is.

1. Push the repository to GitHub.
2. Open **Settings → Pages**.
3. Choose **Deploy from a branch**.
4. Select branch **main** and folder **/docs**.
5. Save. The site appears at `https://<user>.github.io/hospital-data-engineering-RaD/`.

To preview locally:

```bash
python3 -m http.server 8000 --directory docs
```

Then open `http://localhost:8000`. Opening `index.html` directly from disk will block `fetch()` in some browsers, so use a local server.

---

## Project structure

```text
hospital-data-engineering-RaD/
├── apps/                         # Tkinter desktop apps
├── assets/readme/                # screenshots and GIFs used here
├── demo_data/                    # synthetic patients + REDCap snapshot
├── docs/                         # static interactive website
│   ├── assets/social-preview.png
│   ├── data/demo.json
│   └── index.html
├── pipelines/                    # thin CLI wrappers
├── research/                     # archived exploratory analysis by topic
├── scripts/                      # screenshot and social-card helpers
├── src/hospital_data_engineering/
│   ├── clinical/                 # clinical mappings
│   ├── models/                   # patient, recurrence and analyzer
│   ├── utils/                    # shared Excel helpers
│   ├── cli.py
│   ├── cohort.py
│   ├── config.py
│   ├── pdf.py
│   ├── redcap.py
│   └── search.py
├── tests/
├── tools/generate_demo_data.py
├── pyproject.toml
├── LICENSE
└── README.md
```

The `research/` folder keeps exploratory scripts grouped by topic. They are documented as exploratory and are not part of the tested package.

---

## Use cases

| User | Job to be done | What RenalInsight provides |
|---|---|---|
| **Clinical researcher** | Build a clean cohort from a folder of workbooks | `renalinsight cohort` plus a one-row-per-patient summary |
| **Research nurse** | Find a phrase in a patient’s notes | `pdf-search` or the note-search desktop app |
| **Data engineer** | Turn a REDCap export into long tables | `renalinsight redcap` |
| **Hospital innovation team** | Demonstrate a privacy-first workflow | Local-only processing, synthetic data, tests |
| **Student or career changer** | Build a credible health-data portfolio | Beginner guide, real structure, reproducible outputs |
| **Startup or vendor** | Prototype a renal-cancer data product | MIT-licensed core with clear extension points |
| **Educator** | Teach tidy data and clinical vocabulary | Demo cohort, quiz, learning path and simple modules |

### Illustrative impact

The website includes an ROI calculator. With 1,200 records per year, 18 minutes saved per record and a loaded cost of €55 per hour, the illustrative result is **360 hours**, **€19,800** and **48 working days** returned per year. These are user-adjustable assumptions, not a guarantee.

---

## Limitations

- The demo has twelve patients. It demonstrates structure, not statistical power.
- The parsers expect the file names and sheet layouts used by the demo. Real exports vary; adapt the readers and add tests.
- The clinical mappings cover common renal-cell carcinoma concepts, not every subtype or staging edge case.
- The Tkinter apps are desktop utilities, not multi-user products.
- There is no authentication, audit log or database. Those belong in a governed deployment, not in a public demo.
- The Leibovich score applies to clear-cell RCC after nephrectomy; do not apply it to other subtypes.

---

## FAQ

**Is any real patient data in this repository?**
No. Every patient, note, laboratory value and pathology report is synthetic. The privacy test fails if CPR-like identifiers appear.

**Can I use my own data?**
Yes, in a governed environment. Point `--data` at a folder with the same layout. Do not commit real data to a public repository.

**Does it require an internet connection?**
No, except for the optional Three.js CDN used by the 3D hero. The site falls back to a canvas visualisation if the CDN is unavailable.

**Why are event tables “long” instead of wide?**
Long tables handle any number of events per patient, keep types consistent and work well with grouping, filtering and time-series analysis.

**Is the Leibovich score a diagnosis?**
No. It estimates recurrence risk after surgery for clear-cell RCC and supports a clinical conversation.

**Can I use this commercially?**
Yes. The license is MIT. You are responsible for your own clinical, regulatory and privacy compliance.

**What if I find a bug or a data issue?**
Open an issue using the templates in `.github/ISSUE_TEMPLATE/`. For a suspected data exposure, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

---

## Roadmap

- [ ] FHIR and OMOP export adapters
- [ ] Config-driven column mapping for new source systems
- [ ] Additional cancer types and staging systems
- [ ] Optional audit log for governed deployments
- [ ] More languages in the demo site
- [ ] Published example notebooks for common cohort questions

Ideas and contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

---

## Contributing

```bash
git clone https://github.com/M0-AR/hospital-data-engineering-RaD.git
cd hospital-data-engineering-RaD
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

- Keep changes small and focused.
- Add or update a test for every behaviour change.
- Never add real patient data, even in a test fixture.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md).
- Use the issue and pull-request templates.

---

## License

Released under the [MIT License](LICENSE). You may use, modify and distribute the code, including commercially, provided the copyright notice and permission notice are retained.

---

## Citation

If you use RenalInsight in academic work, cite the repository:

```bibtex
@software{renalinsight2026,
  author  = {M0-AR},
  title   = {RenalInsight: Clinical Data Engineering for Renal-Cancer Research},
  year    = {2026},
  url     = {https://github.com/M0-AR/hospital-data-engineering-RaD},
  license = {MIT}
}
```

A machine-readable [`CITATION.cff`](CITATION.cff) is included.

---

<p align="center">
  <strong>Built for people who would rather spend time on the research question than on copying cells.</strong><br>
  <a href="https://m0-ar.github.io/hospital-data-engineering-RaD/">Live demo</a> ·
  <a href="#-beginner-guide">Beginner guide</a> ·
  <a href="https://github.com/M0-AR/hospital-data-engineering-RaD/issues">Issues</a>
</p>
