"""
Extract step: fetch raw hourly weather data from the Open-Meteo API.

The API returns JSON with parallel arrays under `hourly` (time[i],
temperature_2m[i], ...). We return that JSON untouched — cleaning and
reshaping happens later, in the transform step.
"""
import logging
from pathlib import Path

import pandas as pd
import requests

logger = logging.getLogger(__name__)

BIKE_CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "bike_rides.csv"


def read_bike_rides(path=BIKE_CSV_PATH) -> pd.DataFrame:
    """Read the raw (messy) bike-share CSV into a DataFrame."""
    logger.info("Reading bike rides from %s", path)
    return pd.read_csv(path)


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]


def fetch_weather(
    latitude: float = 44.7866,
    longitude: float = 20.4489,
    timezone: str = "Europe/Belgrade",
    forecast_days: int = 3,
) -> dict:
    """Call Open-Meteo and return the parsed JSON response as a dict.

    Raises requests.HTTPError if the API answers with a 4xx/5xx status.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": timezone,
        "forecast_days": forecast_days,
    }

    logger.info("Requesting weather for (%.4f, %.4f)", latitude, longitude)

    response = requests.get(OPEN_METEO_URL, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    n = len(data["hourly"]["time"])
    logger.info("Received %d hourly records", n)
    return data


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    result = fetch_weather()
    print("units:", result["hourly_units"])
    print("first timestamp:  ", result["hourly"]["time"][0])
    print("first temperature:", result["hourly"]["temperature_2m"][0])
