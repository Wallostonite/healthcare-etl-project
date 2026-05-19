"""Configuration loader for the MedCore Healthcare ETL pipeline."""

import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Loads YAML configuration files for the ETL pipeline."""

    def load_pipeline_config(self, path: str) -> dict:
        """Load the pipeline configuration YAML file.

        Args:
            path: Path to the pipeline config YAML file.

        Returns:
            Dictionary of pipeline configuration.

        Raises:
            FileNotFoundError: If the config file does not exist.
        """
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(
                f"Pipeline config file not found: '{path}'. "
                "Please ensure 'config/pipeline.yaml' exists in the project root."
            )
        with p.open("r") as f:
            config = yaml.safe_load(f)
        logger.info("Loaded pipeline config from '%s'", path)
        return config

    def load_schema_config(self, path: str) -> dict:
        """Load the schema configuration YAML file.

        Args:
            path: Path to the schema config YAML file.

        Returns:
            Dictionary of schema configuration.

        Raises:
            FileNotFoundError: If the config file does not exist.
        """
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(
                f"Schema config file not found: '{path}'. "
                "Please ensure 'config/schema.yaml' exists in the project root."
            )
        with p.open("r") as f:
            config = yaml.safe_load(f)
        logger.info("Loaded schema config from '%s'", path)
        return config
