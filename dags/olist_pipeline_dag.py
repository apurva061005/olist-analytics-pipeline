"""
Orchestrates the full pipeline:
  1. Load raw Olist CSVs into warehouse (raw schema)
  2. Fetch live BRL->USD exchange rate
  3. Run dbt to build staging + mart models
  4. Run dbt tests to validate data quality

This DAG intentionally keeps each step as a separate task so failures are
isolated and visible in the Airflow UI — e.g. if the exchange rate API is
down, ingestion of the CSVs should still succeed independently.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

import sys
sys.path.append("/opt/airflow/ingestion")

from load_raw_olist import load_all as load_raw_csvs
from fetch_exchange_rate import fetch_rate, store_rate

default_args = {
    "owner": "you",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="olist_pipeline",
    description="Ingest Olist data + exchange rates, transform with dbt, run tests",
    default_args=default_args,
    schedule_interval="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["olist", "analytics"],
) as dag:

    def _fetch_and_store_rate():
        record = fetch_rate()
        store_rate(record)

    load_csvs_task = PythonOperator(
        task_id="load_raw_csvs",
        python_callable=load_raw_csvs,
    )

    fetch_rate_task = PythonOperator(
        task_id="fetch_exchange_rate",
        python_callable=_fetch_and_store_rate,
    )

    dbt_run_task = BashOperator(
        task_id="dbt_run",
        bash_command="cd /opt/airflow/dbt_project && dbt run",
    )

    dbt_test_task = BashOperator(
        task_id="dbt_test",
        bash_command="cd /opt/airflow/dbt_project && dbt test",
    )

    # Both ingestion sources can run in parallel; dbt only runs once both succeed
    [load_csvs_task, fetch_rate_task] >> dbt_run_task >> dbt_test_task
