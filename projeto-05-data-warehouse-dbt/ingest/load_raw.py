"""Load synthetic ecommerce raw tables into DuckDB for dbt sources."""

from __future__ import annotations

import os
from pathlib import Path

import duckdb
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def build_customers() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"customer_id": 1, "customer_name": "Ana Silva", "country": "BR", "signup_date": "2023-01-10"},
            {"customer_id": 2, "customer_name": "Bob Lee", "country": "US", "signup_date": "2023-02-05"},
            {"customer_id": 3, "customer_name": "Carla Dias", "country": "BR", "signup_date": "2023-03-12"},
            {"customer_id": 4, "customer_name": "Diego Ruiz", "country": "AR", "signup_date": "2023-04-01"},
            {"customer_id": 5, "customer_name": "Eva Costa", "country": "BR", "signup_date": "2023-05-20"},
        ]
    )


def build_products() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"product_id": 101, "product_name": "Notebook", "category": "electronics", "unit_price": 3500.0},
            {"product_id": 102, "product_name": "Headphones", "category": "electronics", "unit_price": 250.0},
            {"product_id": 103, "product_name": "Sneakers", "category": "fashion", "unit_price": 400.0},
            {"product_id": 104, "product_name": "Coffee Maker", "category": "home", "unit_price": 320.0},
            {"product_id": 105, "product_name": "Yoga Mat", "category": "sports", "unit_price": 90.0},
        ]
    )


def build_orders() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"order_id": 1001, "customer_id": 1, "order_date": "2024-01-05", "status": "completed"},
            {"order_id": 1002, "customer_id": 2, "order_date": "2024-01-08", "status": "completed"},
            {"order_id": 1003, "customer_id": 1, "order_date": "2024-02-01", "status": "completed"},
            {"order_id": 1004, "customer_id": 3, "order_date": "2024-02-11", "status": "cancelled"},
            {"order_id": 1005, "customer_id": 4, "order_date": "2024-03-03", "status": "completed"},
            {"order_id": 1006, "customer_id": 5, "order_date": "2024-03-15", "status": "completed"},
            {"order_id": 1007, "customer_id": 2, "order_date": "2024-03-20", "status": "completed"},
            {"order_id": 1008, "customer_id": 3, "order_date": "2024-04-02", "status": "completed"},
        ]
    )


def build_order_items() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"order_item_id": 1, "order_id": 1001, "product_id": 101, "quantity": 1, "unit_price": 3500.0},
            {"order_item_id": 2, "order_id": 1001, "product_id": 102, "quantity": 2, "unit_price": 250.0},
            {"order_item_id": 3, "order_id": 1002, "product_id": 103, "quantity": 1, "unit_price": 400.0},
            {"order_item_id": 4, "order_id": 1003, "product_id": 104, "quantity": 1, "unit_price": 320.0},
            {"order_item_id": 5, "order_id": 1004, "product_id": 105, "quantity": 3, "unit_price": 90.0},
            {"order_item_id": 6, "order_id": 1005, "product_id": 102, "quantity": 1, "unit_price": 250.0},
            {"order_item_id": 7, "order_id": 1006, "product_id": 103, "quantity": 2, "unit_price": 400.0},
            {"order_item_id": 8, "order_id": 1007, "product_id": 101, "quantity": 1, "unit_price": 3400.0},
            {"order_item_id": 9, "order_id": 1008, "product_id": 105, "quantity": 1, "unit_price": 90.0},
            {"order_item_id": 10, "order_id": 1008, "product_id": 104, "quantity": 1, "unit_price": 320.0},
        ]
    )


def main() -> None:
    db_path = Path(os.getenv("DUCKDB_PATH", str(ROOT / "data" / "warehouse.duckdb")))
    if not db_path.is_absolute():
        db_path = ROOT / db_path
    db_path.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(db_path))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    frames = {
        "customers": build_customers(),
        "products": build_products(),
        "orders": build_orders(),
        "order_items": build_order_items(),
    }
    for name, frame in frames.items():
        con.register("_tmp", frame)
        con.execute(f"CREATE OR REPLACE TABLE raw.{name} AS SELECT * FROM _tmp")
        con.unregister("_tmp")
        print(f"loaded raw.{name} rows={len(frame)}")
    con.close()
    print(f"duckdb_ready path={db_path}")


if __name__ == "__main__":
    main()