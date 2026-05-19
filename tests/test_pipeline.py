"""Integration tests for src/pipeline.py."""

import json

import pandas as pd
import pytest
import yaml

from src.pipeline import Pipeline


@pytest.fixture
def pipeline_yaml_file(tmp_path, pipeline_config, sample_df):
    """Write sample data and config files to tmp_path; return config file paths."""
    # Write raw data CSV
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw_csv = raw_dir / "raw-data.csv"
    sample_df.to_csv(raw_csv, index=False)

    # Update config paths to use tmp_path
    pipeline_config["paths"]["raw_data"] = str(raw_csv)

    # Write pipeline YAML
    pipeline_yaml = tmp_path / "pipeline.yaml"
    pipeline_yaml.write_text(yaml.dump(pipeline_config))

    return pipeline_yaml


@pytest.fixture
def schema_yaml_file(tmp_path, schema_config):
    """Write schema config to tmp_path YAML file."""
    schema_yaml = tmp_path / "schema.yaml"
    schema_yaml.write_text(yaml.dump(schema_config))
    return schema_yaml


def test_pipeline_run_creates_processed_csv(pipeline_yaml_file, schema_yaml_file, pipeline_config):
    """Running the full pipeline creates the processed CSV file."""
    processed_path = pipeline_config["paths"]["processed_data"]

    pipeline = Pipeline(str(pipeline_yaml_file), str(schema_yaml_file))
    pipeline.run()

    import pathlib
    assert pathlib.Path(processed_path).exists()


def test_pipeline_run_creates_baseline_json(pipeline_yaml_file, schema_yaml_file, pipeline_config):
    """Running the full pipeline creates the baseline JSON file."""
    baseline_path = pipeline_config["paths"]["baseline_stats"]

    pipeline = Pipeline(str(pipeline_yaml_file), str(schema_yaml_file))
    pipeline.run()

    import pathlib
    assert pathlib.Path(baseline_path).exists()


def test_baseline_has_required_stat_keys(pipeline_yaml_file, schema_yaml_file, pipeline_config):
    """The baseline JSON contains mean, std, min, max for at least one numeric column."""
    baseline_path = pipeline_config["paths"]["baseline_stats"]

    pipeline = Pipeline(str(pipeline_yaml_file), str(schema_yaml_file))
    pipeline.run()

    with open(baseline_path) as f:
        stats = json.load(f)

    assert len(stats) > 0
    for col, col_stats in stats.items():
        assert "mean" in col_stats
        assert "std" in col_stats
        assert "min" in col_stats
        assert "max" in col_stats
        break  # checking at least one column is sufficient
