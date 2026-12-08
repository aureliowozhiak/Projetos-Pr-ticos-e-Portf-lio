"""Bronze: land raw files as Delta with ingestion metadata (append / overwrite demo)."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def ingest_bronze(spark: SparkSession, landing_path: Path, bronze_path: Path) -> DataFrame:
    landing_path = Path(landing_path)
    files = sorted(landing_path.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No CSV files in landing zone: {landing_path}")

    logger.info("bronze_read files=%s", [str(f.name) for f in files])
    df = (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv([str(f) for f in files])
        .withColumn("_ingested_at", F.lit(datetime.now(timezone.utc).isoformat()))
        .withColumn("_source_file", F.input_file_name())
    )

    (
        df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .save(str(bronze_path))
    )
    count = spark.read.format("delta").load(str(bronze_path)).count()
    logger.info("bronze_written path=%s rows=%s", bronze_path, count)
    return spark.read.format("delta").load(str(bronze_path))