# Databricks Community Edition path (optional)

The local Docker/PySpark pipeline mirrors a Databricks medallion design. To run on Databricks Community Edition:

1. Create a cluster (runtime with Delta enabled — default on Databricks).
2. Upload `data/sample/orders.csv` to DBFS (e.g. `/FileStore/tables/orders.csv`).
3. Create a notebook and adapt paths:

```python
bronze_path = "/user/hive/warehouse/bronze_orders"
silver_path = "/user/hive/warehouse/silver_orders"
gold_daily = "/user/hive/warehouse/gold_daily_sales"

raw = spark.read.option("header", True).option("inferSchema", True).csv("/FileStore/tables/orders.csv")
(
  raw.withColumn("ingest_ts", current_timestamp())
    .write.format("delta").mode("overwrite").save(bronze_path)
)
```

4. Reuse the Silver cleaning rules and Gold aggregations from `src/silver.py` and `src/gold.py`.
5. Create SQL views on top of the Gold Delta tables for dashboards.

Community Edition limits (cluster uptime, DBFS size) apply; the Docker local path remains the reproducible portfolio demo.
