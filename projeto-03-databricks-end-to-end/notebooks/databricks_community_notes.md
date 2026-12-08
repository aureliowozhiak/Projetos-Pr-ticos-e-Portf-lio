# Databricks Community Edition (optional path)

This project is designed to run **locally via Docker + Spark + Delta**. To mirror the same medallion flow on Databricks Community Edition:

1. Create a cluster with Runtime that includes Delta Lake (DBR 13+).
2. Upload `data/landing/orders_batch_001.csv` (or generate via `src/sample_orders.py`).
3. Port the logic from `src/bronze`, `src/silver`, `src/gold` into notebooks:
   - Bronze: `spark.read.csv` → `write.format("delta")`
   - Silver: cleansing + `DeltaTable.merge`
   - Gold: aggregations to Delta tables
4. Replace local paths with `/FileStore/tables/...` or Unity Catalog volumes when available.

Community Edition constraints: limited cluster uptime, no jobs orchestration SLA — use it for learning, keep Docker as the reproducible portfolio demo.