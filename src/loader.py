"""Loader module for the MedCore Healthcare ETL pipeline."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class Loader:
    """Writes the processed DataFrame to the configured output path."""

    def __init__(self, config: dict) -> None:
        """Initialize the Loader with pipeline configuration.

        Args:
            config: The full pipeline configuration dictionary.
        """
        self._config = config
        self._output_path = config["paths"]["processed_data"]

    def load(self, df: pd.DataFrame) -> None:
        """Write the DataFrame to the processed output CSV (always overwrites).

        Creates parent directories as needed.

        Args:
            df: Transformed DataFrame to write.
        """
        output_path = Path(self._output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(output_path, index=False)
        logger.info(
            "Loaded %d rows to '%s'", len(df), self._output_path
        )
