from datetime import date

from pydantic import BaseModel, Field


class ForecastNight(BaseModel):
    date: date
    score: float = Field(ge=0, le=100)
    category: str
    night_hours: int
    cloud_cover: float | None = None
    precipitation_mm: float | None = None
    visibility_km: float | None = None
    precipitation_probability: float | None = None
    moon_illumination: float | None = None


class ForecastResponse(BaseModel):
    location: str
    timezone: str
    generated_at: str
    nights: list[ForecastNight]


class PreviousWeekNight(ForecastNight):
    temperature_c: float | None = None
    wind_speed_ms: float | None = None


class PreviousWeekResponse(BaseModel):
    location: str
    timezone: str
    from_date: date
    to_date: date
    nights: list[PreviousWeekNight]


class HistoricalSummary(BaseModel):
    observations: int
    from_date: date
    to_date: date
    average_score: float
    best_score: float


class ModelMetric(BaseModel):
    model: str
    rmse: float
    mae: float
    mape_percent: float
    smape_percent: float


class ModelForecast(BaseModel):
    date: date
    score: float = Field(ge=0, le=100)
    category: str


class HealthResponse(BaseModel):
    status: str
    service: str
