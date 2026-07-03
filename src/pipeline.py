"""
Pipeline entry point: runs the full Extract -> Transform -> Load in order.

Run it with:
    python -m src.pipeline
"""
import logging

from .extract import fetch_weather
from .transform import transform_weather
from .load import get_engine, upsert_location, load_facts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger("pipeline")

LATITUDE = 44.7866
LONGITUDE = 20.4489


def run() -> None:
    """Extract -> Transform -> Load, in order."""
    logger.info("Pipeline started")

    raw = fetch_weather(LATITUDE, LONGITUDE)
    df = transform_weather(raw)

    engine = get_engine()
    location_id = upsert_location(engine, LATITUDE, LONGITUDE)
    rows = load_facts(engine, df, location_id)

    logger.info("Pipeline finished: %d rows loaded for location %d", rows, location_id)


if __name__ == "__main__":
    run()
