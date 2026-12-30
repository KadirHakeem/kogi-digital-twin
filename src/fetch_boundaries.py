"""Base map: official-ish LGA boundaries for Kogi from geoBoundaries (open data, CC BY).

geoBoundaries' Nigeria ADM2 layer has every LGA in the country but no state field,
and some names repeat across states (there is a Bassa in Plateau too). So we keep
only features whose name matches a Kogi LGA AND whose centre falls inside Kogi.
Output: data/processed/kogi_lgas.geojson
"""
import json
import re

import requests

from common import PROCESSED, RAW, get_json, load_lgas

API = "https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM2/"
KOGI_BOX = {"lat": (6.4, 8.9), "lon": (5.2, 8.0)}  # generous bounding box


def normalise(name: str) -> str:
    return re.sub(r"[^a-z]", "", name.lower())


def centre(geometry: dict) -> tuple[float, float]:
    """Rough centre: average of all outer-ring points (good enough for filtering)."""
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    points = [pt for poly in polygons for pt in poly[0]]
    lon = sum(p[0] for p in points) / len(points)
    lat = sum(p[1] for p in points) / len(points)
    return lat, lon


def in_kogi(lat: float, lon: float) -> bool:
    return KOGI_BOX["lat"][0] <= lat <= KOGI_BOX["lat"][1] and KOGI_BOX["lon"][0] <= lon <= KOGI_BOX["lon"][1]


def main() -> None:
    raw_file = RAW / "nga_adm2.geojson"
    if not raw_file.exists():
        meta = get_json(API)
        print("Downloading Nigeria LGA boundaries (one-time, ~20 MB)...")
        response = requests.get(meta["gjDownloadURL"], timeout=300)
        response.raise_for_status()
        raw_file.write_bytes(response.content)

    nigeria = json.loads(raw_file.read_text(encoding="utf-8"))
    wanted = {normalise(n): n for n in load_lgas()["lga"]}

    kept, found = [], set()
    for feature in nigeria["features"]:
        key = normalise(feature["properties"].get("shapeName", ""))
        if key in wanted and in_kogi(*centre(feature["geometry"])):
            feature["properties"]["lga"] = wanted[key]
            kept.append(feature)
            found.add(wanted[key])

    missing = sorted(set(wanted.values()) - found)
    if missing:
        print(f"Not matched by name (check spelling in geoBoundaries): {missing}")

    out = PROCESSED / "kogi_lgas.geojson"
    out.write_text(json.dumps({"type": "FeatureCollection", "features": kept}), encoding="utf-8")
    print(f"Saved {len(kept)} LGA shapes to {out}")


if __name__ == "__main__":
    main()
