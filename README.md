# Weather & Bike-Share ETL

Two small ETL pipelines that load hourly data into a PostgreSQL star schema:

- **Weather** — fetched from the [Open-Meteo API](https://open-meteo.com/).
- **Bike-share** — read from a messy CSV, then cleaned.

Both share one location dimension, so the datasets can be joined (e.g. how
temperature relates to bike rides). Containerized with Docker and scheduled
with Apache Airflow.

## Tech stack

Python (pandas, SQLAlchemy) · PostgreSQL · Docker · Apache Airflow

## Run it

Start the database (host port **5433**) and create the tables:

```powershell
docker compose up -d postgres
Get-Content sql/schema.sql | docker exec -i weather_postgres psql -U weather -d weather
```

Install dependencies and run the pipelines:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m src.pipeline         # weather -> database
python -m src.bike_pipeline    # bike rides -> database
```

Query the data:

```powershell
Get-Content sql/analytics.sql | docker exec -i weather_postgres psql -U weather -d weather
```

> Run both pipelines the same day so their hourly timestamps line up for the join.

## Run it on a schedule (Airflow)

```powershell
docker compose up -d
```

Open http://localhost:8080 and log in as `admin`. Get the password with:

```powershell
docker exec weather_airflow cat /opt/airflow/standalone_admin_password.txt
```

Then enable the `weather_pipeline` and `bike_pipeline` DAGs.
