"""Load stage of the ETL pipeline.

Writes the cleaned data to a CSV file and loads it into a SQLite database,
replacing any existing table.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from config import CLEAN_CSV, DB_PATH, TABLE_NAME, ensure_directories, get_logger

logger = get_logger("load")


def load(
    df: pd.DataFrame,
    clean_csv: Path = CLEAN_CSV,
    db_path: Path = DB_PATH,
    table_name: str = TABLE_NAME,
) -> None:
    """Persist the cleaned DataFrame to CSV and SQLite.

    Args:
        df: The cleaned sales data.
        clean_csv: Destination path for the cleaned CSV.
        db_path: Destination path for the SQLite database file.
        table_name: Name of the table to (re)create.

    Raises:
        sqlite3.Error: If writing to the database fails.
    """
    logger.info("Load started")
    ensure_directories()

    # 1. Cleaned CSV.
    df.to_csv(clean_csv, index=False)
    logger.info("Wrote cleaned CSV: %s (%d rows)", clean_csv, len(df))

    # 2. SQLite database (context manager commits/rolls back automatically).
    try:
        with sqlite3.connect(db_path) as conn:
            df.to_sql(table_name, conn, if_exists="replace", index=False)
        logger.info("Loaded %d rows into '%s' table at %s", len(df), table_name, db_path)
    except sqlite3.Error:
        logger.exception("Failed to load data into SQLite database: %s", db_path)
        raise

    logger.info("Load completed")


if __name__ == "__main__":
    from extract import extract
    from transform import transform

    load(transform(extract()))
