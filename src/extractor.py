"""Extractor module for the MedCore Healthcare ETL pipeline."""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class Extractor:
    """Extracts raw data from a CSV source file."""

    def __init__(self, config: dict) -> None:
        """Initialize the Extractor with pipeline configuration.

        Args:
            config: The full pipeline configuration dictionary.
        """
        self._config = config
        self._raw_path = config["paths"]["raw_data"]

    def extract(self) -> pd.DataFrame:
        """Extract raw data from the configured CSV file.

        All columns are read as strings (dtype=str) to preserve raw values
        before any type coercion in validation/transformation steps.

        Returns:
            DataFrame with all columns as string dtype.

        Raises:
            FileNotFoundError: If the source CSV file does not exist.
        """
        path = Path(self._raw_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Raw data file not found: '{self._raw_path}'. "
                "Please ensure the file exists at the configured path."
            )

        logger.info("Extracting data from '%s'", self._raw_path)
        df = pd.read_csv(path, dtype=str)

        logger.info(
            "Extracted %d rows and %d columns from '%s'",
            len(df),
            len(df.columns),
            self._raw_path,
        )
        return df
