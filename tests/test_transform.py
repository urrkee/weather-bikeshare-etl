import pandas as pd

from src.transform import transform_rides, transform_weather


def messy_rides() -> pd.DataFrame:
    return pd.DataFrame({
        "station":    ["BG-Center", "  bg-center ", "BG_CENTER", "BG-Center", "BG-Center"],
        "ts":         ["2026-07-03 00:00", "03/07/2026 01:00", "July 03 2026 02:00", "", "2026-07-03 03:00"],
        "ride_count": ["10", "  8 ", "seven", "5", "-3"],
    })


def test_rides_output_has_no_nulls_and_correct_types():
    clean = transform_rides(messy_rides())

    assert clean.notna().all().all()
    assert clean["ride_count"].dtype.kind in "iu"
    assert (clean["ride_count"] >= 0).all()
    assert pd.api.types.is_datetime64_any_dtype(clean["ts"])


def test_rides_station_is_normalized():
    clean = transform_rides(messy_rides())
    assert set(clean["station"].unique()) == {"BG-Center"}


def test_rides_parses_day_first_dates():
    clean = transform_rides(messy_rides())
    assert pd.Timestamp("2026-07-03 01:00") in set(clean["ts"])


def test_rides_drops_invalid_rows():
    clean = transform_rides(messy_rides())
    assert len(clean) == 2


def test_weather_parses_time_column():
    data = {"hourly": {
        "time": ["2026-07-03T00:00", "2026-07-03T01:00"],
        "temperature_2m": [20.1, 19.5],
        "relative_humidity_2m": [50, 55],
        "precipitation": [0.0, 0.1],
        "wind_speed_10m": [10.0, 12.0],
    }}
    df = transform_weather(data)

    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["time"])
