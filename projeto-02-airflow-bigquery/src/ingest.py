"""Ingest public COVID-19 time series (no auth) into raw landing zone."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from src.config import get_settings

logger = logging.getLogger(__name__)

# Johns Hopkins CSSE daily reports mirror (CSV, no auth)
JHU_CONFIRMED_URL = (
    "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/"
    "csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"
)


def _sample_frame() -> pd.DataFrame:
    """Deterministic offline sample when network is unavailable."""
    return pd.DataFrame(
        {
            "Province/State": [None, None, "Hubei", None],
            "Country/Region": ["Brazil", "US", "China", "Italy"],
            "Lat": [-14.2, 37.0, 30.9, 41.8],
            "Long": [-51.9, -95.0, 112.2, 12.5],
            "1/22/20": [0, 1, 444, 0],
            "1/23/20": [0, 1, 444, 0],
            "3/1/20": [2, 30, 66990, 1694],
            "3/15/20": [200, 3500, 67794, 24747],
            "4/1/20": [6836, 213144, 82361, 110574],
        }
    )


def download_confirmed_cases(raw_dir: Path | None = None, timeout: int = 30) -> Path:
    settings = get_settings()
    raw_dir = raw_dir or settings.raw_dir
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = raw_dir / "covid_confirmed_global.csv"

    try:
        logger.info("ingest_download_start url=%s", JHU_CONFIRMED_URL)
        resp = requests.get(JHU_CONFIRMED_URL, timeout=timeout)
        resp.raise_for_status()
        out.write_bytes(resp.content)
        logger.info("ingest_download_ok path=%s bytes=%s", out, out.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        logger.warning("ingest_download_failed using_sample error=%s", exc)
        _sample_frame().to_csv(out, index=False)

    meta = raw_dir / "ingest_meta.txt"
    meta.write_text(
        f"ingested_at={datetime.now(timezone.utc).isoformat()}\nsource={out.name}\n",
        encoding="utf-8",
    )
    return out


def load_raw(raw_path: Path | None = None) -> pd.DataFrame:
    settings = get_settings()
    path = raw_path or (settings.raw_dir / "covid_confirmed_global.csv")
    if not path.exists():
        path = download_confirmed_cases(settings.raw_dir)
    df = pd.read_csv(path)
    logger.info("ingest_load_raw rows=%s cols=%s", len(df), len(df.columns))
    return df