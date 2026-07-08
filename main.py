"""Orchestrator for the Customer Sales ETL pipeline.

Runs the pipeline end to end: generate the dataset (if missing) → Extract →
Transform → Load. User-friendly status is printed to the console while full
detail is written to ``logs/pipeline.log``. Exits with a non-zero status code
if any stage fails.

Usage:
    python main.py
"""

from __future__ import annotations

import sys

from config import CLEAN_CSV, DB_PATH, RAW_CSV, get_logger
from scripts.extract import extract
from scripts.generate_data import generate
from scripts.load import load
from scripts.transform import transform

logger = get_logger("pipeline")


def run_pipeline() -> int:
    """Execute the full ETL pipeline.

    Returns:
        ``0`` on success, ``1`` on failure.
    """
    logger.info("=" * 60)
    logger.info("Pipeline Started")
    print("Customer Sales ETL Pipeline")
    print("-" * 40)

    try:
        # 0. Ensure a raw dataset exists (generate a reproducible one if not).
        if not RAW_CSV.exists():
            print("[0/3] Raw dataset not found - generating sample data...")
            generate()

        # 1. Extract.
        print("[1/3] Extracting raw data...")
        raw_df = extract(RAW_CSV)
        print(f"      -> {len(raw_df):,} raw rows read")

        # 2. Transform.
        print("[2/3] Transforming and cleaning data...")
        clean_df = transform(raw_df)
        print(f"      -> {len(clean_df):,} clean rows produced")

        # 3. Load.
        print("[3/3] Loading data to CSV and SQLite...")
        load(clean_df)
        print(f"      -> CSV : {CLEAN_CSV}")
        print(f"      -> DB  : {DB_PATH}")

    except FileNotFoundError as exc:
        logger.exception("Pipeline failed: missing file")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - top-level guard for user feedback.
        logger.exception("Pipeline failed with an unexpected error")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    logger.info("Pipeline Finished")
    logger.info("=" * 60)
    print("-" * 40)
    print("Pipeline completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
