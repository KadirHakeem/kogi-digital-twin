# Kogi Digital Twin

**Part of Project HeartBeat — Kogi State as the crossroads of Nigeria.**

Kogi borders 9 states plus the FCT and sits on the Niger–Benue confluence. This repository builds an open, data-driven model of the state — what's **above** the ground, **on** it and **below** it — so that anyone deciding where to invest (solar farms, warehouses, trailer stops, rail and bus hubs, farms, tourism) can see the evidence first.

![Kogi map: solar resource by LGA, with LGA headquarters and the Niger–Benue confluence](docs/map.png)

**[Open the live interactive map →](https://kadirhakeem.github.io/kogi-digital-twin/)** (switch between solar, wind and satellite layers; click any LGA for its 3-day forecast)

## The three layers

| Layer | What it maps | Sources |
|---|---|---|
| **Above** | Weather, rainfall, sun and wind, flood risk | Open-Meteo, CHIRPS, NASA POWER, Sentinel-1 |
| **On the ground** | Traffic and logistics, river traffic, businesses, farms, night lights, road condition | Roadside cameras + AI vehicle counts, high-res satellite, OpenStreetMap, Sentinel-2, VIIRS |
| **Below** | Minerals and geology, groundwater reservoirs, terrain and soil | NGSA maps, GRACE, BGS aquifer maps, Copernicus DEM, SoilGrids |

These feed a **site suitability engine** (where does each kind of project fit?) and an **investment view** (setup cost, demand, risk, NPV and payback per opportunity), rendered in a **3D viewer**.

## Roadmap

- [x] **Phase 1 — Weather + energy:** 7-day forecast and long-term solar/wind for all 21 LGAs, first interactive map ([live](https://kadirhakeem.github.io/kogi-digital-twin/))
- [ ] Phase 1b — Flood watch: Sentinel-1 flood extent around Lokoja (2012, 2022 floods)
- [ ] Phase 2 — Energy siting: distance to grid and roads, solar/wind suitability scores
- [ ] Phase 3 — Traffic and logistics counts: camera vehicle counting at Koton Karfe, Lokoja, Okene
- [ ] Phase 4 — Minerals and groundwater
- [ ] Phase 5 — Suitability engine + investment view
- [ ] Phase 6 — 3D viewer (CesiumJS)

## Quick start (Phase 1)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python run_all.py
```

Then open `outputs/kogi_map.html` in your browser. All data sources in Phase 1 are free and need no API key.

| Script | Output |
|---|---|
| `src/fetch_boundaries.py` | `data/processed/kogi_lgas.geojson` — LGA shapes from geoBoundaries |
| `src/fetch_weather.py` | `data/processed/weather_forecast.csv` — 7-day forecast per LGA |
| `src/fetch_energy.py` | `data/processed/energy_resource.csv` — solar (kWh/m²/day) and wind at 50 m (m/s) per LGA |
| `src/build_map.py` | `outputs/kogi_map.html` — switchable solar, wind and LGA layers |

## Keeping secrets out of the repo

- `.gitignore` keeps out `.env` files, keys and credentials, the virtual environment, editor and assistant settings, logs, and all generated data and maps (anyone can rebuild them with `run_all.py`).
- `tools/safety_check.py` scans everything git would commit for API keys, tokens, passwords, private keys, personal machine paths and files over 5 MB, and fails if it finds any.
- `python tools/install_hook.py` (once, after `git init`) makes that check run automatically before every commit.
- Any future API keys go in a local `.env` file (ignored); a `.env.example` with blank values shows others which keys are needed.

## Notes and limits

- LGA headquarters coordinates in `data/kogi_lgas.csv` are approximate (±a few km). They're used for point lookups; replace them with surveyed values when available.
- NASA POWER and Open-Meteo are gridded models (~50 km and ~10 km cells), so nearby LGAs can show similar values. They're a first screen, not a site survey.

## Also by the author

**[IraGrid](https://play.google.com/store/apps/details?id=com.iragrid.app)** — an Android app that helps Nigerians plan their power: inverter, battery and generator-fuel calculators, a Solar Planner and heavy-rain alerts. Live on Google Play since October 2026.

## Data credits

Open-Meteo (CC BY 4.0) · NASA POWER (NASA Langley Research Center) · geoBoundaries (CC BY 4.0) · OpenStreetMap contributors (ODbL)
