"""
Load step: write the transformed weather data into PostgreSQL.

Two jobs, because we have two tables linked by a foreign key:
  1. get-or-create the location in dim_location  -> returns its location_id
  2. upsert the hourly rows into fact_hourly_forecast, tagged with that id

Both use INSERT ... ON CONFLICT (upsert) so re-running the pipeline
updates existing rows instead of duplicating them (idempotency).
"""
import os
import logging

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def get_engine() -> Engine:
    """Build a SQLAlchemy engine. Defaults match docker-compose.yaml."""
    user = os.getenv("POSTGRES_USER", "weather")
    password = os.getenv("POSTGRES_PASSWORD", "weather")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    db = os.getenv("POSTGRES_DB", "weather")
    driver = os.getenv("POSTGRES_DRIVER", "psycopg")
    url = f"postgresql+{driver}://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)


def upsert_location(engine: Engine, latitude: float, longitude: float) -> int:
    """Insert the location if it's new, then return its location_id."""
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO dim_location (lat, lon)
                VALUES (:lat, :lon)
                ON CONFLICT (lat, lon) DO NOTHING
            """),
            {"lat": latitude, "lon": longitude},
        )
        location_id = conn.execute(
            text("SELECT location_id FROM dim_location WHERE lat = :lat AND lon = :lon"),
            {"lat": latitude, "lon": longitude},
        ).scalar_one()

    logger.info("location_id = %s", location_id)
    return location_id


def load_facts(engine: Engine, df: pd.DataFrame, location_id: int) -> int:
    """Upsert the hourly rows, tagged with location_id.
    Idempotent on the natural key (location_id, time)."""
    df = df.copy()
    df["location_id"] = location_id

    rows = df.to_dict(orient="records")

    for r in rows:
        for key, value in r.items():
            if isinstance(value, np.generic):
                r[key] = value.item()

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO fact_hourly_forecast
                    (time, temperature_2m, relative_humidity_2m,
                     precipitation, wind_speed_10m, location_id)
                VALUES
                    (:time, :temperature_2m, :relative_humidity_2m,
                     :precipitation, :wind_speed_10m, :location_id)
                ON CONFLICT (location_id, time) DO UPDATE SET
                    temperature_2m       = EXCLUDED.temperature_2m,
                    relative_humidity_2m = EXCLUDED.relative_humidity_2m,
                    precipitation        = EXCLUDED.precipitation,
                    wind_speed_10m       = EXCLUDED.wind_speed_10m
            """),
            rows,
        )

    logger.info("Upserted %d fact rows", len(rows))
    return len(rows)


def load_bike_rides(engine: Engine, df: pd.DataFrame, location_id: int) -> int:
    """Upsert cleaned bike-ride rows into fact_hourly_bike_rides.
    Idempotent on the natural key (location_id, time)."""
    df = df.copy()
    df["location_id"] = location_id

    rows = (
        df.rename(columns={"ts": "time"})[["time", "ride_count", "location_id"]]
        .to_dict(orient="records")
    )

    for r in rows:
        for key, value in r.items():
            if isinstance(value, np.generic):
                r[key] = value.item()

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO fact_hourly_bike_rides (time, ride_count, location_id)
                VALUES (:time, :ride_count, :location_id)
                ON CONFLICT (location_id, time) DO UPDATE SET
                    ride_count = EXCLUDED.ride_count
            """),
            rows,
        )

    logger.info("Upserted %d bike-ride rows", len(rows))
    return len(rows)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    from .extract import fetch_weather
    from .transform import transform_weather

    lat, lon = 44.7866, 20.4489

    raw = fetch_weather(lat, lon)
    df = transform_weather(raw)

    engine = get_engine()
    loc_id = upsert_location(engine, lat, lon)
    n = load_facts(engine, df, loc_id)
    print(f"Loaded {n} rows for location {loc_id}")
