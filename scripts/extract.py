"""Extract stage of the ETL pipeline.

Responsible for validating that the source file exists and loading it into a
pandas :class:`~pandas.DataFrame`.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import RAW_CSV, get_logger

logger = get_logger("extract")


def extract(path: Path = RAW_CSV) -> pd.DataFrame:
    """Read the raw sales CSV into a DataFrame.

    Args:
        path: Path to the raw CSV file.

    Returns:
        The raw sales data as a DataFrame (dtypes kept as ``str`` to preserve
        the messy values for the transform stage).

    Raises:
        FileNotFoundError: If the source file does not exist.
        ValueError: If the source file is empty or cannot be parsed.
    """
    logger.info("Extract started for %s", path)

    if not path.exists():
        logger.error("Source file not found: %s", path)
        raise FileNotFoundError(f"Source file not found: {path}")

    try:
        # Read everything as strings so we control cleaning/coercion in Transform.
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError as exc:
        logger.error("Source file is empty: %s", path)
        raise ValueError(f"Source file is empty: {path}") from exc
    except Exception as exc:  # noqa: BLE001 - log and re-raise with context.
        logger.exception("Failed to read source file: %s", path)
        raise ValueError(f"Failed to read source file: {path}") from exc

    logger.info("Extract completed: %d rows, %d columns", len(df), df.shape[1])
    return df


if __name__ == "__main__":
    frame = extract()
    print(frame.head())
