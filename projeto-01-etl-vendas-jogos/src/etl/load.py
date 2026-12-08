"""Load transformed frames into PostgreSQL dimensional model."""

from __future__ import annotations

import logging

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src.db.connection import get_engine

logger = logging.getLogger(__name__)


def _upsert_dim(engine: Engine, table: str, key_col: str, name_col: str, values: list[str]) -> dict[str, int]:
    unique_values = sorted({v for v in values if v})
    with engine.begin() as conn:
        for value in unique_values:
            conn.execute(
                text(
                    f"""
                    INSERT INTO analytics.{table} ({name_col})
                    VALUES (:value)
                    ON CONFLICT ({name_col}) DO NOTHING
                    """
                ),
                {"value": value},
            )
        rows = conn.execute(text(f"SELECT {key_col}, {name_col} FROM analytics.{table}")).mappings()
        return {row[name_col]: row[key_col] for row in rows}


def _upsert_platform(engine: Engine, df: pd.DataFrame) -> dict[str, int]:
    platforms = (
        df[["platform_code", "platform_name"]]
        .drop_duplicates()
        .dropna(subset=["platform_code"])
    )
    with engine.begin() as conn:
        for _, row in platforms.iterrows():
            conn.execute(
                text(
                    """
                    INSERT INTO analytics.dim_platform (platform_code, platform_name)
                    VALUES (:code, :name)
                    ON CONFLICT (platform_code) DO UPDATE
                    SET platform_name = EXCLUDED.platform_name
                    """
                ),
                {"code": row["platform_code"], "name": row["platform_name"]},
            )
        rows = conn.execute(
            text("SELECT platform_id, platform_code FROM analytics.dim_platform")
        ).mappings()
        return {row["platform_code"]: row["platform_id"] for row in rows}


def _upsert_years(engine: Engine, years: list[object]) -> dict[int, int]:
    clean = sorted({int(y) for y in years if y is not None and not pd.isna(y)})
    with engine.begin() as conn:
        for year in clean:
            conn.execute(
                text(
                    """
                    INSERT INTO analytics.dim_year (year_id, year_label)
                    VALUES (:year_id, :label)
                    ON CONFLICT (year_id) DO NOTHING
                    """
                ),
                {"year_id": year, "label": str(year)},
            )
        rows = conn.execute(text("SELECT year_id FROM analytics.dim_year")).mappings()
        return {row["year_id"]: row["year_id"] for row in rows}


def _upsert_games(
    engine: Engine,
    df: pd.DataFrame,
    genre_map: dict[str, int],
) -> dict[tuple[str, int], int]:
    games = df[["game_name", "genre_name", "rank_id"]].drop_duplicates()
    with engine.begin() as conn:
        for _, row in games.iterrows():
            genre_id = genre_map[row["genre_name"]]
            conn.execute(
                text(
                    """
                    INSERT INTO analytics.dim_game (rank_id, game_name, genre_id)
                    VALUES (:rank_id, :game_name, :genre_id)
                    ON CONFLICT (game_name, genre_id) DO UPDATE
                    SET rank_id = COALESCE(EXCLUDED.rank_id, analytics.dim_game.rank_id)
                    """
                ),
                {
                    "rank_id": None if pd.isna(row["rank_id"]) else int(row["rank_id"]),
                    "game_name": row["game_name"],
                    "genre_id": genre_id,
                },
            )
        rows = conn.execute(
            text("SELECT game_id, game_name, genre_id FROM analytics.dim_game")
        ).mappings()
        return {(row["game_name"], row["genre_id"]): row["game_id"] for row in rows}


def load_to_postgres(df: pd.DataFrame, engine: Engine | None = None) -> int:
    engine = engine or get_engine()
    logger.info("load_start rows=%s", len(df))

    genre_map = _upsert_dim(engine, "dim_genre", "genre_id", "genre_name", df["genre_name"].tolist())
    publisher_map = _upsert_dim(
        engine, "dim_publisher", "publisher_id", "publisher_name", df["publisher_name"].tolist()
    )
    platform_map = _upsert_platform(engine, df)
    year_map = _upsert_years(engine, df["year_id"].tolist())
    game_map = _upsert_games(engine, df, genre_map)

    records = []
    for _, row in df.iterrows():
        genre_id = genre_map[row["genre_name"]]
        game_id = game_map[(row["game_name"], genre_id)]
        year_id = None if pd.isna(row["year_id"]) else int(row["year_id"])
        records.append(
            {
                "game_id": game_id,
                "platform_id": platform_map[row["platform_code"]],
                "publisher_id": publisher_map[row["publisher_name"]],
                "year_id": year_id if year_id in year_map else None,
                "na_sales": float(row["na_sales"]),
                "eu_sales": float(row["eu_sales"]),
                "jp_sales": float(row["jp_sales"]),
                "other_sales": float(row["other_sales"]),
                "global_sales": float(row["global_sales"]),
            }
        )

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE analytics.fact_sales RESTART IDENTITY"))
        if records:
            conn.execute(
                text(
                    """
                    INSERT INTO analytics.fact_sales (
                        game_id, platform_id, publisher_id, year_id,
                        na_sales, eu_sales, jp_sales, other_sales, global_sales
                    ) VALUES (
                        :game_id, :platform_id, :publisher_id, :year_id,
                        :na_sales, :eu_sales, :jp_sales, :other_sales, :global_sales
                    )
                    """
                ),
                records,
            )
        count = conn.execute(text("SELECT COUNT(*) FROM analytics.fact_sales")).scalar_one()

    logger.info("load_complete fact_rows=%s", count)
    return int(count)


# Alias
load = load_to_postgres
