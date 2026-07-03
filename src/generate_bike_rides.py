"""
Fake data generator: produces an intentionally MESSY hourly bike-share CSV.

Underneath there is a realistic signal (more rides during the day, peaks around
the morning and evening commute). On top of it we inject dirty-data problems for
the transform step to clean:
  - station name    : whitespace, mixed casing, different separators
  - timestamp       : several date formats + some missing
  - ride_count      : whitespace, non-numeric text, negatives, floats, missing
  - duplicate rows  : the same (station, hour) emitted twice

Run it:
    python -m src.generate_bike_rides
Output:
    data/bike_rides.csv
"""
import csv
import math
import random
from datetime import datetime, timedelta, date
from pathlib import Path

random.seed(42)

OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "bike_rides.csv"
DAYS = 3
STATION = "BG-Center"


def _bell(x: int, center: int, width: int) -> float:
    """A simple bell curve, used to shape the daily ride pattern."""
    return math.exp(-((x - center) ** 2) / (2 * width ** 2))


def clean_ride_count(hour: int) -> int:
    """Believable hourly demand: low at night, peaks ~8h and ~18h."""
    count = (
        5
        + 25 * _bell(hour, center=8, width=3)
        + 30 * _bell(hour, center=18, width=3)
        + 10 * _bell(hour, center=13, width=5)
        + random.randint(-3, 3)
    )
    return max(0, round(count))


def messy_station(clean: str) -> str:
    return random.choice([
        clean,
        f"  {clean} ",
        clean.lower(),
        clean.upper(),
        clean.replace("-", "_"),
    ])


def messy_timestamp(ts: datetime) -> str:
    return random.choice([
        ts.strftime("%Y-%m-%d %H:%M"),
        ts.strftime("%d/%m/%Y %H:%M"),
        ts.strftime("%Y-%m-%dT%H:%M"),
        ts.strftime("%B %d %Y %H:%M"),
        "",
    ])


def messy_count(clean: int) -> str:
    roll = random.random()
    if roll < 0.08:
        return ""
    if roll < 0.14:
        return random.choice(["N/A", "seven", "-", "??"])
    if roll < 0.19:
        return str(-clean)
    if roll < 0.30:
        return f"  {clean} "
    if roll < 0.36:
        return f"{clean}.0"
    return str(clean)


def generate_rows():
    start = datetime.combine(date.today(), datetime.min.time())
    for i in range(DAYS * 24):
        ts = start + timedelta(hours=i)
        clean = clean_ride_count(ts.hour)
        yield [messy_station(STATION), messy_timestamp(ts), messy_count(clean)]
        if random.random() < 0.05:
            yield [messy_station(STATION), messy_timestamp(ts), messy_count(clean)]


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["station", "ts", "ride_count"])
        rows = list(generate_rows())
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
