"""Tests for the load stage."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from scripts.load import load


def _sample_clean_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "TransactionID": ["T1", "T2"],
            "CustomerName": ["John Smith", "Mary Jones"],
            "Quantity": [2, 1],
            "UnitPrice": [100.0, 50.0],
            "TotalAmount": [200.0, 50.0],
            "OrderDate": ["2024-01-15", "2024-02-20"],
            "PaymentMethod": ["Cash", "PayPal"],
        }
    )


def test_load_creates_csv_and_db(tmp_path: Path) -> None:
    df = _sample_clean_df()
    csv_path = tmp_path / "clean.csv"
    db_path = tmp_path / "sales.db"

    load(df, clean_csv=csv_path, db_path=db_path, table_name="sales")

    assert csv_path.exists()
    assert db_path.exists()


def test_load_table_has_expected_rows(tmp_path: Path) -> None:
    df = _sample_clean_df()
    csv_path = tmp_path / "clean.csv"
    db_path = tmp_path / "sales.db"

    load(df, clean_csv=csv_path, db_path=db_path, table_name="sales")

    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        columns = [row[1] for row in conn.execute("PRAGMA table_info(sales)")]

    assert count == len(df)
    assert "TotalAmount" in columns


def test_load_replaces_existing_table(tmp_path: Path) -> None:
    df = _sample_clean_df()
    csv_path = tmp_path / "clean.csv"
    db_path = tmp_path / "sales.db"

    load(df, clean_csv=csv_path, db_path=db_path, table_name="sales")
    # Load a single-row frame; replace mode should leave exactly 1 row.
    load(df.head(1), clean_csv=csv_path, db_path=db_path, table_name="sales")

    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]

    assert count == 1
