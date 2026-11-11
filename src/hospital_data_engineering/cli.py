"""Command-line interface for RenalInsight."""

from __future__ import annotations

import argparse
import json
import sys

from hospital_data_engineering import __version__
from hospital_data_engineering.cohort import write_cohort
from hospital_data_engineering.config import data_dir
from hospital_data_engineering.pdf import format_page_matches, search_patient_notes
from hospital_data_engineering.redcap import write_outputs
from hospital_data_engineering.search import format_matches, search_all, search_patient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="renalinsight",
        description="Search, flatten and audit renal-cancer clinical data locally.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    search = subparsers.add_parser("search", help="Search structured patient tables")
    search.add_argument("--query", required=True, help="Keyword or phrase to find")
    search.add_argument("--data", default=None, help="Patient data folder")
    search.add_argument("--patient", default=None, help="Only search this patient ID")
    search.add_argument("--limit", type=int, default=None, help="Maximum matches")
    search.add_argument("--json", action="store_true", help="Emit JSON")

    pdf = subparsers.add_parser("pdf-search", help="Search PDF clinical notes")
    pdf.add_argument("--query", required=True)
    pdf.add_argument("--patient", required=True)
    pdf.add_argument("--data", default=None)
    pdf.add_argument("--json", action="store_true")

    cohort = subparsers.add_parser("cohort", help="Build analysis-ready cohort tables")
    cohort.add_argument("--data", default=None)
    cohort.add_argument("--out", default="outputs/cohort")

    redcap = subparsers.add_parser("redcap", help="Expand a REDCap snapshot")
    redcap.add_argument("--input", required=True)
    redcap.add_argument("--out", default="outputs/redcap")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "search":
        root = data_dir(args.data)
        if args.patient:
            matches = search_patient(root, args.patient, args.query, limit=args.limit)
        else:
            matches = search_all(root, args.query, limit=args.limit)
        if args.json:
            print(json.dumps([match.as_dict() for match in matches], indent=2))
        else:
            print(format_matches(matches))
        return 0

    if args.command == "pdf-search":
        matches = search_patient_notes(data_dir(args.data), args.patient, args.query)
        if args.json:
            print(json.dumps([match.as_dict() for match in matches], indent=2))
        else:
            print(format_page_matches(matches))
        return 0

    if args.command == "cohort":
        paths = write_cohort(data_dir(args.data), args.out)
        for name, path in paths.items():
            print(f"{name}: {path}")
        return 0

    if args.command == "redcap":
        paths = write_outputs(args.input, args.out)
        for name, path in paths.items():
            print(f"{name}: {path}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
