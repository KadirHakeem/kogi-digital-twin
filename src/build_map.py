"""Build the first interactive Kogi map: outputs/kogi_map.html

Layers you can switch on and off (top-right control):
  - Solar resource by LGA (kWh/m2/day)
  - Wind at 50 m by LGA (m/s)
  - LGA headquarters, with a popup showing the 3-day forecast, solar and wind
Runs with whatever data exists: boundaries and energy are optional extras.
"""
import json

import folium
import pandas as pd

from common import OUTPUTS, PROCESSED, load_lgas

KOGI_CENTRE = (7.7, 6.6)


def load_optional_csv(name: str) -> pd.DataFrame | None:
    path = PROCESSED / name
    return pd.read_csv(path) if path.exists() else None


def popup_html(row, forecast: pd.DataFrame | None) -> str:
    lines = [f"<b>{row.lga}</b><br><i>HQ: {row.hq}</i>"]
    if "solar_kwh_m2_day" in row._fields and pd.notna(row.solar_kwh_m2_day):
        lines.append(f"Solar: {row.solar_kwh_m2_day:.2f} kWh/m²/day (worst: {row.solar_worst_month})")
        lines.append(f"Wind @50 m: {row.wind_50m_ms:.1f} m/s")
    if forecast is not None:
        days = forecast[forecast.lga == row.lga].head(3)
        if not days.empty:
            lines.append("<br><b>Next 3 days</b>")
            for d in days.itertuples():
                lines.append(
                    f"{d.date}: {d.temperature_2m_min:.0f}–{d.temperature_2m_max:.0f} °C, "
                    f"rain {d.precipitation_sum:.1f} mm"
                )
    return "<br>".join(lines)


def add_choropleth(m, boundaries, energy, column, name, colours, legend):
    layer = folium.Choropleth(
        geo_data=boundaries,
        data=energy,
        columns=["lga", column],
        key_on="feature.properties.lga",
        fill_color=colours,
        fill_opacity=0.65,
        line_opacity=0.6,
        legend_name=legend,
        name=name,
        overlay=True,
        show=(column == "solar_kwh_m2_day"),
    )
    layer.add_to(m)
    return layer


def add_value_labels(layer, lgas, column, fmt, unit):
    """Always-visible 'LGA  value unit' labels that switch on and off with their layer."""
    for row in lgas.itertuples():
        value = getattr(row, column)
        if pd.isna(value):
            continue
        folium.CircleMarker(
            location=(row.lat, row.lon), radius=0, opacity=0, fill=False, pane="dots",
            tooltip=folium.Tooltip(
                f"{row.lga} <span class='lga-val'>{value:{fmt}} {unit}</span>",
                permanent=True, direction="right", offset=(6, 0), class_name="lga-label"),
        ).add_to(layer)


def main() -> None:
    lgas = load_lgas()
    energy = load_optional_csv("energy_resource.csv")
    forecast = load_optional_csv("weather_forecast.csv")
    if energy is not None:
        lgas = lgas.merge(energy, on="lga", how="left")

    # Esri basemaps: they work whether the map is opened from disk, a local server or
    # GitHub Pages. (OpenStreetMap's and CARTO's free tiles refuse maps opened from disk.)
    m = folium.Map(location=KOGI_CENTRE, zoom_start=8, tiles=None)
    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
    folium.TileLayer(esri.format("Canvas/World_Light_Gray_Base"), name="Light map",
                     attr="Tiles &copy; Esri, HERE, Garmin, OpenStreetMap contributors").add_to(m)
    folium.TileLayer(esri.format("World_Imagery"), name="Satellite",
                     attr="Tiles &copy; Esri, Maxar, Earthstar Geographics").add_to(m)
    folium.TileLayer(esri.format("World_Street_Map"), name="Street map",
                     attr="Tiles &copy; Esri, HERE, Garmin, OpenStreetMap contributors").add_to(m)
    # Keep the LGA dots above the coloured layers, even after toggling them.
    folium.map.CustomPane("dots", z_index=650).add_to(m)

    boundary_file = PROCESSED / "kogi_lgas.geojson"
    if boundary_file.exists():
        boundaries = json.loads(boundary_file.read_text(encoding="utf-8"))
        if energy is not None:
            solar = add_choropleth(m, boundaries, energy, "solar_kwh_m2_day", "Solar (peak sun hours)",
                                   "YlOrRd", "Solar: peak sun hours (kWh/m²/day)")
            wind = add_choropleth(m, boundaries, energy, "wind_50m_ms", "Wind speed (50 m above ground)",
                                  "PuBu", "Wind speed at 50 m height (m/s)")
            add_value_labels(solar, lgas, "solar_kwh_m2_day", ".2f", "kWh")
            add_value_labels(wind, lgas, "wind_50m_ms", ".1f", "m/s")
        else:
            folium.GeoJson(boundaries, name="LGA boundaries").add_to(m)

    markers = folium.FeatureGroup(name="LGA headquarters (click for forecast)")
    for row in lgas.itertuples():
        folium.CircleMarker(
            location=(row.lat, row.lon),
            radius=5,
            color="#1b4332",
            fill=True,
            fill_opacity=0.9,
            tooltip=row.lga,
            pane="dots",
            popup=folium.Popup(popup_html(row, forecast), max_width=320),
        ).add_to(markers)
    markers.add_to(m)

    folium.Marker(
        (7.80, 6.74),
        tooltip="Niger–Benue confluence, Lokoja",
        icon=folium.Icon(color="blue", icon="tint", prefix="fa"),
    ).add_to(m)

    # Fit the view to Kogi, style the labels, and add a title card.
    if boundary_file.exists():
        lats = [p[1] for f in boundaries["features"] for poly in
                (f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon"
                 else [f["geometry"]["coordinates"]]) for p in poly[0]]
        lons = [p[0] for f in boundaries["features"] for poly in
                (f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon"
                 else [f["geometry"]["coordinates"]]) for p in poly[0]]
        bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]
        m.fit_bounds(bounds)
    else:
        bounds = [[6.6, 5.3], [8.8, 7.9]]
    m.get_root().header.add_child(folium.Element("""
<style>
.lga-label { background: rgba(255,255,255,0.88); border: 0; box-shadow: 0 1px 2px rgba(0,0,0,.25);
             font: 600 11px/1.2 system-ui, sans-serif; color: #1b1b1b; padding: 1px 5px; }
.lga-label:before { display: none; }
.lga-val { font-weight: 400; color: #8a3b12; }
.title-card { position: fixed; bottom: 22px; left: 12px; z-index: 1000; max-width: 300px;
              background: rgba(255,255,255,0.94); padding: 10px 12px; border-radius: 6px;
              box-shadow: 0 1px 4px rgba(0,0,0,.3); font: 13px/1.35 system-ui, sans-serif; }
.title-card b { font-size: 15px; }
.title-card summary { cursor: pointer; font-weight: 700; font-size: 15px; list-style: none; }
.title-card summary::-webkit-details-marker { display: none; }
.title-card summary::after { content: " \24D8"; font-weight: 400; color: #555; }
.title-card details[open] summary::after { content: ""; }
.title-card details[open] summary { margin-bottom: 4px; }

/* Phones: keep the map visible. Laptop view is unchanged. */
@media (max-width: 700px) {
  .title-card { left: 8px; right: 8px; bottom: 18px; max-width: none; padding: 7px 10px; font-size: 12px; }
  .title-card summary { font-size: 14px; }
  .legend { transform: scale(0.62); transform-origin: top right; margin-top: 8px !important; }
  .lga-label { font-size: 10px; padding: 0 4px; }
  .lga-val { display: none; }
  .leaflet-control-attribution { font-size: 8px; max-width: 70vw; white-space: nowrap;
                                 overflow: hidden; text-overflow: ellipsis; }
  .leaflet-control-layers-expanded { font-size: 12px; padding: 4px 6px; }
}
</style>"""))
    m.get_root().html.add_child(folium.Element("""
<div class="title-card"><details id="about-card" open><summary>Kogi Digital Twin</summary>
Solar and wind resource for Kogi's 21 LGAs, from NASA long-term averages.<br>
<b style="font-size:13px">Solar</b>: kWh/m² per day, the same as peak sun hours. 1 kW of panels gives about 0.8 &times; that in kWh per day.<br>
<b style="font-size:13px">Wind</b>: m/s at 50 m height. Kogi's ~4 m/s is too low for most turbines (they need 6+).<br>
Switch layers at top right; click a dot for its 3-day forecast.<br>
<a href="https://github.com/KadirHakeem/kogi-digital-twin" target="_blank">About this project</a></details></div>"""))

    control = folium.LayerControl(collapsed=True)
    control.add_to(m)
    m.get_root().script.add_child(folium.Element(f"""
// Runs after the page (and every map script) has loaded.
window.addEventListener('load', function () {{
  var map = {m.get_name()}, ctrl = {control.get_name()};
  if (window.innerWidth > 700) {{
    // Laptop: keep the layer list open, as before.
    ctrl.expand();
    map.off('click', ctrl.collapse, ctrl);
    L.DomEvent.off(ctrl._container, 'mouseleave', ctrl.collapse, ctrl);
  }} else {{
    // Phone: layer list folds into the icon (tap to open), info card starts closed,
    // and the view fits the whole state.
    var card = document.getElementById('about-card');
    if (card) card.removeAttribute('open');
    map.fitBounds({bounds}, {{padding: [12, 12]}});
  }}
}});
"""))
    out = OUTPUTS / "kogi_map.html"
    m.save(out)
    # Published copy for GitHub Pages (https://kadirhakeem.github.io/kogi-digital-twin/).
    # It only contains public data and map code; no paths or keys from this computer.
    published = OUTPUTS.parent / "docs" / "index.html"
    published.parent.mkdir(exist_ok=True)
    m.save(published)
    print(f"Map saved to {out} — open it in your browser.")


if __name__ == "__main__":
    main()
