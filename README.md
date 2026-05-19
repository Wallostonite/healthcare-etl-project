# MedCore Healthcare ETL Pipeline

A production-grade ETL pipeline for ingesting and cleaning patient, billing, and claims data at scale. Built for St. Aurelius General Hospital — configuration-driven, idempotent, fully logged, and tested.

---

## Overview

MedCore Analytics receives a daily extract from the hospital's source systems containing patient demographics, insurance details, and billing records. Raw exports arrive with well-known quality issues: null values across billing fields, duplicate patient email registrations, impossible recovery rates, and negative outstanding balances.

This pipeline extracts the raw CSV, validates it against a declarative schema, repairs all data quality issues in the Transform step, enriches the dataset with derived columns, and writes a clean output alongside baseline statistics for downstream drift detection.

---

## Architecture

```
raw-data.csv
     │
     ▼
 Extractor          reads CSV → DataFrame (all columns as strings)
     │
     ▼
 Validator          schema checks (types, required fields, value ranges)
     │              issues logged as warnings — all rows passed to Transformer
     ▼
 Transformer        fills nulls, fixes impossible values,
                    deduplicates on email, adds derived columns
     │
     ▼
 Loader             writes processed-data.csv (idempotent overwrite)
     │
     ▼
 BaselineCalc       mean/std/min/max per numeric column → JSON
```

`drop_invalid: false` — the pipeline repairs qualifying records rather than discarding them. Validation issues are logged as warnings so the data team has visibility.

---

## Project Structure

```
.
├── config/
│   ├── pipeline.yaml        # runtime settings: paths, thresholds, fill strategies, logging
│   └── schema.yaml          # column definitions: types, required flag, min/max ranges
├── data/
│   ├── raw/
│   │   └── raw-data.csv
│   ├── processed/
│   │   └── processed-data.csv
│   └── baseline/
│       └── baseline_stats.json
├── logs/
│   └── pipeline.log
├── src/
│   ├── config_loader.py
│   ├── extractor.py
│   ├── validator.py
│   ├── transformer.py
│   ├── loader.py
│   ├── baseline.py
│   └── pipeline.py
├── tests/
│   ├── conftest.py
│   ├── test_config_loader.py
│   ├── test_extractor.py
│   ├── test_validator.py
│   ├── test_transformer.py
│   ├── test_loader.py
│   ├── test_baseline.py
│   └── test_pipeline.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── main.py
├── run.py
├── requirements.txt
└── pyproject.toml
```

---

## Schema

The pipeline processes 19 source columns plus 2 derived columns added during transformation:

| Domain | Columns |
|--------|---------|
| Patient | `patient_id`, `first_name`, `last_name`, `email`, `phone`, `date_of_birth`, `gender`, `city` |
| Insurance | `insurance_type`, `registered_at` |
| Billing | `num_bills`, `lifetime_billed`, `paid_by_patient`, `paid_by_insurance`, `recovery_rate_pct`, `outstanding_balance`, `last_claim_date` |
| Metadata | `source_schema`, `extracted_date` |
| Derived | `age_from_dob`, `bill_collection_rate` |

---

## Data Quality Rules

| Issue | Detection | Fix |
|-------|-----------|-----|
| 150 null `city` values | Validator flags missing required-ish field | Filled with `"Unknown"` |
| 33–58 nulls across billing fields | Validator optional-null check | `num_bills`, `lifetime_billed`, `recovery_rate_pct` → median; `paid_by_patient`, `paid_by_insurance`, `outstanding_balance` → `0.0` |
| 33 null `last_claim_date` | Validator optional-null check | Filled with mode (most common date) |
| 140 duplicate `email` addresses | Transformer dedup | Keep first occurrence by lowest `patient_id` |
| 3 rows `recovery_rate_pct > 100` | Validator range check (max: 100.0) | Capped at `100.0` |
| 3 rows `outstanding_balance < 0` | Validator range check (min: 0.0) | Set to `0.0` |

---

## Derived Columns

| Column | Formula |
|--------|---------|
| `age_from_dob` | `(today − date_of_birth).days // 365` — integer years |
| `bill_collection_rate` | `(paid_by_patient + paid_by_insurance) / lifetime_billed × 100` — clipped 0–100, rounded to 2dp |

---

## Getting Started

**Requirements:** Python 3.11+

```bash
git clone <repo-url>
cd healthcare-etl-project
pip install -r requirements.txt
```

Run the pipeline:

```bash
python run.py
# or
python main.py
```

Override config paths if needed:

```bash
python main.py --pipeline-config config/pipeline.yaml --schema-config config/schema.yaml
```

---

## Configuration

### `config/pipeline.yaml`

```yaml
validation:
  drop_invalid: false          # repair don't discard
  max_recovery_rate_pct: 100.0
  min_outstanding_balance: 0.0

transformation:
  fill_city_nulls: "Unknown"
  fill_billing_nulls_strategy: median
  fill_payment_nulls: 0.0
  dedup_column: email
  derived_columns:
    age_from_dob: true
    bill_collection_rate: true
```

---

## Outputs

### `data/processed/processed-data.csv`

Clean, enriched patient records — 4,860 rows, 21 columns. The pipeline always overwrites this file on every run.

### `data/baseline/baseline_stats.json`

Summary statistics (mean, std, min, max) for all 9 numeric columns. Used by downstream drift detection to compare future runs against this baseline.

---

## Logging

Structured log lines written to stdout and `logs/pipeline.log`:

```
2026-05-18 22:06:36 | INFO    | src.pipeline    | Starting pipeline: medcore-healthcare-etl
2026-05-18 22:06:36 | INFO    | src.extractor   | Extracted 5000 rows and 19 columns
2026-05-18 22:06:36 | WARNING | src.validator   | Column 'recovery_rate_pct': 3 rows above max 100.0
2026-05-18 22:06:36 | WARNING | src.validator   | Column 'outstanding_balance': 3 rows below min 0.0
2026-05-18 22:06:36 | INFO    | src.transformer | Step 3a: Filled 150 null 'city' values with 'Unknown'
2026-05-18 22:06:36 | INFO    | src.transformer | Step 5: Deduplicated on 'email', removed 140 rows (4860 remaining)
2026-05-18 22:06:36 | INFO    | src.loader      | Loaded 4860 rows to 'data/processed/processed-data.csv'
2026-05-18 22:06:36 | INFO    | src.pipeline    | Pipeline 'medcore-healthcare-etl' finished successfully.
```

---

## Tests

```bash
pytest tests/ -v
```

31 tests across 7 modules covering config loading, extraction, validation edge cases, all transformation repairs, loader idempotency, baseline calculation, and end-to-end pipeline execution.

---

## CI

GitHub Actions runs the full test suite on every push and pull request. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## License

MIT
