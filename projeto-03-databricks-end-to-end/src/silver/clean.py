"""Silver: typed, deduplicated, quality-filtered orders (incremental-capable merge)."""

from __future__ import annotations

import logging
from pathlib import Path

from delta.tables import DeltaTable
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

logger = logging.getLogger(__name__)


def _cleanse(bronze: DataFrame) -> DataFrame:
    df = (
        bronze.withColumn("order_id", F.col("order_id").cast("string"))
        .withColumn("customer_id", F.trim(F.col("customer_id").cast("string")))
        .withColumn("order_ts", F.to_timestamp("order_ts"))
        .withColumn("category", F.lower(F.col("category").cast("string")))
        .withColumn("channel", F.lower(F.col("channel").cast("string")))
        .withColumn("status", F.upper(F.col("status").cast("string")))
        .withColumn("amount", F.col("amount").cast("double"))
        .withColumn("quantity", F.col("quantity").cast("int"))
    )

    df = df.filter(
        F.col("order_id").isNotNull()
        & (F.length("customer_id") > 0)
        & F.col("order_ts").isNotNull()
        & (F.col("amount") >= 0)
        & F.col("status").isin("CREATED", "PAID", "SHIPPED", "CANCELLED", "REFUNDED")
    )

    window = Window.partitionBy("order_id").orderBy(F.col("order_ts").desc(), F.col("_ingested_at").desc())
    df = df.withColumn("_rn", F.row_number().over(window)).filter(F.col("_rn") == 1).drop("_rn")
    return df.select(
        "order_id",
        "customer_id",
        "order_ts",
        "category",
        "channel",
        "status",
        "amount",
        "quantity",
        "_ingested_at",
        "_source_file",
    )


def build_silver(spark: SparkSession, bronze_path: Path, silver_path: Path) -> DataFrame:
    bronze = spark.read.format("delta").load(str(bronze_path))
    cleansed = _cleanse(bronze)
    silver_path = Path(silver_path)

    if DeltaTable.isDeltaTable(spark, str(silver_path)):
        target = DeltaTable.forPath(spark, str(silver_path))
        (
            target.alias("t")
            .merge(cleansed.alias("s"), "t.order_id = s.order_id")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute()
        )
        logger.info("silver_merge_complete path=%s", silver_path)
    else:
        (
            cleansed.write.format("delta")
            .mode("overwrite")
            .option("overwriteSchema", "true")
            .save(str(silver_path))
        )
        logger.info("silver_created path=%s", silver_path)

    out = spark.read.format("delta").load(str(silver_path))
    logger.info("silver_rows=%s", out.count())
    return out