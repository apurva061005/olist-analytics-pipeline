"""
Loads raw Olist CSV files into the 'raw' schema of the warehouse, untouched.
This is Source #1 (batch/static data).

Before running:
1. Download the dataset from Kaggle: "Brazilian E-Commerce Public Dataset by Olist"
   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. Unzip all CSVs into ./data/raw/

Run:
    python ingestion/load_raw_olist.py
"""

import os
import pandas as pd
from sqlalchemy import create_engine

DB_URL = os.getenv("WAREHOUSE_URL", "postgresql://olist_user:olist_pass@localhost:5432/olist_warehouse")
RAW_DATA_DIR = os.getenv("RAW_DATA_DIR", "./data/raw")

# Map of CSV filename -> target raw table name
FILES_TO_TABLES = {
    "olist_customers_dataset.csv": "raw_customers",
    "olist_orders_dataset.csv": "raw_orders",
    "olist_order_items_dataset.csv": "raw_order_items",
    "olist_order_payments_dataset.csv": "raw_order_payments",
    "olist_order_reviews_dataset.csv": "raw_order_reviews",
    "olist_products_dataset.csv": "raw_products",
    "olist_sellers_dataset.csv": "raw_sellers",
    "olist_geolocation_dataset.csv": "raw_geolocation",
    "product_category_name_translation.csv": "raw_category_translation",
}


def load_all():
    engine = create_engine(DB_URL)

    with engine.begin() as conn:
        conn.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS raw;")

    for filename, table_name in FILES_TO_TABLES.items():
        filepath = os.path.join(RAW_DATA_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[SKIP] {filename} not found in {RAW_DATA_DIR} — download it first.")
            continue

        print(f"[LOADING] {filename} -> raw.{table_name}")
        df = pd.read_csv(filepath)
        df.to_sql(table_name, engine, schema="raw", if_exists="replace", index=False)
        print(f"[DONE] {len(df)} rows loaded into raw.{table_name}")


if __name__ == "__main__":
    load_all()
