"""Tests for src/loader.py."""

import pandas as pd
import pytest

from src.loader import Loader


def test_output_file_created(pipeline_config, sample_df, tmp_path):
    """Loader.load() creates the output CSV file."""
    processed_path = tmp_path / "data" / "processed" / "processed-data.csv"
    config = pipeline_config.copy()
    config["paths"]["processed_data"] = str(processed_path)

    loader = Loader(config)
    loader.load(sample_df)

    assert processed_path.exists()


def test_output_row_count_correct(pipeline_config, sample_df, tmp_path):
    """Written CSV has the same number of rows as the input DataFrame."""
    processed_path = tmp_path / "data" / "processed" / "processed-data.csv"
    config = pipeline_config.copy()
    config["paths"]["processed_data"] = str(processed_path)

    loader = Loader(config)
    loader.load(sample_df)

    written_df = pd.read_csv(processed_path)
    assert len(written_df) == len(sample_df)


def test_idempotency_second_run_produces_same_row_count(pipeline_config, sample_df, tmp_path):
    """Running Loader.load() twice produces the same row count (overwrites, not appends)."""
    processed_path = tmp_path / "data" / "processed" / "processed-data.csv"
    config = pipeline_config.copy()
    config["paths"]["processed_data"] = str(processed_path)

    loader = Loader(config)
    loader.load(sample_df)
    loader.load(sample_df)

    written_df = pd.read_csv(processed_path)
    assert len(written_df) == len(sample_df)
