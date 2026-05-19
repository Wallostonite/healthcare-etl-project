"""Tests for src/validator.py."""

import pandas as pd
import pytest

from src.validator import Validator


def test_valid_data_passes_with_zero_invalid_rows(sample_df, schema_config, validation_config):
    """Clean sample data produces zero invalid rows."""
    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(sample_df)

    assert report["invalid_rows"] == 0
    assert report["valid_rows"] == len(sample_df)


def test_recovery_rate_above_100_caught_as_range_violation(schema_config, validation_config):
    """Rows with recovery_rate_pct > 100 are flagged in the report."""
    df = pd.DataFrame({
        "patient_id": ["1"],
        "first_name": ["Test"],
        "last_name": ["User"],
        "email": ["test@example.com"],
        "phone": ["555-0000"],
        "date_of_birth": ["1990-01-01"],
        "gender": ["Male"],
        "city": ["NYC"],
        "insurance_type": ["Private"],
        "registered_at": ["2020-01-01"],
        "num_bills": ["3"],
        "lifetime_billed": ["1000.00"],
        "paid_by_patient": ["200.00"],
        "paid_by_insurance": ["900.00"],
        "recovery_rate_pct": ["115.0"],  # > 100 — range violation
        "outstanding_balance": ["0.00"],
        "last_claim_date": ["2023-01-01"],
        "source_schema": ["healthcare"],
        "extracted_date": ["2024-01-01"],
    })

    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(df)

    assert report["invalid_rows"] == 1
    range_issues = [i for i in report["issues"] if i["check"] == "range_max"]
    assert len(range_issues) > 0
    assert any(i["column"] == "recovery_rate_pct" for i in range_issues)


def test_outstanding_balance_below_0_caught_as_range_violation(schema_config, validation_config):
    """Rows with outstanding_balance < 0 are flagged in the report."""
    df = pd.DataFrame({
        "patient_id": ["2"],
        "first_name": ["Jane"],
        "last_name": ["Doe"],
        "email": ["jane@example.com"],
        "phone": ["555-9999"],
        "date_of_birth": ["1985-06-15"],
        "gender": ["Female"],
        "city": ["LA"],
        "insurance_type": ["Medicare"],
        "registered_at": ["2019-03-01"],
        "num_bills": ["5"],
        "lifetime_billed": ["2000.00"],
        "paid_by_patient": ["400.00"],
        "paid_by_insurance": ["1500.00"],
        "recovery_rate_pct": ["95.0"],
        "outstanding_balance": ["-500.00"],  # < 0 — range violation
        "last_claim_date": ["2023-06-01"],
        "source_schema": ["healthcare"],
        "extracted_date": ["2024-01-01"],
    })

    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(df)

    assert report["invalid_rows"] == 1
    range_issues = [i for i in report["issues"] if i["check"] == "range_min"]
    assert len(range_issues) > 0
    assert any(i["column"] == "outstanding_balance" for i in range_issues)


def test_missing_required_column_returns_zero_valid_rows(schema_config, validation_config):
    """When a required column is absent, all rows are returned as invalid."""
    df = pd.DataFrame({
        "first_name": ["Alice"],
        "last_name": ["Smith"],
        # patient_id is missing — required column
    })

    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(df)

    assert report["valid_rows"] == 0
    assert report["invalid_rows"] == len(df)
    assert any(i["check"] == "required_columns" for i in report["issues"])


def test_optional_null_columns_do_not_invalidate_rows(schema_config, validation_config):
    """Null values in optional columns (city, phone) do not mark rows as invalid."""
    df = pd.DataFrame({
        "patient_id": ["1"],
        "first_name": ["Alice"],
        "last_name": ["Smith"],
        "email": ["alice@example.com"],
        "phone": [None],           # optional — null OK
        "date_of_birth": ["1990-01-01"],
        "gender": ["Female"],
        "city": [None],             # optional — null OK
        "insurance_type": ["Private"],
        "registered_at": ["2020-01-01"],
        "num_bills": [None],        # optional — null OK
        "lifetime_billed": [None],  # optional — null OK
        "paid_by_patient": [None],  # optional — null OK
        "paid_by_insurance": [None],# optional — null OK
        "recovery_rate_pct": [None],# optional — null OK
        "outstanding_balance": [None],# optional — null OK
        "last_claim_date": [None],  # optional — null OK
        "source_schema": ["healthcare"],
        "extracted_date": ["2024-01-01"],
    })

    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(df)

    assert report["invalid_rows"] == 0
    assert report["valid_rows"] == 1


def test_report_dict_has_required_keys(sample_df, schema_config, validation_config):
    """Validation report dict contains total_rows, valid_rows, invalid_rows, issues."""
    validator = Validator(schema_config, validation_config)
    valid_df, invalid_df, report = validator.validate(sample_df)

    assert "total_rows" in report
    assert "valid_rows" in report
    assert "invalid_rows" in report
    assert "issues" in report
