"""Tests for src/transformer.py."""

import pandas as pd
import pytest

from src.transformer import Transformer


def test_null_city_filled_with_unknown(pipeline_config, dirty_df):
    """Null city values are replaced with 'Unknown'."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(dirty_df)

    assert result["city"].isna().sum() == 0
    assert "Unknown" in result["city"].values


def test_null_paid_by_patient_filled_with_zero(pipeline_config, dirty_df):
    """Null paid_by_patient values are filled with 0.0."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(dirty_df)

    assert result["paid_by_patient"].isna().sum() == 0
    assert (result["paid_by_patient"] >= 0).all()


def test_recovery_rate_above_100_capped_at_100(pipeline_config, dirty_df):
    """recovery_rate_pct values > 100 are capped at 100.0."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(dirty_df)

    assert (result["recovery_rate_pct"] <= 100.0).all()


def test_outstanding_balance_below_0_set_to_zero(pipeline_config, dirty_df):
    """outstanding_balance values < 0 are set to 0.0."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(dirty_df)

    assert (result["outstanding_balance"] >= 0.0).all()


def test_duplicate_emails_deduplicated_keep_first_by_patient_id(pipeline_config, dirty_df):
    """Duplicate emails are removed; lowest patient_id is kept."""
    # dirty_df has rows 2 and 3 (patient_id 30 and 40) sharing 'grace@example.com'
    transformer = Transformer(pipeline_config)
    result = transformer.transform(dirty_df)

    # No duplicate emails in result
    assert result["email"].duplicated().sum() == 0

    # patient_id 30 (grace@example.com first occurrence) should be kept, not 40
    grace_rows = result[result["email"] == "grace@example.com"]
    assert len(grace_rows) == 1
    assert int(grace_rows.iloc[0]["patient_id"]) == 30


def test_age_from_dob_column_created_and_is_integer_gte_zero(pipeline_config, sample_df):
    """age_from_dob is created, is integer type, and all values >= 0."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(sample_df)

    assert "age_from_dob" in result.columns
    assert result["age_from_dob"].dtype in [int, "int64", "int32"]
    assert (result["age_from_dob"] >= 0).all()


def test_bill_collection_rate_created_and_between_0_and_100(pipeline_config, sample_df):
    """bill_collection_rate is created and all values are between 0 and 100 inclusive."""
    transformer = Transformer(pipeline_config)
    result = transformer.transform(sample_df)

    assert "bill_collection_rate" in result.columns
    assert (result["bill_collection_rate"] >= 0).all()
    assert (result["bill_collection_rate"] <= 100).all()


def test_date_columns_parsed_to_datetime(pipeline_config, sample_df):
    """Date columns are converted to datetime dtype after transformation."""
    import pandas as pd

    transformer = Transformer(pipeline_config)
    result = transformer.transform(sample_df)

    for col in ["date_of_birth", "registered_at", "extracted_date"]:
        assert pd.api.types.is_datetime64_any_dtype(result[col]), (
            f"Column '{col}' should be datetime but is {result[col].dtype}"
        )
