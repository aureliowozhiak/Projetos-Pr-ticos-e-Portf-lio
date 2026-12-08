"""End-to-end medallion pipeline: landing → bronze → silver → gold."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.bronze import ingest_bronze
from src.config import get_settings
from src.gold import build_gold
from src.sample_orders import write_landing_csv
from src.silver import build_silver
from src.spark_session import build_spark

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)


def run() -> dict:
    settings = get_settings()
    settings.landing_path.mkdir(parents=True, exist_ok=True)
    settings.delta_root.mkdir(parents=True, exist_ok=True)

    if not any(settings.landing_path.glob("*.csv")):
        path = write_landing_csv(settings.landing_path)
        logger.info("landing_sample_created path=%s", path)

    spark = build_spark()
    try:
        ingest_bronze(spark, settings.landing_path, settings.bronze_path)
        build_silver(spark, settings.bronze_path, settings.silver_path)
        gold_counts = build_gold(
            spark,
            settings.silver_path,
            settings.gold_daily_path,
            settings.gold_customer_path,
        )

        # SQL analytics layer on gold
        spark.read.format("delta").load(str(settings.gold_daily_path)).createOrReplaceTempView(
            "daily_sales"
        )
        top = spark.sql(
            """
            SELECT category, ROUND(SUM(revenue), 2) AS revenue, SUM(orders) AS orders
            FROM daily_sales
            GROUP BY category
            ORDER BY revenue DESC
            """
        )
        logger.info("analytics_preview")
        top.show(truncate=False)

        summary = {
            "bronze": spark.read.format("delta").load(str(settings.bronze_path)).count(),
            "silver": spark.read.format("delta").load(str(settings.silver_path)).count(),
            **gold_counts,
        }
        logger.info("pipeline_complete %s", summary)
        print(summary)
        return summary
    finally:
        spark.stop()


if __name__ == "__main__":
    run()