"""Command-line interface for fmgepyt."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fmgepyt import __version__
from fmgepyt.validator import (
    audit_blueprint,
    export_to_csv,
    load_json_questions,
    validate_questions,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fmgepyt",
        description="Validate, convert, and audit FMGE/NEET-PG MCQ datasets.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    val_cmd = subparsers.add_parser("validate", help="Validate a JSON question bank file.")
    val_cmd.add_argument("input", type=Path, help="Path to JSON file containing question objects.")

    exp_cmd = subparsers.add_parser("export-csv", help="Validate JSON MCQs and export to 0-based CSV.")
    exp_cmd.add_argument("input", type=Path, help="Path to input JSON file.")
    exp_cmd.add_argument("output", type=Path, help="Path to output CSV file.")

    aud_cmd = subparsers.add_parser("audit", help="Audit subject counts against the 300-MCQ FMGE blueprint.")
    aud_cmd.add_argument("input", type=Path, help="Path to input JSON file.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        return 1

    try:
        raw_records = load_json_questions(args.input)
    except Exception as exc:
        print(f"Error reading JSON: {exc}", file=sys.stderr)
        return 1

    cleaned, report = validate_questions(raw_records)

    if args.command == "validate":
        print(f"Total: {report.total_records} | Valid: {report.valid_records} | Errors: {len(report.errors)}")
        for err in report.errors:
            print(f"  - {err}", file=sys.stderr)
        return 0 if report.is_valid else 2

    if args.command == "export-csv":
        if not report.is_valid:
            print("Validation failed; aborting CSV export:", file=sys.stderr)
            for err in report.errors:
                print(f"  - {err}", file=sys.stderr)
            return 2
        export_to_csv(cleaned, args.output)
        print(f"Exported {len(cleaned)} validated questions to {args.output}")
        return 0

    if args.command == "audit":
        rows = audit_blueprint(report.subject_counts)
        print(f"{'Subject':<26} {'Category':<14} {'Actual':>6} {'Target':>6} {'Delta':>6}")
        print("-" * 64)
        for row in rows:
            print(
                f"{row['subject']:<26} {row['category']:<14} "
                f"{row['actual']:>6} {row['target_300']:>6} {row['delta']:>+6}"
            )
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
