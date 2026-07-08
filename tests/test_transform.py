"""Tests for the transform stage."""

from __future__ import annotations

import re

import pandas as pd

from scripts.transform import transform

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def test_no_duplicates(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    assert result.duplicated().sum() == 0


def test_no_invalid_quantities_or_prices(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    assert (result["Quantity"] > 0).all()
    assert (result["UnitPrice"] > 0).all()


def test_no_blank_customer_names(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    assert (result["CustomerName"].str.strip() != "").all()
    # The blank-name rows in the fixture become "Unknown".
    assert "Unknown" in result["CustomerName"].values


def test_customer_names_are_title_cased(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    known = result.loc[result["CustomerName"] != "Unknown", "CustomerName"]
    assert (known == known.str.title()).all()


def test_dates_are_standardized(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    assert result["OrderDate"].apply(lambda d: bool(_ISO_DATE.match(d))).all()


def test_total_amount_is_correct(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    expected = (result["Quantity"] * result["UnitPrice"]).round(2)
    pd.testing.assert_series_equal(result["TotalAmount"], expected, check_names=False)


def test_sorted_by_order_date(dirty_df: pd.DataFrame) -> None:
    result = transform(dirty_df)
    assert list(result["OrderDate"]) == sorted(result["OrderDate"])


def test_invalid_date_row_dropped(dirty_df: pd.DataFrame) -> None:
    # The fixture row with "not-a-date" also has Quantity 0, but the date rule
    # alone must ensure no unparseable dates survive.
    result = transform(dirty_df)
    assert "not-a-date" not in result["OrderDate"].values
