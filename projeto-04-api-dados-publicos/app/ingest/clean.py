"""Normalize REST Countries JSON into relational rows."""

from __future__ import annotations

from typing import Any


def _join_map(values: dict[str, Any] | None) -> str | None:
    if not values:
        return None
    if isinstance(values, dict):
        parts = []
        for key, val in values.items():
            if isinstance(val, dict):
                parts.append(str(val.get("name") or key))
            else:
                parts.append(str(val))
        return ", ".join(sorted(set(parts)))
    return str(values)


def clean_country(raw: dict[str, Any]) -> dict[str, Any] | None:
    cca2 = (raw.get("cca2") or "").strip().upper()
    name = raw.get("name") or {}
    common = (name.get("common") or "").strip()
    if not cca2 or not common:
        return None

    capital = raw.get("capital") or []
    capital_name = capital[0] if isinstance(capital, list) and capital else None
    latlng = raw.get("latlng") or [None, None]
    lat = latlng[0] if len(latlng) > 0 else None
    lon = latlng[1] if len(latlng) > 1 else None

    population = raw.get("population")
    area = raw.get("area")

    return {
        "cca2": cca2,
        "cca3": (raw.get("cca3") or None),
        "name_common": common,
        "name_official": name.get("official"),
        "region": raw.get("region"),
        "subregion": raw.get("subregion"),
        "capital": capital_name,
        "population": int(population) if population is not None else None,
        "area_km2": float(area) if area is not None else None,
        "currencies": _join_map(raw.get("currencies")),
        "languages": _join_map(raw.get("languages")),
        "lat": float(lat) if lat is not None else None,
        "lon": float(lon) if lon is not None else None,
    }


def clean_countries(raw_list: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_list:
        row = clean_country(item)
        if row is None:
            continue
        if row["cca2"] in seen:
            continue
        seen.add(row["cca2"])
        cleaned.append(row)
    return cleaned