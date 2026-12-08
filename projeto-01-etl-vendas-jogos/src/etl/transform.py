"""Clean and standardize video game sales data into a flat analytics grain."""

from __future__ import annotations

import logging
import re

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

PLATFORM_NAMES = {
    "PS4": "PlayStation 4",
    "PS3": "PlayStation 3",
    "PS2": "PlayStation 2",
    "PS": "PlayStation",
    "PSP": "PlayStation Portable",
    "PSV": "PlayStation Vita",
    "X360": "Xbox 360",
    "XB": "Xbox",
    "XONE": "Xbox One",
    "WII": "Nintendo Wii",
    "WIIU": "Wii U",
    "DS": "Nintendo DS",
    "3DS": "Nintendo 3DS",
    "NS": "Nintendo Switch",
    "NES": "Nintendo Entertainment System",
    "SNES": "Super Nintendo",
    "N64": "Nintendo 64",
    "GC": "GameCube",
    "GB": "Game Boy",
    "GBA": "Game Boy Advance",
    "PC": "Personal Computer",
    "2600": "Atari 2600",
    "GEN": "Sega Genesis",
    "DC": "Dreamcast",
}

COLUMN_MAP = {
    "Rank": "rank_id",
    "Name": "game_name",
    "Platform": "platform_code",
    "Year": "year_id",
    "Genre": "genre_name",
    "Publisher": "publisher_name",
    "NA_Sales": "na_sales",
    "EU_Sales": "eu_sales",
    "JP_Sales": "jp_sales",
    "Other_Sales": "other_sales",
    "Global_Sales": "global_sales",
}


def _clean_text(value: object) -> str | None:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    text = str(value).strip()
    text = re.sub(r"\s+", " ", text)
    if text.upper() in {"N/A", "NA", "NULL", "NONE", ""}:
        return None
    return text


def transform(df: pd.DataFrame) -> pd.DataFrame:
    working = df.copy()
    before = len(working)

    working = working.drop_duplicates()
    working = working.rename(columns=COLUMN_MAP)

    working["game_name"] = working["game_name"].map(_clean_text)
    working["platform_code"] = working["platform_code"].map(
        lambda v: (_clean_text(v) or "").upper() or None
    )
    working["genre_name"] = working["genre_name"].map(_clean_text)
    working["publisher_name"] = working["publisher_name"].map(_clean_text)

    working["year_id"] = pd.to_numeric(working["year_id"], errors="coerce")
    working.loc[
        (working["year_id"] < 1980) | (working["year_id"] > 2030),
        "year_id",
    ] = np.nan

    sales_cols = ["na_sales", "eu_sales", "jp_sales", "other_sales", "global_sales"]
    for col in sales_cols:
        working[col] = pd.to_numeric(working[col], errors="coerce").fillna(0.0).clip(lower=0)
        working[col] = working[col].round(2)

    regional = working[["na_sales", "eu_sales", "jp_sales", "other_sales"]].sum(axis=1).round(2)
    mismatch = (working["global_sales"] - regional).abs() > 0.05
    working.loc[mismatch, "global_sales"] = regional[mismatch]

    working["platform_name"] = working["platform_code"].map(
        lambda c: PLATFORM_NAMES.get(c, c.title() if c else "Unknown")
    )
    working["publisher_name"] = working["publisher_name"].fillna("Unknown")
    working["genre_name"] = working["genre_name"].fillna("Unknown")

    working = working.dropna(subset=["game_name", "platform_code"])
    working["rank_id"] = pd.to_numeric(working["rank_id"], errors="coerce").astype("Int64")
    working["year_id"] = working["year_id"].astype("Int64")

    working = (
        working.groupby(
            [
                "game_name",
                "platform_code",
                "platform_name",
                "publisher_name",
                "genre_name",
                "year_id",
            ],
            dropna=False,
            as_index=False,
        )
        .agg(
            {
                "rank_id": "min",
                "na_sales": "sum",
                "eu_sales": "sum",
                "jp_sales": "sum",
                "other_sales": "sum",
                "global_sales": "sum",
            }
        )
    )

    logger.info(
        "transform_complete before=%s after=%s dropped=%s",
        before,
        len(working),
        before - len(working),
    )
    return working
