"""Layer 1 (ABOVE): 7-day weather forecast for every Kogi LGA from Open-Meteo.

Free, no API key. Output: data/processed/weather_forecast.csv (one row per LGA per day).
"""
import time

import pandas as pd

from common import PROCESSED, get_json, load_lgas

URL = "https://api.open-meteo.com/v1/forecast"
DAILY = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "shortwave_radiation_sum",
]


def fetch_lga(row) -> pd.DataFrame:
    data = get_json(URL, {
        "latitude": row.lat,
        "longitude": row.lon,
        "daily": ",".join(DAILY),
        "timezone": "Africa/Lagos",
        "forecast_days": 7,
    })
    frame = pd.DataFrame(data["daily"]).rename(columns={"time": "date"})
    frame.insert(0, "lga", row.lga)
    return frame


def main() -> None:
    lgas = load_lgas()
    frames = []
    for row in lgas.itertuples():
        print(f"Weather: {row.lga}")
        frames.append(fetch_lga(row))
        time.sleep(0.3)  # be polite to the free API
    forecast = pd.concat(frames, ignore_index=True)
    out = PROCESSED / "weather_forecast.csv"
    forecast.to_csv(out, index=False)
    print(f"Saved {len(forecast)} rows to {out}")


if __name__ == "__main__":
    main()
