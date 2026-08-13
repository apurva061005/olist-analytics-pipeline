"""
QUICKSTART VERSION - no Docker, no Postgres, no Airflow.

This loads the Olist CSVs into a single local SQLite file (olist.db).
SQLite needs no installation or server - it's just a file on your computer,
which is why this is the easiest way to get something real working today.

Before running:
1. Download "Brazilian E-Commerce Public Dataset by Olist" from Kaggle
2. Unzip the CSVs into the ../data/raw/ folder

Run this from inside the quickstart/ folder:
    python build_database.py
"""

import os
import sqlite3
import pandas as pd

RAW_DATA_DIR = "../data/raw"
DB_FILE = "olist.db"

FILES_TO_TABLES = {
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}


def main():
    conn = sqlite3.connect(DB_FILE)

    for filename, table_name in FILES_TO_TABLES.items():
        filepath = os.path.join(RAW_DATA_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[SKIP] {filename} not found — did you unzip the CSVs into data/raw/?")
            continue

        print(f"[LOADING] {filename} -> table '{table_name}'")
        df = pd.read_csv(filepath)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"[DONE] {len(df)} rows loaded")

    conn.close()
    print(f"\nAll done! Your data is now in {DB_FILE} — you can open it with")
    print("DB Browser for SQLite (free, no install headaches) or query it in Python.")


if __name__ == "__main__":
    main()
