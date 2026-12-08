"""Extract stage tests."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.etl.extract import ExtractError, extract_raw
from src.etl.sample_data import generate_sample


def test_extract_reads_csv(tmp_path: Path):
    csv_path = tmp_path / "vgsales.csv"
    generate_sample(n_rows=20).to_csv(csv_path, index=False)

    df = extract_raw(tmp_path)
    assert len(df) >= 20
    assert "Name" in df.columns


def test_extract_generates_sample_when_missing(tmp_path: Path):
    df = extract_raw(tmp_path)
    assert len(df) > 0
    assert (tmp_path / "vgsales.csv").exists()


def test_extract_rejects_bad_schema(tmp_path: Path):
    bad = tmp_path / "vgsales.csv"
    pd.DataFrame({"foo": [1]}).to_csv(bad, index=False)
    with pytest.raises(ExtractError):
        extract_raw(tmp_path)
