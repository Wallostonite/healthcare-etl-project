"""Transformer module for the MedCore Healthcare ETL pipeline."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)

# Columns that should be parsed as dates
DATE_COLUMNS = ["date_of_birth", "registered_at", "last_claim_date", "extracted_date"]

# Numeric columns to coerce to float
NUMERIC_COLUMNS = [
    "num_bills",
    "lifetime_billed",
    "paid_by_patient",
    "paid_by_insurance",
    "recovery_rate_pct",
    "outstanding_balance",
]


class Transformer:
    """Transforms and cleans the validated (but unrepaired) DataFrame."""

    def __init__(self, config: dict) -> None:
        """Initialize the Transformer with pipeline configuration.

        Args:
            config: The full pipeline configuration dictionary.
        """
        self._config = config
        self._tx_config = config.get("transformation", {})

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply all transformation and repair steps.

        Steps (in order):
          1. Parse date columns to datetime.
          2. Coerce numeric columns to float.
          3. Fill nulls per column strategy.
          4. Fix impossible values (cap/clamp).
          5. Deduplicate on email (keep lowest patient_id).
          6. Add derived columns (age_from_dob, bill_collection_rate).
          7. reset_index(drop=True).

        Args:
            df: Input DataFrame (may contain nulls and invalid values).

        Returns:
            Cleaned and enriched DataFrame.
        """
        df = df.copy()
        logger.info("Transformer starting with %d rows", len(df))

        # Step 1: Parse date columns
        for col in DATE_COLUMNS:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        logger.info("Step 1 complete: date columns parsed")

        # Step 2: Coerce numeric columns to float
        for col in NUMERIC_COLUMNS:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        logger.info("Step 2 complete: numeric columns coerced to float")

        # Step 3: Fill nulls
        fill_city = self._tx_config.get("fill_city_nulls", "Unknown")
        fill_payment = float(self._tx_config.get("fill_payment_nulls", 0.0))

        # city → fill with configured string
        if "city" in df.columns:
            null_count = df["city"].isna().sum()
            df["city"] = df["city"].fillna(fill_city)
            logger.info("Step 3a: Filled %d null 'city' values with '%s'", null_count, fill_city)

        # num_bills, lifetime_billed, recovery_rate_pct → median
        for col in ["num_bills", "lifetime_billed", "recovery_rate_pct"]:
            if col in df.columns:
                median_val = df[col].median()
                null_count = df[col].isna().sum()
                df[col] = df[col].fillna(median_val)
                logger.info(
                    "Step 3b: Filled %d null '%s' values with median %.4f",
                    null_count, col, median_val,
                )

        # paid_by_patient, paid_by_insurance, outstanding_balance → 0.0
        for col in ["paid_by_patient", "paid_by_insurance", "outstanding_balance"]:
            if col in df.columns:
                null_count = df[col].isna().sum()
                df[col] = df[col].fillna(fill_payment)
                logger.info(
                    "Step 3c: Filled %d null '%s' values with %.1f",
                    null_count, col, fill_payment,
                )

        # last_claim_date → mode (most common non-null date)
        if "last_claim_date" in df.columns:
            null_count = df["last_claim_date"].isna().sum()
            mode_series = df["last_claim_date"].dropna().mode()
            if not mode_series.empty:
                mode_date = mode_series.iloc[0]
                df["last_claim_date"] = df["last_claim_date"].fillna(mode_date)
                logger.info(
                    "Step 3d: Filled %d null 'last_claim_date' values with mode %s",
                    null_count, mode_date,
                )

        logger.info("Step 3 complete: null filling done")

        # Step 4: Fix impossible values
        if "recovery_rate_pct" in df.columns:
            over_100 = (df["recovery_rate_pct"] > 100).sum()
            df["recovery_rate_pct"] = df["recovery_rate_pct"].clip(upper=100.0)
            logger.info(
                "Step 4a: Capped %d 'recovery_rate_pct' values at 100.0", over_100
            )

        if "outstanding_balance" in df.columns:
            negative = (df["outstanding_balance"] < 0).sum()
            df["outstanding_balance"] = df["outstanding_balance"].clip(lower=0.0)
            logger.info(
                "Step 4b: Set %d negative 'outstanding_balance' values to 0.0", negative
            )

        logger.info("Step 4 complete: impossible values fixed")

        # Step 5: Deduplicate on email, keep first by patient_id (ascending)
        dedup_col = self._tx_config.get("dedup_column", "email")
        if dedup_col in df.columns and "patient_id" in df.columns:
            df["patient_id"] = pd.to_numeric(df["patient_id"], errors="coerce")
            before_dedup = len(df)
            df = df.sort_values("patient_id", ascending=True)
            df = df.drop_duplicates(subset=[dedup_col], keep="first")
            removed = before_dedup - len(df)
            logger.info(
                "Step 5: Deduplicated on '%s', removed %d duplicate rows (%d remaining)",
                dedup_col, removed, len(df),
            )

        logger.info("Step 5 complete: deduplication done")

        # Step 6: Add derived columns
        derived = self._tx_config.get("derived_columns", {})

        if derived.get("age_from_dob") and "date_of_birth" in df.columns:
            today = pd.Timestamp.today()
            df["age_from_dob"] = ((today - df["date_of_birth"]).dt.days // 365).astype(int)
            logger.info("Step 6a: Added 'age_from_dob' derived column")

        if derived.get("bill_collection_rate") and all(
            c in df.columns for c in ["paid_by_patient", "paid_by_insurance", "lifetime_billed"]
        ):
            df["bill_collection_rate"] = (
                (df["paid_by_patient"] + df["paid_by_insurance"])
                / df["lifetime_billed"]
                * 100
            ).clip(0, 100).round(2)
            logger.info("Step 6b: Added 'bill_collection_rate' derived column")

        logger.info("Step 6 complete: derived columns added")

        # Step 7: reset index
        df = df.reset_index(drop=True)
        logger.info("Transformer complete: %d rows in output", len(df))
        return df
