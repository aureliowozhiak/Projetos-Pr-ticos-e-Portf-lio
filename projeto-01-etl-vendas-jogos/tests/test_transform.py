"""Unit tests for transform and validation logic."""

from __future__ import annotations

import pandas as pd
import pytest

from src.etl.transform import transform
from src.etl.validate import ValidationError, validate_raw


def _sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Rank": 1,
                "Name": "  Wii Sports ",
                "Platform": "wii",
                "Year": 2006,
                "Genre": "Sports",
                "Publisher": "Nintendo",
                "NA_Sales": 41.49,
                "EU_Sales": 29.02,
                "JP_Sales": 3.77,
                "Other_Sales": 8.46,
                "Global_Sales": 82.74,
            },
            {
                "Rank": 2,
                "Name": "Wii Sports",
                "Platform": "Wii",
                "Year": 2006,
                "Genre": "Sports",
                "Publisher": "Nintendo",
                "NA_Sales": 41.49,
                "EU_Sales": 29.02,
                "JP_Sales": 3.77,
                "Other_Sales": 8.46,
                "Global_Sales": 82.74,
            },
            {
                "Rank": 3,
                "Name": "Broken Sales",
                "Platform": "PS3",
                "Year": 2010,
                "Genre": "Action",
                "Publisher": "Unknown Co",
                "NA_Sales": 1.0,
                "EU_Sales": 1.0,
                "JP_Sales": 0.0,
                "Other_Sales": 0.0,
                "Global_Sales": 9.0,
            },
            {
                "Rank": 4,
                "Name": "Old Game",
                "Platform": "NES",
                "Year": 1800,
                "Genre": "Platform",
                "Publisher": "Nintendo",
                "NA_Sales": -1.0,
                "EU_Sales": 0.5,
                "JP_Sales": 0.5,
                "Other_Sales": 0.0,
                "Global_Sales": 1.0,
            },
        ]
    )


def test_validate_accepts_rows_with_soft_issues():
    report = validate_raw(_sample_frame())
    assert report.row_count == 4
    assert report.is_acceptable
    assert report.negative_sales_rows == 1
    assert report.invalid_year_rows == 1


def test_validate_rejects_null_name():
    df = _sample_frame()
    df.loc[0, "Name"] = None
    with pytest.raises(ValidationError):
        validate_raw(df)


def test_transform_deduplicates_and_standardizes():
    clean = transform(_sample_frame())

    assert len(clean) == 3
    assert set(clean["platform_code"]) == {"WII", "PS3", "NES"}

    broken = clean.loc[clean["game_name"] == "Broken Sales"].iloc[0]
    assert broken["global_sales"] == pytest.approx(2.0)

    old = clean.loc[clean["game_name"] == "Old Game"].iloc[0]
    assert pd.isna(old["year_id"])
    assert old["na_sales"] == 0.0


def test_platform_name_mapping():
    clean = transform(_sample_frame())
    wii = clean.loc[clean["platform_code"] == "WII"].iloc[0]
    assert wii["platform_name"] == "Nintendo Wii"
