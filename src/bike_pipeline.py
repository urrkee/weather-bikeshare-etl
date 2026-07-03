"""
Bike-share pipeline entry point: read CSV -> clean -> load into PostgreSQL.

Run it with:
    python -m src.bike_pipeline

The messy CSV is produced by:
    python -m src.generate_bike_rides
"""
import logging

from .extract import read_bike_rides
from .transform import transform_rides
from .load import get_engine, upsert_location, load_bike_rides

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger("bike_pipeline")

LATITUDE = 44.7866
LONGITUDE = 20.4489


def run() -> None:
    """Read CSV -> transform (clean) -> load, in order."""
    logger.info("Bike pipeline started")

    raw = read_bike_rides()
    df = transform_rides(raw)

    engine = get_engine()
    location_id = upsert_location(engine, LATITUDE, LONGITUDE)
    rows = load_bike_rides(engine, df, location_id)

    logger.info("Bike pipeline finished: %d rows loaded for location %d", rows, location_id)


if __name__ == "__main__":
    run()
