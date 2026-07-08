"""Central configuration and shared utilities for the Customer Sales ETL pipeline.

This module keeps all filesystem paths and the logging setup in one place so the
extract/transform/load modules never have to duplicate configuration.
"""

from __future__ import annotations

import logging
from pathlib import Path

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
BASE_DIR: Path = Path(__file__).resolve().parent

DATA_DIR: Path = BASE_DIR / "data"
RAW_DIR: Path = DATA_DIR / "raw"
OUTPUT_DIR: Path = BASE_DIR / "output"
DATABASE_DIR: Path = BASE_DIR / "database"
LOGS_DIR: Path = BASE_DIR / "logs"
SQL_DIR: Path = BASE_DIR / "sql"

RAW_CSV: Path = RAW_DIR / "sales.csv"
CLEAN_CSV: Path = OUTPUT_DIR / "clean_sales.csv"
DB_PATH: Path = DATABASE_DIR / "sales.db"
LOG_PATH: Path = LOGS_DIR / "pipeline.log"
SQL_PATH: Path = SQL_DIR / "analysis.sql"

TABLE_NAME: str = "sales"

# Columns expected in the raw dataset.
RAW_COLUMNS: list[str] = [
    "TransactionID",
    "CustomerID",
    "CustomerName",
    "Product",
    "Category",
    "Quantity",
    "UnitPrice",
    "Store",
    "City",
    "State",
    "OrderDate",
    "PaymentMethod",
]


def ensure_directories() -> None:
    """Create all directories the pipeline writes to, if they do not exist."""
    for directory in (RAW_DIR, OUTPUT_DIR, DATABASE_DIR, LOGS_DIR, SQL_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def get_logger(name: str = "etl") -> logging.Logger:
    """Return a configured logger writing to both ``logs/pipeline.log`` and stdout.

    The logger is configured only once; repeated calls return the same instance
    without adding duplicate handlers.

    Args:
        name: Logger name, typically the module name.

    Returns:
        A configured :class:`logging.Logger`.
    """
    ensure_directories()

    logger = logging.getLogger(name)
    if logger.handlers:  # Already configured.
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-12s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    logger.propagate = False
    return logger
