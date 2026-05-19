"""Tests for src/config_loader.py."""

import pytest
import yaml

from src.config_loader import ConfigLoader


def test_loads_pipeline_config_successfully(tmp_path):
    """ConfigLoader.load_pipeline_config returns a dict from a valid YAML file."""
    config_data = {"pipeline": {"name": "test"}, "paths": {"raw_data": "data/raw/raw.csv"}}
    config_file = tmp_path / "pipeline.yaml"
    config_file.write_text(yaml.dump(config_data))

    loader = ConfigLoader()
    result = loader.load_pipeline_config(str(config_file))

    assert isinstance(result, dict)
    assert result["pipeline"]["name"] == "test"


def test_loads_schema_config_successfully(tmp_path):
    """ConfigLoader.load_schema_config returns a dict from a valid YAML file."""
    schema_data = {"columns": {"patient_id": {"type": "int", "required": True}}}
    schema_file = tmp_path / "schema.yaml"
    schema_file.write_text(yaml.dump(schema_data))

    loader = ConfigLoader()
    result = loader.load_schema_config(str(schema_file))

    assert isinstance(result, dict)
    assert "columns" in result
    assert "patient_id" in result["columns"]


def test_raises_file_not_found_for_missing_pipeline_config(tmp_path):
    """ConfigLoader raises FileNotFoundError for a non-existent pipeline config."""
    loader = ConfigLoader()
    with pytest.raises(FileNotFoundError, match="Pipeline config file not found"):
        loader.load_pipeline_config(str(tmp_path / "nonexistent.yaml"))


def test_raises_file_not_found_for_missing_schema_config(tmp_path):
    """ConfigLoader raises FileNotFoundError for a non-existent schema config."""
    loader = ConfigLoader()
    with pytest.raises(FileNotFoundError, match="Schema config file not found"):
        loader.load_schema_config(str(tmp_path / "nonexistent.yaml"))
