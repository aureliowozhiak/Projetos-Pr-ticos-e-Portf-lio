"""Airflow DAG: COVID confirmed cases → transform → warehouse (DuckDB/BQ).

Retries and failure callbacks demonstrate operational practices expected in
production orchestration.
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

# Ensure project packages are importable inside the container
PROJECT_ROOT = Path("/opt/airflow/project")
if PROJECT_ROOT.exists() and str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


def _on_failure(context):  # noqa: ANN001
    ti = context.get("task_instance")
    logger.error(
        "task_failed dag=%s task=%s try=%s",
        context.get("dag").dag_id if context.get("dag") else None,
        ti.task_id if ti else None,
        ti.try_number if ti else None,
    )


default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "execution_timeout": timedelta(minutes=30),
    "on_failure_callback": _on_failure,
}


with DAG(
    dag_id="covid_confirmed_to_warehouse",
    description="Ingest JHU COVID confirmed cases and load local DuckDB (or BigQuery)",
    default_args=default_args,
    schedule_interval="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["portfolio", "covid", "duckdb", "bigquery"],
) as dag:

    def ingest_callable(**context):  # noqa: ANN003
        from src.pipeline import task_ingest

        path = task_ingest(**context)
        context["ti"].xcom_push(key="raw_path", value=path)
        return path

    def transform_load_callable(**context):  # noqa: ANN003
        from src.pipeline import task_transform_and_load

        return task_transform_and_load(**context)

    ingest = PythonOperator(
        task_id="ingest_covid_csv",
        python_callable=ingest_callable,
    )

    transform_load = PythonOperator(
        task_id="transform_and_load_warehouse",
        python_callable=transform_load_callable,
    )

    ingest >> transform_load