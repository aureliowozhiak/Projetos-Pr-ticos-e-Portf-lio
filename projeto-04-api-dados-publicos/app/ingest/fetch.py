"""Fetch countries from public JSON sources (no auth). Offline sample fallback."""

from __future__ import annotations

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

# Stable public mirrors (no API key). Primary is a maintained GitHub dataset.
PRIMARY_URL = (
    "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
)
REST_COUNTRIES_URL = "https://restcountries.com/v3.1/region/{region}"


def sample_countries() -> list[dict[str, Any]]:
    return [
        {
            "cca2": "BR",
            "cca3": "BRA",
            "name": {"common": "Brazil", "official": "Federative Republic of Brazil"},
            "region": "Americas",
            "subregion": "South America",
            "capital": ["Brasília"],
            "population": 212559417,
            "area": 8515767.0,
            "currencies": {"BRL": {"name": "Brazilian real"}},
            "languages": {"por": "Portuguese"},
            "latlng": [-10.0, -55.0],
        },
        {
            "cca2": "US",
            "cca3": "USA",
            "name": {"common": "United States", "official": "United States of America"},
            "region": "Americas",
            "subregion": "North America",
            "capital": ["Washington, D.C."],
            "population": 329605000,
            "area": 9372610.0,
            "currencies": {"USD": {"name": "United States dollar"}},
            "languages": {"eng": "English"},
            "latlng": [38.0, -97.0],
        },
        {
            "cca2": "AR",
            "cca3": "ARG",
            "name": {"common": "Argentina", "official": "Argentine Republic"},
            "region": "Americas",
            "subregion": "South America",
            "capital": ["Buenos Aires"],
            "population": 45376763,
            "area": 2780400.0,
            "currencies": {"ARS": {"name": "Argentine peso"}},
            "languages": {"spa": "Spanish"},
            "latlng": [-34.0, -64.0],
        },
    ]


def _normalize_mledoze(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Map mledoze/countries schema toward REST-Countries-like keys used by clean.py."""
    out: list[dict[str, Any]] = []
    for row in rows:
        name = row.get("name") or {}
        out.append(
            {
                "cca2": row.get("cca2"),
                "cca3": row.get("cca3"),
                "name": {
                    "common": name.get("common"),
                    "official": name.get("official"),
                },
                "region": row.get("region"),
                "subregion": row.get("subregion"),
                "capital": row.get("capital") or [],
                "population": row.get("population"),
                "area": row.get("area"),
                "currencies": row.get("currencies") or {},
                "languages": row.get("languages") or {},
                "latlng": row.get("latlng") or [None, None],
            }
        )
    return out


def _filter_region(rows: list[dict[str, Any]], region: str) -> list[dict[str, Any]]:
    target = region.strip().lower()
    if not target or target in {"all", "world"}:
        return rows
    filtered = [r for r in rows if str(r.get("region", "")).lower() == target]
    return filtered or rows


def fetch_countries(region: str = "americas", timeout: float = 30.0) -> list[dict[str, Any]]:
    try:
        logger.info("fetch_start url=%s", PRIMARY_URL)
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(PRIMARY_URL)
            resp.raise_for_status()
            data = resp.json()
        if not isinstance(data, list) or not data:
            raise ValueError("Unexpected countries payload from primary source")
        normalized = _normalize_mledoze(data)
        filtered = _filter_region(normalized, region)
        logger.info("fetch_ok source=mledoze rows=%s region=%s", len(filtered), region)
        return filtered
    except Exception as primary_exc:  # noqa: BLE001
        logger.warning("primary_fetch_failed trying_restcountries error=%s", primary_exc)

    url = REST_COUNTRIES_URL.format(region=region)
    try:
        logger.info("fetch_start url=%s", url)
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        if not isinstance(data, list) or not data:
            raise ValueError("Unexpected REST Countries payload")
        logger.info("fetch_ok source=restcountries rows=%s", len(data))
        return data
    except Exception as exc:  # noqa: BLE001
        logger.warning("fetch_failed using_sample error=%s", exc)
        return sample_countries()