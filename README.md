# NightSky Stargazing Predictor

Full-stack presentation of the Phase 2 notebook for Noida, India.

## What is included

- **Backend:** FastAPI endpoints that fetch Open-Meteo's seven-day forecast and recent hourly archive, calculate astronomical darkness and moon illumination with Skyfield, and apply the notebook's documented 70/20/10 suitability formula.
- **Frontend:** Vite + React dashboard with ranked upcoming nights, a previous-seven-nights weather and score trend, condition breakdowns, refresh action, and explicit API errors.
- **CSV-backed model evidence:** the pasted `historical_night_rankings.csv`, `model_comparison.csv`, and `next_7_day_model_forecast.csv` are loaded by the backend and shown in the dashboard.

The score is a transparent weather/astronomy proxy, not a direct sky-quality measurement. It does not account for light pollution or local observations.

## Run locally

The project files are in the `timeseries` subfolder. If your terminal is at the
workspace folder `stargazing_forecasting_timeseries`, run this once before the
commands below:

```powershell
cd timeseries
```

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000` and its OpenAPI docs at `/docs`.

The recent-weather dashboard is available at `/api/historical/previous-week`. CSV-backed endpoints include `/api/historical/summary`, `/api/models`, and `/api/model-forecast`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.
