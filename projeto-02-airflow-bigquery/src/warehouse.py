"""Warehouse sink: DuckDB local demo (default) or optional BigQuery."""

from __future__ import annotations

import logging
from typing import Protocol

import pandas as pd

from src.config import Settings, get_settings

logger = logging.getLogger(__name__)


class Warehouse(Protocol):
    def write_table(self, df: pd.DataFrame, table_name: str) -> int: ...

    def query(self, sql: str) -> pd.DataFrame: ...


class DuckDBWarehouse:
    def __init__(self, db_path) -> None:
        import duckdb

        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.con = duckdb.connect(str(self.db_path))
        self.con.execute("CREATE SCHEMA IF NOT EXISTS analytics")

    def write_table(self, df: pd.DataFrame, table_name: str) -> int:
        fq = f"analytics.{table_name}"
        self.con.register("_tmp_df", df)
        self.con.execute(f"CREATE OR REPLACE TABLE {fq} AS SELECT * FROM _tmp_df")
        self.con.unregister("_tmp_df")
        count = self.con.execute(f"SELECT COUNT(*) FROM {fq}").fetchone()[0]
        logger.info("duckdb_write table=%s rows=%s path=%s", fq, count, self.db_path)
        return int(count)

    def query(self, sql: str) -> pd.DataFrame:
        return self.con.execute(sql).df()

    def close(self) -> None:
        self.con.close()


class BigQueryWarehouse:
    """Optional GCP sink. Requires ADC credentials and a real project."""

    def __init__(self, project_id: str, dataset: str, location: str) -> None:
        from google.cloud import bigquery

        self.client = bigquery.Client(project=project_id, location=location)
        self.dataset = dataset
        self.project_id = project_id
        ds_ref = bigquery.Dataset(f"{project_id}.{dataset}")
        ds_ref.location = location
        self.client.create_dataset(ds_ref, exists_ok=True)

    def write_table(self, df: pd.DataFrame, table_name: str) -> int:
        from google.cloud import bigquery

        table_id = f"{self.project_id}.{self.dataset}.{table_name}"
        job = self.client.load_table_from_dataframe(
            df,
            table_id,
            job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"),
        )
        job.result()
        logger.info("bigquery_write table=%s rows=%s", table_id, len(df))
        return len(df)

    def query(self, sql: str) -> pd.DataFrame:
        return self.client.query(sql).to_dataframe()


def get_warehouse(settings: Settings | None = None) -> Warehouse:
    settings = settings or get_settings()
    if settings.use_bigquery:
        logger.info("warehouse_mode=bigquery project=%s", settings.bq_project_id)
        return BigQueryWarehouse(settings.bq_project_id, settings.bq_dataset, settings.bq_location)
    logger.info("warehouse_mode=local duckdb=%s", settings.duckdb_path)
    return DuckDBWarehouse(settings.duckdb_path)