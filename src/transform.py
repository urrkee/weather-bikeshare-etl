import pandas as pd


def transform_weather(data: dict) -> pd.DataFrame:
    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    return df


def transform_rides(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["ride_count"] = pd.to_numeric(df["ride_count"], errors="coerce")

    df["station"] = df["station"].str.replace("_", "-", regex=False).str.strip()
    df = df[df["station"].str.contains("-", na=False)].copy()
    parts = df["station"].str.split("-", expand=True)
    df["station"] = parts[0].str.upper() + "-" + parts[1].str.capitalize()

    df["ts"] = pd.to_datetime(df["ts"], format="mixed", dayfirst=True, errors="coerce")

    df = df.dropna(subset=["station", "ts", "ride_count"])
    df = df[df["ride_count"] >= 0].copy()
    df["ride_count"] = df["ride_count"].astype(int)

    return df


if __name__ == "__main__":
    from .extract import fetch_weather

    raw = fetch_weather()
    df = transform_weather(raw)
    print(df)
