"""Shared pytest fixtures and path setup for the ETL test suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

# Make the project root (and therefore ``config`` and ``scripts``) importable.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def dirty_df() -> pd.DataFrame:
    """A small, hand-crafted dirty DataFrame covering every cleaning rule."""
    return pd.DataFrame(
        {
            "TransactionID": ["T1", "T2", "T2", "T3", "T4", "T5", "T6"],
            "CustomerID": ["C1", "C2", "C2", "C3", "C4", "C5", "C6"],
            "CustomerName": ["  john smith ", "MARY JONES", "MARY JONES", "", "  ", "amy lee", "bob ray"],
            "Product": ["Laptop", "Desk", "Desk", "Pen", "Chair", "Blender", "Monitor"],
            "Category": ["Electronics", "Furniture", "Furniture", "Stationery", "Furniture", "Appliances", "Electronics"],
            # T3 has a blank name but is otherwise valid, so it survives as "Unknown".
            # T4 (blank name) is dropped by a negative price, T5 by a zero quantity.
            "Quantity": ["2", "1", "1", "3", "4", "0", "5"],
            "UnitPrice": ["100.0", "50.0", "50.0", "10.0", "-5.0", "20.0", "30.0"],
            "Store": ["Store-A", "Store-B", "Store-B", "Store-C", "Store-D", "Store-E", "Store-A"],
            "City": ["New York", "Chicago", "Chicago", "Boston", "Miami", "Seattle", "Dallas"],
            "State": ["NY", "IL", "IL", "MA", "FL", "WA", "TX"],
            "OrderDate": ["2024-01-15", "02/20/2024", "02/20/2024", "2024-03-10", "10-Apr-2024", "not-a-date", "2024-05-01"],
            "PaymentMethod": ["Cash", "PayPal", "PayPal", "Cash", "Credit Card", "Debit Card", "Cash"],
        }
    )
