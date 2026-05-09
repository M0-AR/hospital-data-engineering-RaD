# Renal Cancer Clinical Data Management & Analysis System

## 🌟 Project Overview
This repository contains a comprehensive suite of tools designed for the management, search, and analysis of clinical data related to renal cancer patients. The system facilitates the extraction of meaningful clinical insights from fragmented data sources, including Excel spreadsheets and PDF medical notes. It provides both low-level data processing pipelines and high-level Graphical User Interfaces (GUIs) for clinicians and researchers.

The project is structured to bridge the gap between raw hospital data and structured clinical analysis, supporting key oncology metrics such as TNM staging, Leibovich scores, and Fuhrman/ISUP grading.

---

## 🚀 Key Features

### 1. Multi-Patient Keyword Search
- **Excel Search**: Search for specific medical terms or clinical values across all patient Excel records simultaneously.
- **PDF Search**: High-performance keyword search within patient medical notes (`notater.pdf`), with hit highlighting and page tracking.

### 2. Clinical Data Aggregation
- Automated pipelines to combine data from multiple sources:
  - `miba.xlsx` (Microbiology)
  - `medicin.xlsx` (Medications)
  - `diagnose_list.xlsx` (Diagnoses)
  - `pato_bank.xlsx` (Pathology)
  - `vitale.xlsx` (Vital Signs)
  - `blood_test.xlsx` (Biochemistry)

### 3. Advanced Clinical Modeling
- Structured `Patient` and `PatientRecurrenceData` models to enforce data integrity.
- Automated mapping of clinical codes to human-readable stages and scores (e.g., converting SNOMED/local codes to pT3, N0, etc.).

### 4. Patient-Centric Visualization
- Dedicated GUIs for viewing blood test histories and vital signs over time.

---

## 🏗 System Architecture

The project follows a modular architecture to separate concerns between data acquisition, processing, and presentation.

### Modules:
- **`app/`**: Core application logic and clinical models.
- **`utils/`**: Helper functions for file I/O, data cleaning, and Excel processing.
- **`pipelines/`**: Data transformation logic that converts raw hospital exports into structured datasets.
- **`HospitalData/`**: (Data Source) Structured by Patient ID, containing the source `.xlsx` and `.pdf` files.

---

## 💻 Technical Stack
- **Language**: Python 3.x
- **Data Processing**: [Pandas](https://pandas.pydata.org/), [Openpyxl](https://openpyxl.readthedocs.io/)
- **GUI Framework**: [Tkinter](https://docs.python.org/3/library/tkinter.html)
- **PDF Extraction**: [PyPDF2](https://pypdf2.readthedocs.io/)
- **Machine Learning (Experimental)**: [Transformers](https://huggingface.co/docs/transformers/index) (Integration for LLM-based analysis)

---

## 🩺 Clinical Domain Details
The system supports the following clinical parameters and scoring systems, primarily defined in `renal_cancer_porject/app/pipelines/01_extract_right_data/static_data.py`:

| Parameter | Description |
| :--- | :--- |
| **TNM Staging** | Pathological T, N, and M stages (e.g., pT1a, pN0, pMx). |
| **Leibovich Score** | Automated mapping of scores 0-11 for recurrence risk. |
| **Fuhrman Grade** | Pathological grading (Grad 1-4). |
| **ISUP Grade** | International Society of Urological Pathology grading (Grade 1-5). |
| **RCC Subtypes** | Mapping of histology codes to subtypes (e.g., ccRCC, Papillary, Chromophobe). |
| **Resection Margins** | Evaluation of surgical margins (Positive/Negative/Distance). |

---

## 📂 Directory Structure

```text
.
├── HospitalData/               # Patient data repository (ID-based folders)
├── renal_cancer_porject/       # Structured project codebase
│   ├── app/                    # Clinical models and logic
│   │   ├── models/             # Patient & Recurrence data classes
│   │   └── pipelines/          # Extraction and Mapping pipelines
│   ├── utils/                  # Shared utilities (Excel helpers, etc.)
│   └── tests/                  # Unit and integration tests
├── main.py                     # Primary GUI for multi-patient search
├── blood_test.py               # GUI for biochemistry data analysis
├── search_in_pdf.py            # GUI for searching medical notes
├── mini-chatgpt.py             # Experimental LLM integration
└── data_analysis_over_red_cap_data.py # REDCap data processing scripts
```

---

## 🛠 Installation & Usage

### Prerequisites
Ensure you have Python 3.8+ installed. Install the required dependencies:
```bash
pip install pandas openpyxl PyPDF2 matplotlib
```

### Running the Applications

#### 1. Main Search Tool
Launch the primary search interface to query patient Excel records:
```bash
python main.py
```

#### 2. Blood Test Analyzer
View chronological biochemistry data for specific patients:
```bash
python blood_test.py
```

#### 3. Medical Note Search
Query PDF-based clinical notes:
```bash
python search_in_pdf.py
```

---

## 🤝 Stakeholder Information
- **For Clinicians**: Use the `search_in_pdf.py` and `blood_test.py` tools for rapid patient history review.
- **For Data Scientists**: Leverge the `renal_cancer_porject/app/pipelines` to generate clean CSVs for statistical modeling.
- **For Business/IT**: The system is designed to be modular and can be extended to support new hospital data formats by updating the `mappings` in `static_data.py`.
