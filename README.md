# Data Quality Toolkit

Validate CSV schemas and produce machine-readable quality reports.

## Quick start
Requires Python 3.11+.
```bash
python -m venv .venv
# Activate .venv for your operating system, then:
python -m pip install -r requirements.txt
python quality.py orders.csv schema.json
```

## Test
```bash
python -m unittest discover -v
```

All bundled data is synthetic. This is a starting-point open-source project;
no real-world deployment or adoption is claimed. AI-assisted implementation;
review the source and tests before relying on results.

## License
MIT (see LICENSE). Contributions welcome; see CONTRIBUTING.md.

## Architecture and usage
CSV + JSON schema → Pandas string-preserving ingestion → validation rules → JSON report.
Rules support required, unique, number, integer, date, allowed values and numeric bounds.
Exit status 1 means violations were found; use this in data pipelines. Add
`--output report.json` to retain the report. Row numbers include the CSV header.
For example, change an amount to -2 and rerun to see the min-rule violation.
