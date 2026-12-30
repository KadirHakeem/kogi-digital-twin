"""Layer 1 (ABOVE): long-term solar and wind resource per Kogi LGA from NASA POWER.

Free, no API key. Uses the climatology endpoint (multi-year monthly averages).
  ALLSKY_SFC_SW_DWN = solar energy on a flat surface, kWh/m2/day
  WS50M             = wind speed at 50 m height, m/s (turbine hub-ish height)
Output: data/processed/energy_resource.csv (one row per LGA).
"""
import time

import pandas as pd

from common import PROCESSED, get_json, load_lgas

URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
PARAMS = ["ALLSKY_SFC_SW_DWN", "WS50M"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def fetch_lga(row) -> dict:
    data = get_json(URL, {
        "parameters": ",".join(PARAMS),
        "community": "RE",
        "longitude": row.lon,
        "latitude": row.lat,
        "format": "JSON",
    })
    values = data["properties"]["parameter"]
    solar, wind = values["ALLSKY_SFC_SW_DWN"], values["WS50M"]
    return {
        "lga": row.lga,
        "solar_kwh_m2_day": solar["ANN"],
        "solar_worst_month": min(MONTHS, key=lambda m: solar[m]),
        "solar_worst_kwh_m2_day": min(solar[m] for m in MONTHS),
        "wind_50m_ms": wind["ANN"],
        "wind_best_month": max(MONTHS, key=lambda m: wind[m]),
        "wind_best_ms": max(wind[m] for m in MONTHS),
    }


def main() -> None:
    lgas = load_lgas()
    rows = []
    for row in lgas.itertuples():
        print(f"Energy: {row.lga}")
        rows.append(fetch_lga(row))
        time.sleep(0.5)
    energy = pd.DataFrame(rows).sort_values("solar_kwh_m2_day", ascending=False)
    out = PROCESSED / "energy_resource.csv"
    energy.to_csv(out, index=False)
    print(f"Saved {len(energy)} LGAs to {out}")
    print(energy[["lga", "solar_kwh_m2_day", "wind_50m_ms"]].to_string(index=False))


if __name__ == "__main__":
    main()
