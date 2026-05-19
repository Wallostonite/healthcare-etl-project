"""Shared pytest fixtures for the MedCore Healthcare ETL test suite."""

import pandas as pd
import pytest


@pytest.fixture
def pipeline_config(tmp_path):
    """Full pipeline config dict pointing to tmp_path directories."""
    raw_file = tmp_path / "data" / "raw" / "raw-data.csv"
    processed_file = tmp_path / "data" / "processed" / "processed-data.csv"
    baseline_file = tmp_path / "data" / "baseline" / "baseline_stats.json"
    log_file = tmp_path / "logs" / "pipeline.log"

    return {
        "pipeline": {"name": "test-pipeline", "version": "1.0"},
        "paths": {
            "raw_data": str(raw_file),
            "processed_data": str(processed_file),
            "baseline_stats": str(baseline_file),
            "log_file": str(log_file),
        },
        "validation": {
            "drop_invalid": False,
            "max_recovery_rate_pct": 100.0,
            "min_outstanding_balance": 0.0,
        },
        "transformation": {
            "fill_city_nulls": "Unknown",
            "fill_billing_nulls_strategy": "median",
            "fill_payment_nulls": 0.0,
            "dedup_column": "email",
            "derived_columns": {
                "age_from_dob": True,
                "bill_collection_rate": True,
            },
        },
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        },
    }


@pytest.fixture
def schema_config():
    """Full 19-column schema configuration dict."""
    return {
        "columns": {
            "patient_id": {"type": "int", "required": True},
            "first_name": {"type": "str", "required": True},
            "last_name": {"type": "str", "required": True},
            "email": {"type": "str", "required": True},
            "phone": {"type": "str", "required": False},
            "date_of_birth": {"type": "date", "required": True},
            "gender": {"type": "str", "required": True},
            "city": {"type": "str", "required": False},
            "insurance_type": {"type": "str", "required": True},
            "registered_at": {"type": "date", "required": True},
            "num_bills": {"type": "float", "required": False, "min": 0.0},
            "lifetime_billed": {"type": "float", "required": False, "min": 0.0},
            "paid_by_patient": {"type": "float", "required": False, "min": 0.0},
            "paid_by_insurance": {"type": "float", "required": False, "min": 0.0},
            "recovery_rate_pct": {"type": "float", "required": False, "min": 0.0, "max": 100.0},
            "outstanding_balance": {"type": "float", "required": False, "min": 0.0},
            "last_claim_date": {"type": "date", "required": False},
            "source_schema": {"type": "str", "required": True},
            "extracted_date": {"type": "date", "required": True},
        }
    }


@pytest.fixture
def validation_config():
    """Validation block only."""
    return {
        "drop_invalid": False,
        "max_recovery_rate_pct": 100.0,
        "min_outstanding_balance": 0.0,
    }


@pytest.fixture
def sample_df():
    """4 clean rows matching the real schema with all required fields."""
    return pd.DataFrame({
        "patient_id": ["1", "2", "3", "4"],
        "first_name": ["Alice", "Bob", "Carol", "Dave"],
        "last_name": ["Smith", "Jones", "Brown", "Wilson"],
        "email": ["alice@example.com", "bob@example.com", "carol@example.com", "dave@example.com"],
        "phone": ["555-0001", "555-0002", "555-0003", "555-0004"],
        "date_of_birth": ["1985-03-15", "1990-07-22", "1975-11-30", "2000-01-01"],
        "gender": ["Female", "Male", "Female", "Male"],
        "city": ["New York", "Los Angeles", "Chicago", "Houston"],
        "insurance_type": ["Private", "Medicare", "Medicaid", "Uninsured"],
        "registered_at": ["2020-01-10", "2019-05-20", "2021-09-01", "2018-03-14"],
        "num_bills": ["3", "5", "2", "8"],
        "lifetime_billed": ["1500.00", "3200.00", "800.00", "12000.00"],
        "paid_by_patient": ["300.00", "640.00", "160.00", "2400.00"],
        "paid_by_insurance": ["1000.00", "2200.00", "500.00", "8000.00"],
        "recovery_rate_pct": ["86.67", "88.75", "82.50", "86.67"],
        "outstanding_balance": ["200.00", "360.00", "140.00", "1600.00"],
        "last_claim_date": ["2023-01-15", "2023-02-20", "2023-03-10", "2023-04-05"],
        "source_schema": ["healthcare", "healthcare", "healthcare", "healthcare"],
        "extracted_date": ["2024-01-01", "2024-01-01", "2024-01-01", "2024-01-01"],
    })


@pytest.fixture
def dirty_df():
    """6 rows with known data quality issues."""
    return pd.DataFrame({
        "patient_id": ["10", "20", "30", "40", "50", "60"],
        "first_name": ["Eve", "Frank", "Grace", "Hank", "Iris", "Jack"],
        "last_name": ["A", "B", "C", "D", "E", "F"],
        "email": [
            "eve@example.com",
            "frank@example.com",
            "grace@example.com",
            "grace@example.com",  # duplicate email (same as row idx 2)
            "iris@example.com",
            "jack@example.com",
        ],
        "phone": ["555-1001", "555-1002", "555-1003", "555-1004", "555-1005", "555-1006"],
        "date_of_birth": [
            "1980-01-01", "1970-06-15", "1995-09-20",
            "1988-12-12", "2001-03-03", "1965-07-07",
        ],
        "gender": ["Female", "Male", "Female", "Male", "Female", "Male"],
        "city": [None, "Seattle", "Denver", "Atlanta", "Boston", "Miami"],  # 1 null city
        "insurance_type": [
            "Private", "Medicare", "Medicaid", "Corporate", "Uninsured", "Private"
        ],
        "registered_at": [
            "2020-01-01", "2019-06-01", "2021-03-01",
            "2018-07-01", "2022-01-01", "2017-05-01",
        ],
        "num_bills": ["4", "6", "3", "9", "2", "7"],
        "lifetime_billed": ["2000.00", "5000.00", "1200.00", "8000.00", "600.00", "15000.00"],
        "paid_by_patient": [None, "500.00", "120.00", "800.00", "60.00", "1500.00"],  # 1 null
        "paid_by_insurance": ["1500.00", "4000.00", "900.00", "6000.00", "400.00", "10000.00"],
        "recovery_rate_pct": ["75.0", "90.0", "115.0", "85.0", "76.67", "76.67"],  # 1 > 100
        "outstanding_balance": ["500.00", "500.00", "180.00", "-100.00", "140.00", "3500.00"],  # 1 < 0
        "last_claim_date": [
            "2023-01-01", "2023-02-01", "2023-03-01",
            "2023-04-01", "2023-05-01", "2023-06-01",
        ],
        "source_schema": ["healthcare"] * 6,
        "extracted_date": ["2024-01-01"] * 6,
    })


@pytest.fixture
def raw_csv_file(tmp_path, sample_df):
    """Write sample_df to a temporary CSV file and return its path."""
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    csv_path = raw_dir / "raw-data.csv"
    sample_df.to_csv(csv_path, index=False)
    return csv_path
