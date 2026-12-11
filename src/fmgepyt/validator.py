"""Schema validation, deduplication, and CSV/JSON export utilities for MCQ datasets."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fmgepyt.blueprint import FMGE_BLUEPRINT, normalize_subject


@dataclass
class ValidationReport:
    total_records: int = 0
    valid_records: int = 0
    duplicate_count: int = 0
    errors: list[str] = field(default_factory=list)
    subject_counts: dict[str, int] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def _fingerprint(question_text: str) -> str:
    normalized = " ".join(question_text.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def validate_questions(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], ValidationReport]:
    """Validate MCQ records for required fields, 0-based answer index, and duplicates."""
    report = ValidationReport(total_records=len(records))
    cleaned_records: list[dict[str, Any]] = []
    seen_hashes: set[str] = set()

    for idx, item in enumerate(records, start=1):
        question = str(item.get("question", "")).strip()
        options = item.get("options")
        correct_index = item.get("correct_index")
        raw_subject = str(item.get("subject", "")).strip()
        explanation = str(item.get("explanation", "")).strip()

        if not question:
            report.errors.append(f"Row {idx}: Missing 'question' text.")
            continue

        if not isinstance(options, list) or len(options) != 4 or any(not str(o).strip() for o in options):
            report.errors.append(f"Row {idx}: 'options' must be a list of 4 non-empty strings.")
            continue

        if not isinstance(correct_index, int) or isinstance(correct_index, bool) or correct_index not in (0, 1, 2, 3):
            report.errors.append(f"Row {idx}: 'correct_index' must be an integer in {{0, 1, 2, 3}}.")
            continue

        subject = normalize_subject(raw_subject) if raw_subject else "Uncategorized"
        q_hash = _fingerprint(question)
        if q_hash in seen_hashes:
            report.duplicate_count += 1
            report.errors.append(f"Row {idx}: Duplicate question detected (hash={q_hash}).")
            continue
        seen_hashes.add(q_hash)

        normalized_item = {
            "id": item.get("id") or f"FMGE-{idx:04d}",
            "subject": subject,
            "question": question,
            "options": [str(o).strip() for o in options],
            "correct_index": correct_index,
            "explanation": explanation,
            "difficulty": str(item.get("difficulty", "moderate")).strip().lower(),
        }
        cleaned_records.append(normalized_item)
        report.valid_records += 1
        report.subject_counts[subject] = report.subject_counts.get(subject, 0) + 1

    return cleaned_records, report


def load_json_questions(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Input JSON root must be a list of question objects.")
    return data


def export_to_csv(records: list[dict[str, Any]], output_path: Path) -> None:
    """Export validated MCQs to a flat 0-based CSV schema compatible with QBank importers."""
    fieldnames = [
        "id",
        "subject",
        "question",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "correct_index",
        "explanation",
        "difficulty",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in records:
            opts = row["options"]
            writer.writerow(
                {
                    "id": row["id"],
                    "subject": row["subject"],
                    "question": row["question"],
                    "option_a": opts[0],
                    "option_b": opts[1],
                    "option_c": opts[2],
                    "option_d": opts[3],
                    "correct_index": row["correct_index"],
                    "explanation": row["explanation"],
                    "difficulty": row["difficulty"],
                }
            )


def audit_blueprint(subject_counts: dict[str, int]) -> list[dict[str, Any]]:
    """Compare actual question counts per subject against the 300-question FMGE blueprint."""
    rows: list[dict[str, Any]] = []
    for subject, meta in FMGE_BLUEPRINT.items():
        actual = subject_counts.get(subject, 0)
        target = int(meta["target_questions"])
        rows.append(
            {
                "subject": subject,
                "category": meta["category"],
                "actual": actual,
                "target_300": target,
                "delta": actual - target,
            }
        )
    return rows
