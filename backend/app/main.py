from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .data import historical_summary, read_model_comparison, read_model_forecast
from .schemas import (
    ForecastResponse,
    HealthResponse,
    HistoricalSummary,
    ModelForecast,
    ModelMetric,
    PreviousWeekResponse,
)
from .weather import fetch_live_nights, fetch_previous_week_nights

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name)


@app.get("/api/forecast", response_model=ForecastResponse)
async def forecast() -> ForecastResponse:
    try:
        nights = await fetch_live_nights()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to build weather forecast: {exc}") from exc
    return ForecastResponse(
        location=settings.location_name,
        timezone=settings.timezone,
        generated_at=datetime.now(timezone.utc).isoformat(),
        nights=nights,
    )


@app.get("/api/historical/previous-week", response_model=PreviousWeekResponse)
async def previous_week() -> PreviousWeekResponse:
    try:
        return PreviousWeekResponse(**(await fetch_previous_week_nights()))
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to build the previous-week weather dashboard: {exc}",
        ) from exc


@app.get("/api/historical/summary", response_model=HistoricalSummary)
async def historical() -> HistoricalSummary:
    try:
        return HistoricalSummary(**historical_summary())
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/models", response_model=list[ModelMetric])
async def models() -> list[ModelMetric]:
    try:
        return [ModelMetric(**metric) for metric in read_model_comparison()]
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/model-forecast", response_model=list[ModelForecast])
async def model_forecast() -> list[ModelForecast]:
    try:
        return [ModelForecast(**night) for night in read_model_forecast()]
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
