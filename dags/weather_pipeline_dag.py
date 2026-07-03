"""
Airflow DAG: run the weather ETL pipeline once a day.

Airflow scans the dags/ folder and picks up any file that builds a DAG object.
This one has a single task that simply calls our existing pipeline.run().
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator


def run_pipeline():
    from src.pipeline import run
    run()


default_args = {
    "owner": "regod",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="weather_pipeline",
    description="Daily Open-Meteo -> PostgreSQL ETL",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["weather", "etl"],
) as dag:

    run_etl = PythonOperator(
        task_id="run_etl",
        python_callable=run_pipeline,
    )
