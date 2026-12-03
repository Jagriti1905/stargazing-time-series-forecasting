# 🌌 NightSky – Stargazing Time Series Forecasting

A full-stack **Stargazing Prediction and Time Series Forecasting** application that analyses historical weather and astronomical conditions to identify suitable nights for stargazing and forecast upcoming opportunities.

The project combines time-series forecasting models, weather data, astronomical calculations, and an interactive web dashboard.

## 🎯 Project Objectives

- Analyse historical weather and astronomical data.
- Identify patterns in stargazing suitability over time.
- Forecast upcoming stargazing opportunities.
- Compare different forecasting models using standard evaluation metrics.
- Present predictions through an interactive web application.

## 🧠 Forecasting Models

The project explores four time-series forecasting approaches:

| Model | Description |
|---|---|
| Naive Forecasting | Uses the last observed value as the forecast for future periods. |
| ARIMA | Models non-seasonal time-series patterns using past values and forecast errors. |
| SARIMA | Models both seasonal and non-seasonal patterns. |
| Holt-Winters | Uses level, trend and seasonality for forecasting. |

### Model Evaluation Metrics

The following metrics are used for model comparison:

- **RMSE:** Root Mean Squared Error
- **MAE:** Mean Absolute Error
- **MAPE:** Mean Absolute Percentage Error
- **sMAPE:** Symmetric Mean Absolute Percentage Error

Lower error values generally indicate better forecasting performance. The best model should be selected based on actual test results.

## ✨ Key Features

- Seven-day stargazing forecast.
- Historical weather and stargazing suitability analysis.
- Upcoming nights ranking.
- Weather condition breakdown.
- Astronomical darkness calculations.
- Moon illumination calculations.
- Model comparison and forecast visualizations.
- Interactive dashboard with refresh functionality.
- Backend API for forecast and historical data.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Time Series Models | Naive, ARIMA, SARIMA, Holt-Winters |
| Backend | FastAPI |
| Frontend | React, Vite |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib |
| Astronomy Calculations | Skyfield |
| Weather Data | Open-Meteo API |
| Data Storage | CSV, JSON |

## 🏗️ System Architecture

1. **Data Collection:** Weather information is obtained using Open-Meteo.
2. **Data Processing:** Historical and forecast data are processed for analysis.
3. **Astronomical Calculations:** Skyfield is used for astronomical darkness and moon illumination calculations.
4. **Forecasting:** Four time-series forecasting approaches analyse historical patterns and generate forecasts.
5. **Backend:** FastAPI provides endpoints to process and serve data.
6. **Frontend:** React and Vite display results through an interactive dashboard.

The stargazing suitability score uses a documented 70/20/10 weather and astronomy-based formula. It is a proxy score, not a direct measurement of sky quality.

## 📂 Project Structure

```text
stargazing-time-series-forecasting/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── astronomy.py
│   │   ├── config.py
│   │   ├── data.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── scoring.py
│   │   └── weather.py
│   │
│   └── requirements.txt
│
├── frontend/
├── Stargazing_Prediction_Model_Phase2.ipynb
├── forecast_results.csv
├── historical_night_rankings.csv
├── live_seven_day_stargazing_forecast.csv
├── model_comparison.csv
├── next_7_day_model_forecast.csv
├── stargazing_summary.json
├── .gitignore
└── README.md
```

## 🚀 Installation and Execution

### Prerequisites

- Python
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Jagriti1905/stargazing-time-series-forecasting.git
cd stargazing-time-series-forecasting
```

### 2. Setup the Backend

```bash
cd backend
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 3. Setup the Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite.

## 🔗 API Endpoints

| Endpoint | Purpose |
|---|---|
| `/docs` | Interactive API documentation |
| `/api/historical/previous-week` | Previous week's historical data |
| `/api/historical/summary` | Historical summary |
| `/api/models` | Model information |
| `/api/model-forecast` | Model forecast data |

## 📊 Project Outputs

- `forecast_results.csv` – Forecast output data.
- `historical_night_rankings.csv` – Historical night rankings.
- `live_seven_day_stargazing_forecast.csv` – Live seven-day forecast.
- `model_comparison.csv` – Forecasting model comparison.
- `next_7_day_model_forecast.csv` – Upcoming seven-day forecasts.
- `stargazing_summary.json` – Stargazing summary information.

## 🔮 Future Scope

- Integrate real-time cloud coverage and visibility data.
- Include light pollution information.
- Improve forecasting accuracy using additional features.
- Deploy the application on a cloud platform.
- Add location-based personalized stargazing recommendations.
- Improve dashboard visualizations.

## 👩‍💻 Author

**Jagriti Shukla**

B.Tech – Computer Science and Engineering

GitHub: [@Jagriti1905](https://github.com/Jagriti1905)

---

⭐ If you find this project interesting, feel free to explore the repository!
