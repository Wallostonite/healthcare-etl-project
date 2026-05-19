"""Tests for src/baseline.py."""

import json

import pandas as pd
import pytest

from src.baseline import BaselineCalculator


@pytest.fixture
def numeric_df():
    """A small DataFrame with mixed numeric and string columns."""
    return pd.DataFrame({
        "patient_id": [1, 2, 3, 4],
        "age_from_dob": [38, 33, 48, 24],
        "num_bills": [3.0, 5.0, 2.0, 8.0],
        "lifetime_billed": [1500.0, 3200.0, 800.0, 12000.0],
        "first_name": ["Alice", "Bob", "Carol", "Dave"],  # string — should be excluded
        "city": ["NY", "LA", "CH", "HO"],                  # string — should be excluded
    })


def test_stats_have_mean_std_min_max_keys(numeric_df):
    """Each column in the baseline stats dict has mean, std, min, max keys."""
    calc = BaselineCalculator()
    stats = calc.compute(numeric_df)

    for col, col_stats in stats.items():
        assert "mean" in col_stats, f"'mean' missing from stats for column '{col}'"
        assert "std" in col_stats, f"'std' missing from stats for column '{col}'"
        assert "min" in col_stats, f"'min' missing from stats for column '{col}'"
        assert "max" in col_stats, f"'max' missing from stats for column '{col}'"


def test_string_columns_excluded(numeric_df):
    """String columns are not included in the baseline stats."""
    calc = BaselineCalculator()
    stats = calc.compute(numeric_df)

    assert "first_name" not in stats
    assert "city" not in stats


def test_save_creates_json_file(numeric_df, tmp_path):
    """BaselineCalculator.save() creates a JSON file at the specified path."""
    calc = BaselineCalculator()
    stats = calc.compute(numeric_df)

    output_path = tmp_path / "baseline" / "baseline_stats.json"
    calc.save(stats, str(output_path))

    assert output_path.exists()


def test_json_roundtrip(numeric_df, tmp_path):
    """Stats saved to JSON can be loaded back with identical values."""
    calc = BaselineCalculator()
    stats = calc.compute(numeric_df)

    output_path = tmp_path / "baseline" / "baseline_stats.json"
    calc.save(stats, str(output_path))

    with output_path.open("r") as f:
        loaded = json.load(f)

    assert loaded == stats
