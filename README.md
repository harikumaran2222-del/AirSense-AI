# AirSense AI 🌍

**Live demo:** [Open AirSense AI](https://airsense-ai-harish.streamlit.app/)

**Air quality monitoring and prediction system** — a Python/Streamlit student project by S Harish, developed with AI assistance.

Explore modeled air-quality data, compare locations, visualize pollution trends and experiment with machine-learning forecasts in an interactive dashboard.

## Features

- Interactive India and World maps with city search and location selection.
- AQI categories and pollutant details, including PM2.5, PM10 and other atmospheric indicators.
- Historical trends, forecast charts and weather conditions.
- Side-by-side city comparison and CSV data export.
- Educational machine-learning experiments using Random Forest and Gradient Boosting, with MAE, RMSE and R² evaluation metrics.
- AQI threshold alerts and responsive dashboard design.
- Modeled reading timestamps and app-cache freshness indicators.
- Forecast risk outlook with predicted peak, first elevated AQI hour and highlighted hours above US AQI 100.
- Comparative AQI rankings for eight selected cities in each India and World view (a curated sample, not an official leaderboard).
- Floating, animated rule-based AQI assistant with quick questions and location-specific pollutant, forecast and data-source explanations.
- Responsive phone, tablet and desktop layouts with atmospheric vector artwork and reduced-motion support.

## Technology stack

Python · Streamlit · Pandas · NumPy · Plotly · Folium · scikit-learn · Requests

## Run locally

**Tested environment:** Python 3.13.14 on Windows. Python 3.13 is recommended for the pinned dependencies.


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


## Screenshots

Real application screenshots captured on December 30, 2026. Values shown are illustrative snapshots of modeled air-quality data.

### Welcome screen

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/90505ada-b5f0-428f-9805-327f3080ba21" />


### India map and location details (Delhi)

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/d8e8078a-854f-4471-9b2b-8fa576052412" />


### Atmospheric health monitor (Delhi)

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/5cedc001-c5ce-4991-8393-e29080d9d5c2" />


### AQI trends and pollutant dashboard

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/d832e7cd-babd-4b16-b228-971733435ac2" />


### World map

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/4810cbe5-3ac1-49ea-9e3b-7e0d3fc23655" />


### Seven-day particulate forecast and data table (London)

<img width="1536" height="776" alt="clipboard" src="https://github.com/user-attachments/assets/92022085-07c4-4f9e-b323-fcc27cab7a69" />
