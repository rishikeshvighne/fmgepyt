"""Unit tests for fmgepyt validation, CSV export, and blueprint auditing."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from fmgepyt.cli import main
from fmgepyt.validator import audit_blueprint, validate_questions


class TestFmgepytValidator(unittest.TestCase):
    def test_valid_question_normalizes_subject_alias(self) -> None:
        sample = [
            {
                "subject": "ENT",
                "question": "Which structure passes through the stylomastoid foramen?",
                "options": ["Vagus nerve", "Facial nerve", "Glossopharyngeal nerve", "Hypoglossal nerve"],
                "correct_index": 1,
                "explanation": "CN VII exits the skull via the stylomastoid foramen.",
            }
        ]
        cleaned, report = validate_questions(sample)
        self.assertTrue(report.is_valid)
        self.assertEqual(cleaned[0]["subject"], "Otorhinolaryngology")

    def test_rejects_out_of_range_answer_index(self) -> None:
        sample = [
            {
                "subject": "Physiology",
                "question": "Normal resting membrane potential of a large myelinated nerve fiber is approximately:",
                "options": ["-90 mV", "-40 mV", "+35 mV", "0 mV"],
                "correct_index": 4,
            }
        ]
        _, report = validate_questions(sample)
        self.assertFalse(report.is_valid)
        self.assertIn("correct_index", report.errors[0])

    def test_detects_duplicate_questions(self) -> None:
        q = {
            "subject": "Pathology",
            "question": "Birbeck granules are characteristic of which cell type?",
            "options": ["Kupffer cell", "Langerhans cell", "Microglia", "Hofbauer cell"],
            "correct_index": 1,
        }
        _, report = validate_questions([q, dict(q)])
        self.assertFalse(report.is_valid)
        self.assertEqual(report.duplicate_count, 1)

    def test_cli_export_csv(self) -> None:
        sample_path = Path("examples/sample_questions.json")
        with TemporaryDirectory() as tmpdir:
            out_csv = Path(tmpdir) / "out.csv"
            exit_code = main(["export-csv", str(sample_path), str(out_csv)])
            self.assertEqual(exit_code, 0)
            self.assertTrue(out_csv.exists())
            content = out_csv.read_text(encoding="utf-8")
            self.assertIn("Community Medicine", content)

    def test_blueprint_audit_counts_all_19_subjects(self) -> None:
        rows = audit_blueprint({"Anatomy": 17})
        self.assertEqual(len(rows), 19)
        anatomy_row = next(r for r in rows if r["subject"] == "Anatomy")
        self.assertEqual(anatomy_row["delta"], 0)


if __name__ == "__main__":
    unittest.main()
