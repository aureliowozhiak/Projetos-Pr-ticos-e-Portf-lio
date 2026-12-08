"""Orchestratable pipeline steps shared by Airflow DAG and local runner."""

from __future__ import annotations

import logging
from typing import Any

from src.config import get_settings
from src.ingest import download_confirmed_cases, load_raw
from src.logging_setup import setup_logging
from src.transform import build_country_daily, build_country_summary, melt_confirmed
from src.warehouse import get_warehouse

logger = logging.getLogger(__name__)


def task_ingest(**_: Any) -> str:
    path = download_confirmed_cases()
    return str(path)


def task_transform_and_load(**_: Any) -> dict[str, int]:
    import os

    settings = get_settings()
    setup_logging(settings.log_level)
    raw = load_raw()
    tidy = melt_confirmed(raw)

    # Keep Airflow/Docker demos lightweight (full dataset still works via scripts/run_local_pipeline.py)
    demo_limit = int(os.getenv("DEMO_ROW_LIMIT", "0"))
    if demo_limit > 0 and len(tidy) > demo_limit:
        tidy = (
            tidy.sort_values("report_date", ascending=False)
            .groupby("country", as_index=False)
            .head(max(demo_limit // max(tidy["country"].nunique(), 1), 30))
            .reset_index(drop=True)
        )
        logger.info("demo_row_limit applied rows=%s limit=%s", len(tidy), demo_limit)

    daily = build_country_daily(tidy)
    summary = build_country_summary(daily)

    wh = get_warehouse(settings)
    counts = {
        "covid_confirmed_tidy": wh.write_table(tidy, "covid_confirmed_tidy"),
        "covid_country_daily": wh.write_table(daily, "covid_country_daily"),
        "covid_country_summary": wh.write_table(summary, "covid_country_summary"),
    }
    if hasattr(wh, "close"):
        wh.close()
    logger.info("pipeline_load_complete counts=%s", counts)
    return counts


def run_local() -> dict[str, int]:
    settings = get_settings()
    setup_logging(settings.log_level)
    task_ingest()
    return task_transform_and_load()


if __name__ == "__main__":
    print(run_local())