"""Validator module for the MedCore Healthcare ETL pipeline."""

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


class Validator:
    """Validates a raw DataFrame against a schema configuration."""

    def __init__(self, schema: dict, validation_config: dict) -> None:
        """Initialize the Validator.

        Args:
            schema: The schema configuration dict (from schema.yaml).
            validation_config: The validation block from pipeline.yaml.
        """
        self._schema = schema.get("columns", {})
        self._validation_config = validation_config

    def validate(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
        """Validate the DataFrame against the schema.

        Checks performed:
          1. Required columns present — if any missing, all rows are invalid.
          2. Type coercion (int/float via pd.to_numeric, date via pd.to_datetime).
          3. Range checks (min/max) for numeric columns.

        Optional columns with null values do NOT invalidate rows.

        Args:
            df: The raw input DataFrame (all columns as strings).

        Returns:
            A tuple of (valid_df, invalid_df, report_dict).
            report_dict keys: total_rows, valid_rows, invalid_rows, issues.
        """
        df = df.copy()
        issues: list[dict[str, Any]] = []
        invalid_mask = pd.Series(False, index=df.index)

        # --- Check 1: required columns present ---
        col_defs = self._schema
        required_cols = [col for col, spec in col_defs.items() if spec.get("required", False)]
        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            issue = {
                "check": "required_columns",
                "missing": missing_cols,
                "rows_affected": len(df),
            }
            issues.append(issue)
            logger.warning("Required columns missing: %s — all rows invalid", missing_cols)
            report = {
                "total_rows": len(df),
                "valid_rows": 0,
                "invalid_rows": len(df),
                "issues": issues,
            }
            return df.iloc[0:0].copy(), df.copy(), report

        # --- Check 2 & 3: type coercion and range checks ---
        numeric_types = {"int", "float"}
        date_types = {"date"}

        for col, spec in col_defs.items():
            if col not in df.columns:
                continue

            col_type = spec.get("type", "str")
            required = spec.get("required", False)
            col_min = spec.get("min")
            col_max = spec.get("max")

            # Type coercion checks
            if col_type in numeric_types:
                coerced = pd.to_numeric(df[col], errors="coerce")
                # Rows where value was non-null but coercion failed are type errors
                type_fail_mask = df[col].notna() & coerced.isna()
                if type_fail_mask.any():
                    count = int(type_fail_mask.sum())
                    issues.append({
                        "check": "type_coercion",
                        "column": col,
                        "expected_type": col_type,
                        "rows_affected": count,
                    })
                    logger.warning(
                        "Type coercion failed for column '%s' (%s rows)", col, count
                    )
                    invalid_mask |= type_fail_mask

                # Range checks on successfully coerced numeric values
                if col_min is not None:
                    range_fail = coerced.notna() & (coerced < col_min)
                    if range_fail.any():
                        count = int(range_fail.sum())
                        issues.append({
                            "check": "range_min",
                            "column": col,
                            "min": col_min,
                            "rows_affected": count,
                        })
                        logger.warning(
                            "Column '%s': %d rows below min %s", col, count, col_min
                        )
                        invalid_mask |= range_fail

                if col_max is not None:
                    range_fail = coerced.notna() & (coerced > col_max)
                    if range_fail.any():
                        count = int(range_fail.sum())
                        issues.append({
                            "check": "range_max",
                            "column": col,
                            "max": col_max,
                            "rows_affected": count,
                        })
                        logger.warning(
                            "Column '%s': %d rows above max %s", col, count, col_max
                        )
                        invalid_mask |= range_fail

            elif col_type in date_types:
                coerced = pd.to_datetime(df[col], errors="coerce")
                type_fail_mask = df[col].notna() & coerced.isna()
                if type_fail_mask.any():
                    count = int(type_fail_mask.sum())
                    issues.append({
                        "check": "type_coercion",
                        "column": col,
                        "expected_type": "date",
                        "rows_affected": count,
                    })
                    logger.warning(
                        "Date parse failed for column '%s' (%s rows)", col, count
                    )
                    invalid_mask |= type_fail_mask

        valid_df = df[~invalid_mask].copy()
        invalid_df = df[invalid_mask].copy()

        report = {
            "total_rows": len(df),
            "valid_rows": int((~invalid_mask).sum()),
            "invalid_rows": int(invalid_mask.sum()),
            "issues": issues,
        }

        logger.info(
            "Validation complete: %d total, %d valid, %d invalid, %d issue types",
            report["total_rows"],
            report["valid_rows"],
            report["invalid_rows"],
            len(issues),
        )
        return valid_df, invalid_df, report
