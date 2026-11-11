# Contributing to RenalInsight

Thank you for helping improve clinical data engineering.

## Before you start

- Read the [README](README.md) and the beginner guide.
- Search existing issues before opening a new one.
- For a security or data-exposure concern, follow [SECURITY.md](SECURITY.md), not a public issue.

## Development setup

```bash
git clone https://github.com/M0-AR/hospital-data-engineering-RaD.git
cd hospital-data-engineering-RaD
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## What makes a good contribution

- **Small and focused.** One behaviour change per pull request.
- **Tested.** Add or update a test in `tests/` for every change.
- **Synthetic.** Never add real patient data, even in a fixture. Use `tools/generate_demo_data.py` or invent clearly fake values.
- **Documented.** Update the README or docstrings when behaviour changes.
- **Compatible.** Keep Python 3.10 support and avoid new mandatory dependencies without discussion.

## Pull requests

1. Fork the repository and create a branch.
2. Make your change with tests.
3. Run `pytest` and confirm it passes.
4. Describe the problem, the change and how you verified it.
5. Link any related issue.

Use the pull-request template. Small, clear pull requests are reviewed faster.

## Code style

- Follow the existing module layout and naming.
- Keep functions short and give them one job.
- Prefer plain standard-library solutions where they are clear.
- Avoid adding comments that restate the code; explain *why* when it is not obvious.
- Do not reformat unrelated code in the same pull request.

## Areas where help is especially welcome

- Column-mapping configs for new source systems
- FHIR and OMOP adapters
- Additional tests for malformed spreadsheets
- Accessibility improvements to the static site
- Translations of the beginner guide

## Code of conduct

Participation is covered by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
