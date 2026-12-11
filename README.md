# fmgepyt

Open-source Python CLI and validation toolkit for structuring, deduplicating, and auditing Foreign Medical Graduate Examination (FMGE) and NEET-PG question banks against the 19-subject NBEMS blueprint.

## Why `fmgepyt`?

Medical educators and students building open study banks often deal with inconsistent JSON/CSV schemas, duplicate MCQs, unstandardized subject abbreviations (`PSM`, `OBG`, `ENT`, `FMT`), and 1-based vs. 0-based answer key mismatches. `fmgepyt` provides a zero-dependency Python package to validate question datasets and verify subject distribution before publishing or importing into QBank engines.

## Installation

```bash
git clone https://github.com/rishikeshvighne/fmgepyt.git
cd fmgepyt
pip install -e .
```

## CLI Usage

### 1. Validate a JSON question bank
```bash
fmgepyt validate examples/sample_questions.json
```

### 2. Export validated MCQs to a flat 0-based CSV
```bash
fmgepyt export-csv examples/sample_questions.json build/fmge_qbank.csv
```

### 3. Audit subject coverage against the 300-question FMGE blueprint
```bash
fmgepyt audit examples/sample_questions.json
```

## Running Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## License

MIT License — see [LICENSE](LICENSE) for details.
