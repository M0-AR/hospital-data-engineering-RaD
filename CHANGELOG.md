# Changelog

All notable changes to this project are documented here.

## [1.0.0] - 2026-11-11

### Added

- Unified search across patient spreadsheets
- Full-text search inside PDF clinical notes
- Cohort builder with tidy event tables and a one-row-per-patient summary
- REDCap snapshot expansion into long tables
- Validated clinical models for patient demographics, Fuhrman grouping and Leibovich recurrence score
- Three Tkinter desktop apps
- Fully synthetic twelve-patient demo cohort with an Excel/PDF/REDCap snapshot
- Interactive static website with 3D visualisation, cohort explorer, learning path, quiz and ROI calculator
- Pytest suite including privacy checks for CPR-like identifiers
- MIT license, citation metadata and contribution guides

### Changed

- Repository reorganised into a `src/` package, thin pipeline wrappers and topic-based research archive
- Default data path now points at the synthetic demo cohort
- Generated outputs are written under `outputs/` and ignored by git

### Security

- Removed all real patient data from the working tree
- Added `.gitignore` rules that exclude clinical files by default and allow only the synthetic demo
