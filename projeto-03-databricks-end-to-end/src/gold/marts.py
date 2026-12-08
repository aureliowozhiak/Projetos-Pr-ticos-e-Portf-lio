"""Gold: business aggregates for analytics / BI."""

from __future__ import annotations

import logging
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def build_gold(
    spark: SparkSession,
    silver_path: Path,
    gold_daily_path: Path,
    gold_customer_path: Path,
) -> dict[str, int]:
    silver = spark.read.format("delta").load(str(silver_path))
    revenue = silver.filter(F.col("status").isin("PAID", "SHIPPED"))

    daily = (
        revenue.withColumn("order_date", F.to_date("order_ts"))
        .groupBy("order_date", "category", "channel")
        .agg(
            F.countDistinct("order_id").alias("orders"),
            F.sum("amount").alias("revenue"),
            F.sum("quantity").alias("units"),
        )
        .orderBy("order_date")
    )

    customer = (
        revenue.groupBy("customer_id")
        .agg(
            F.countDistinct("order_id").alias("orders"),
            F.sum("amount").alias("lifetime_revenue"),
            F.min("order_ts").alias("first_order_ts"),
            F.max("order_ts").alias("last_order_ts"),
        )
        .orderBy(F.col("lifetime_revenue").desc())
    )

    daily.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
        str(gold_daily_path)
    )
    customer.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(
        str(gold_customer_path)
    )

    counts = {
        "daily_sales": daily.count(),
        "customer_metrics": customer.count(),
    }
    logger.info("gold_written %s", counts)
    return counts