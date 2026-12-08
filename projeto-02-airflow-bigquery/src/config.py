"""Runtime configuration for local DuckDB or optional BigQuery mode."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    pipeline_mode: str
    duckdb_path: Path
    bq_project_id: str
    bq_dataset: str
    bq_location: str
    raw_dir: Path
    log_level: str

    @property
    def use_bigquery(self) -> bool:
        return self.pipeline_mode.lower() == "bigquery" and bool(self.bq_project_id)


def get_settings() -> Settings:
    raw_dir = Path(os.getenv("RAW_DIR", "./data/raw"))
    duckdb_path = Path(os.getenv("DUCKDB_PATH", "./data/warehouse/local_warehouse.duckdb"))
    if not raw_dir.is_absolute():
        raw_dir = PROJECT_ROOT / raw_dir
    if not duckdb_path.is_absolute():
        duckdb_path = PROJECT_ROOT / duckdb_path

    return Settings(
        pipeline_mode=os.getenv("PIPELINE_MODE", "local"),
        duckdb_path=duckdb_path,
        bq_project_id=os.getenv("BQ_PROJECT_ID", "").strip(),
        bq_dataset=os.getenv("BQ_DATASET", "portfolio_demo"),
        bq_location=os.getenv("BQ_LOCATION", "US"),
        raw_dir=raw_dir,
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
