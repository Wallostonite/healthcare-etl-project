"""Tests for src/extractor.py."""

import pytest

from src.extractor import Extractor


def test_extract_returns_dataframe(pipeline_config, raw_csv_file):
    """Extractor.extract() returns a pandas DataFrame."""
    import pandas as pd

    config = pipeline_config.copy()
    config["paths"]["raw_data"] = str(raw_csv_file)

    extractor = Extractor(config)
    df = extractor.extract()

    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


def test_extract_has_all_19_expected_columns(pipeline_config, raw_csv_file):
    """Extracted DataFrame contains all 19 expected columns."""
    expected_columns = [
        "patient_id", "first_name", "last_name", "email", "phone",
        "date_of_birth", "gender", "city", "insurance_type", "registered_at",
        "num_bills", "lifetime_billed", "paid_by_patient", "paid_by_insurance",
        "recovery_rate_pct", "outstanding_balance", "last_claim_date",
        "source_schema", "extracted_date",
    ]
    config = pipeline_config.copy()
    config["paths"]["raw_data"] = str(raw_csv_file)

    extractor = Extractor(config)
    df = extractor.extract()

    for col in expected_columns:
        assert col in df.columns, f"Expected column '{col}' not found in extracted DataFrame"


def test_extract_raises_file_not_found_for_missing_file(pipeline_config, tmp_path):
    """Extractor.extract() raises FileNotFoundError when the CSV file does not exist."""
    config = pipeline_config.copy()
    config["paths"]["raw_data"] = str(tmp_path / "nonexistent.csv")

    extractor = Extractor(config)
    with pytest.raises(FileNotFoundError, match="Raw data file not found"):
        extractor.extract()
