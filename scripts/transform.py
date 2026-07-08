"""Transform stage of the ETL pipeline.

Cleans the raw sales data by removing duplicates and invalid rows, normalising
text, standardising dates and deriving the ``TotalAmount`` column. Each cleaning
step is a small, testable function and logs its effect on the row count.
"""

from __future__ import annotations

import pandas as pd

from config import get_logger

logger = get_logger("transform")

# String columns that should have surrounding whitespace stripped.
_STRING_COLUMNS = [
    "TransactionID",
    "CustomerID",
    "CustomerName",
    "Product",
    "Category",
    "Store",
    "City",
    "State",
    "PaymentMethod",
]

# Date formats present in the raw feed, tried in order.
_DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"]


def _strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading/trailing whitespace from all string columns."""
    for col in _STRING_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    logger.info("Trimmed whitespace on %d string columns", len(_STRING_COLUMNS))
    return df


def _remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Drop fully duplicated rows."""
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    logger.info("Removed %d duplicate rows (%d -> %d)", before - len(df), before, len(df))
    return df


def _normalize_customer_names(df: pd.DataFrame) -> pd.DataFrame:
    """Title-case customer names and fill blank/missing names with 'Unknown'."""
    names = df["CustomerName"].astype(str).str.strip()
    # Treat empty strings and common null-like tokens as missing.
    missing = names.eq("") | names.str.lower().isin({"nan", "none", "null"})
    normalized = names.str.title()
    normalized = normalized.where(~missing, "Unknown")
    filled = int(missing.sum())
    df["CustomerName"] = normalized
    logger.info("Normalized customer names; filled %d blank names with 'Unknown'", filled)
    return df


def _coerce_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """Convert Quantity and UnitPrice to numeric, dropping rows that fail."""
    before = len(df)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
    df = df.dropna(subset=["Quantity", "UnitPrice"]).reset_index(drop=True)
    logger.info(
        "Coerced numeric columns; dropped %d rows with non-numeric qty/price (%d -> %d)",
        before - len(df),
        before,
        len(df),
    )
    return df


def _remove_invalid_quantities(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows with quantity <= 0."""
    before = len(df)
    df = df[df["Quantity"] > 0].reset_index(drop=True)
    df["Quantity"] = df["Quantity"].astype(int)
    logger.info("Removed %d rows with invalid quantity (%d -> %d)", before - len(df), before, len(df))
    return df


def _remove_invalid_prices(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows with unit price <= 0."""
    before = len(df)
    df = df[df["UnitPrice"] > 0].reset_index(drop=True)
    logger.info("Removed %d rows with invalid price (%d -> %d)", before - len(df), before, len(df))
    return df


def _standardize_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Parse mixed-format dates, drop invalid ones and store as YYYY-MM-DD."""
    before = len(df)
    raw = df["OrderDate"].astype(str).str.strip()

    parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for fmt in _DATE_FORMATS:
        mask = parsed.isna()
        if not mask.any():
            break
        attempt = pd.to_datetime(raw[mask], format=fmt, errors="coerce")
        parsed.loc[mask] = attempt

    df = df.assign(OrderDate=parsed)
    df = df.dropna(subset=["OrderDate"]).reset_index(drop=True)
    df["OrderDate"] = df["OrderDate"].dt.strftime("%Y-%m-%d")
    logger.info(
        "Standardized dates; dropped %d rows with invalid dates (%d -> %d)",
        before - len(df),
        before,
        len(df),
    )
    return df


def _add_total_amount(df: pd.DataFrame) -> pd.DataFrame:
    """Add TotalAmount = Quantity * UnitPrice (rounded to 2 decimals)."""
    df["TotalAmount"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    logger.info("Added TotalAmount column")
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Run the full cleaning pipeline on the raw sales DataFrame.

    Args:
        df: Raw sales data from the extract stage.

    Returns:
        A cleaned DataFrame sorted by ``OrderDate``.
    """
    logger.info("Transform started with %d raw rows", len(df))

    df = df.copy()
    df = _strip_whitespace(df)
    df = _remove_duplicates(df)
    df = _normalize_customer_names(df)
    df = _coerce_numeric(df)
    df = _remove_invalid_quantities(df)
    df = _remove_invalid_prices(df)
    df = _standardize_dates(df)
    df = _add_total_amount(df)

    df = df.sort_values("OrderDate").reset_index(drop=True)

    logger.info("Transform completed with %d clean rows", len(df))
    return df


if __name__ == "__main__":
    from extract import extract

    print(transform(extract()).head())
