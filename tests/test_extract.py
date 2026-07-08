"""Tests for the extract stage."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from scripts.extract import extract


def test_extract_returns_dataframe(tmp_path: Path) -> None:
    """A valid CSV should be read into a non-empty DataFrame."""
    csv_path = tmp_path / "sample.csv"
    pd.DataFrame({"a": [1, 2], "b": ["x", "y"]}).to_csv(csv_path, index=False)

    result = extract(csv_path)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert list(result.columns) == ["a", "b"]


def test_extract_missing_file_raises(tmp_path: Path) -> None:
    """A missing source file should raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        extract(tmp_path / "does_not_exist.csv")
