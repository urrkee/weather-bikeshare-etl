"""
Airflow DAG: generate the messy bike CSV, then run the bike ETL — once a day.

Two tasks with a dependency:
    generate_csv  ->  load_rides
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator


def generate_csv():
    from src.generate_bike_rides import main
    main()


def load_rides():
    from src.bike_pipeline import run
    run()


default_args = {
    "owner": "regod",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="bike_pipeline",
    description="Daily bike-share CSV -> PostgreSQL ETL",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["bike", "etl"],
) as dag:
    generate = PythonOperator(task_id="generate_csv", python_callable=generate_csv)
    load = PythonOperator(task_id="load_rides", python_callable=load_rides)

    generate >> load
