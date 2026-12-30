# AirSense AI 🌍

**Air quality monitoring and prediction system** — a Python/Streamlit student project by S Harish, developed with AI assistance.

Explore modeled air-quality data, compare locations, visualize pollution trends and experiment with machine-learning forecasts in an interactive dashboard.

## Features

- Interactive India and World maps with city search and location selection.
- AQI categories and pollutant details, including PM2.5, PM10 and other atmospheric indicators.
- Historical trends, forecast charts and weather conditions.
- Side-by-side city comparison and CSV data export.
- Educational machine-learning experiments using Random Forest and Gradient Boosting, with MAE, RMSE and R² evaluation metrics.
- AQI threshold alerts and responsive dashboard design.

## Technology stack

Python · Streamlit · Pandas · NumPy · Plotly · Folium · scikit-learn · Requests

## Run locally

Clone or download this repository, open its folder in a terminal, and run:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS/Linux: `source .venv/bin/activate`.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Internet access is required for the data services. The app opens in your browser.

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit application, maps, analytics and ML workflows |
| `india_states_display.geojson` | India state boundary display layer |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Excludes local environment and generated files |

## Data sources and attribution

- [Open-Meteo](https://open-meteo.com/) — air-quality, weather and geocoding APIs.
- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) and [Nominatim](https://nominatim.org/) — geographic data and maps.
- India ADM1 display boundary data derived from [geoBoundaries](https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/), credited to [DataMeet India community](https://projects.datameet.org/maps/states/), under [CC BY 2.5 India](https://creativecommons.org/licenses/by/2.5/in/). Display geometry is derived from the source layer.
- [FlagCDN](https://flagcdn.com/) — country flags.

## Limitations

This is an educational prototype using modeled API data rather than direct sensor measurements. Forecasts and ML outputs are exploratory; they are not official pollution readings or medical advice. Map boundaries are for visualization and do not represent an official territorial position.
