from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def load_countries(engine: Engine, rows: list[dict]) -> int:
    if not rows:
        return 0

    with engine.begin() as conn:
        run = conn.execute(
            text(
                """
                INSERT INTO public_data.ingest_runs (source, status, rows_loaded, message)
                VALUES ('restcountries', 'running', 0, 'started')
                RETURNING run_id
                """
            )
        ).scalar_one()

        for row in rows:
            conn.execute(
                text(
                    """
                    INSERT INTO public_data.countries (
                        cca2, cca3, name_common, name_official, region, subregion,
                        capital, population, area_km2, currencies, languages, lat, lon, ingested_at
                    ) VALUES (
                        :cca2, :cca3, :name_common, :name_official, :region, :subregion,
                        :capital, :population, :area_km2, :currencies, :languages, :lat, :lon, :ingested_at
                    )
                    ON CONFLICT (cca2) DO UPDATE SET
                        cca3 = EXCLUDED.cca3,
                        name_common = EXCLUDED.name_common,
                        name_official = EXCLUDED.name_official,
                        region = EXCLUDED.region,
                        subregion = EXCLUDED.subregion,
                        capital = EXCLUDED.capital,
                        population = EXCLUDED.population,
                        area_km2 = EXCLUDED.area_km2,
                        currencies = EXCLUDED.currencies,
                        languages = EXCLUDED.languages,
                        lat = EXCLUDED.lat,
                        lon = EXCLUDED.lon,
                        ingested_at = EXCLUDED.ingested_at
                    """
                ),
                {**row, "ingested_at": datetime.now(timezone.utc)},
            )

        conn.execute(
            text(
                """
                UPDATE public_data.ingest_runs
                SET status = 'success', rows_loaded = :n, finished_at = NOW(), message = 'ok'
                WHERE run_id = :run_id
                """
            ),
            {"n": len(rows), "run_id": run},
        )

    logger.info("load_complete rows=%s", len(rows))
    return len(rows)