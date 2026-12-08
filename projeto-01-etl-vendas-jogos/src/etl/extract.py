"""Extract stage: ensure raw CSV exists and load it."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from src.config import settings
from src.etl.sample_data import ensure_sample_dataset

logger = logging.getLogger(__name__)

EXPECTED_COLUMNS = [
    "Rank",
    "Name",
    "Platform",
    "Year",
    "Genre",
    "Publisher",
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales",
    "Global_Sales",
]


class ExtractError(Exception):
    """Raised when raw data cannot be located or parsed."""


def resolve_raw_file(raw_dir: Path | None = None) -> Path:
    raw_dir = raw_dir or settings.raw_dir
    preferred = raw_dir / "vgsales.csv"
    if preferred.exists() and preferred.stat().st_size > 0:
        return preferred

    csv_files = sorted(p for p in raw_dir.glob("*.csv") if p.stat().st_size > 0)
    if csv_files:
        return csv_files[0]

    logger.info("no_raw_csv_found generating_sample path=%s", preferred)
    return ensure_sample_dataset(preferred)


def extract_raw(raw_dir: Path | None = None) -> pd.DataFrame:
    path = resolve_raw_file(raw_dir)
    logger.info("extract_start path=%s", path)

    try:
        df = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001
        raise ExtractError(f"Failed to read CSV {path}: {exc}") from exc

    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ExtractError(f"Raw CSV missing required columns: {missing}")

    logger.info("extract_complete rows=%s cols=%s", len(df), len(df.columns))
    return df[EXPECTED_COLUMNS].copy()


# Alias used by tests / older entrypoints
extract = extract_raw
