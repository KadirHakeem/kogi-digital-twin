"""Shared paths and helpers for the Kogi Digital Twin scripts."""
from pathlib import Path
import time

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
OUTPUTS = ROOT / "outputs"

for folder in (RAW, PROCESSED, OUTPUTS):
    folder.mkdir(parents=True, exist_ok=True)


def load_lgas() -> pd.DataFrame:
    """The 21 Kogi LGAs with approximate headquarters coordinates."""
    return pd.read_csv(DATA / "kogi_lgas.csv")


def get_json(url: str, params: dict | None = None, retries: int = 3, pause: float = 2.0) -> dict:
    """GET a JSON endpoint with simple retries (free APIs sometimes hiccup)."""
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            last_error = error
            print(f"  attempt {attempt} failed: {error}")
            time.sleep(pause * attempt)
    raise RuntimeError(f"Could not fetch {url}") from last_error
