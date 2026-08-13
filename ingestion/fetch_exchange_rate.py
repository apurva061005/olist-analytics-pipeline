"""
Pulls daily BRL -> USD exchange rate from a free live API.
This is Source #2 (live/API data) — it's what lets you say the pipeline
ingests from multiple sources, and gives your fact table a USD price column
for a "global view" business question.

Uses frankfurter.app (free, no API key required, backed by ECB reference rates).

Run:
    python ingestion/fetch_exchange_rate.py
"""

import os
import requests
import pandas as pd
from datetime import date
from sqlalchemy import create_engine

DB_URL = os.getenv("WAREHOUSE_URL", "postgresql://olist_user:olist_pass@localhost:5432/olist_warehouse")
API_URL = "https://api.frankfurter.app/latest"


def fetch_rate():
    resp = requests.get(API_URL, params={"from": "BRL", "to": "USD"})
    resp.raise_for_status()
    data = resp.json()
    rate = data["rates"]["USD"]
    return {"date": data.get("date", date.today().isoformat()), "base": "BRL", "target": "USD", "rate": rate}


def store_rate(record):
    engine = create_engine(DB_URL)
    df = pd.DataFrame([record])
    with engine.begin() as conn:
        conn.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS raw;")
    df.to_sql("raw_exchange_rates", engine, schema="raw", if_exists="append", index=False)
    print(f"[DONE] Stored rate: 1 BRL = {record['rate']} USD on {record['date']}")


if __name__ == "__main__":
    record = fetch_rate()
    store_rate(record)
