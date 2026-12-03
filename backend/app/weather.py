from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
import pandas as pd

from .astronomy import add_astronomy
from .config import settings
from .scoring import add_suitability_score, categorize_scores


async def fetch_live_nights() -> list[dict]:
    params = {
        "latitude": settings.latitude,
        "longitude": settings.longitude,
        "hourly": (
            "cloud_cover,precipitation,precipitation_probability,visibility,"
            "temperature_2m,wind_speed_10m"
        ),
        "timezone": settings.timezone,
        "forecast_days": 7,
        "wind_speed_unit": "ms",
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(settings.open_meteo_forecast_url, params=params)
        response.raise_for_status()
        payload = response.json()

    hourly = payload.get("hourly")
    if not hourly or "time" not in hourly:
        raise ValueError("Open-Meteo returned an unexpected hourly forecast payload.")

    frame = pd.DataFrame(
        {
            "datetime_local": pd.to_datetime(hourly["time"]),
            "cloud_cover": hourly["cloud_cover"],
            "precipitation_mm": hourly["precipitation"],
            "precipitation_probability": hourly["precipitation_probability"],
            "visibility_km": [value / 1000 for value in hourly["visibility"]],
            "temperature_c": hourly["temperature_2m"],
            "wind_speed_ms": hourly["wind_speed_10m"],
        }
    )
    frame = add_astronomy(frame, settings.timezone)
    frame = frame.loc[frame["is_astronomical_night"]].dropna(
        subset=["cloud_cover", "precipitation_mm", "moon_illumination"]
    )
    frame = add_suitability_score(frame)
    grouped = (
        frame.groupby("local_date")
        .agg(
            score=("score", "mean"),
            night_hours=("score", "count"),
            cloud_cover=("cloud_cover", "mean"),
            precipitation_mm=("precipitation_mm", "sum"),
            visibility_km=("visibility_km", "mean"),
            precipitation_probability=("precipitation_probability", "mean"),
            moon_illumination=("moon_illumination", "mean"),
        )
        .reset_index()
    )
    grouped = grouped.loc[grouped["night_hours"] >= 3].sort_values("local_date")
    grouped["category"] = categorize_scores(grouped["score"])
    return [
        {
            "date": row.local_date,
            "score": round(float(row.score), 1),
            "category": row.category,
            "night_hours": int(row.night_hours),
            "cloud_cover": round(float(row.cloud_cover), 1),
            "precipitation_mm": round(float(row.precipitation_mm), 2),
            "visibility_km": round(float(row.visibility_km), 1),
            "precipitation_probability": round(float(row.precipitation_probability), 1),
            "moon_illumination": round(float(row.moon_illumination), 3),
        }
        for row in grouped.itertuples()
    ]


async def fetch_previous_week_nights() -> dict:
    today = datetime.now(ZoneInfo(settings.timezone)).date()
    start_date = today - timedelta(days=7)
    end_date = today - timedelta(days=1)
    params = {
        "latitude": settings.latitude,
        "longitude": settings.longitude,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "hourly": "cloud_cover,precipitation,visibility,temperature_2m,wind_speed_10m",
        "timezone": settings.timezone,
        "wind_speed_unit": "ms",
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.get(settings.open_meteo_archive_url, params=params)
        response.raise_for_status()
        payload = response.json()

    hourly = payload.get("hourly")
    required = {
        "time",
        "cloud_cover",
        "precipitation",
        "temperature_2m",
        "wind_speed_10m",
    }
    if not hourly or not required.issubset(hourly):
        raise ValueError("Open-Meteo returned an unexpected historical weather payload.")

    visibility = hourly.get("visibility", [None] * len(hourly["time"]))
    frame = pd.DataFrame(
        {
            "datetime_local": pd.to_datetime(hourly["time"]),
            "cloud_cover": hourly["cloud_cover"],
            "precipitation_mm": hourly["precipitation"],
            "visibility_km": pd.to_numeric(visibility, errors="coerce") / 1000,
            "temperature_c": hourly["temperature_2m"],
            "wind_speed_ms": hourly["wind_speed_10m"],
        }
    )
    frame = add_astronomy(frame, settings.timezone)
    frame = frame.loc[frame["is_astronomical_night"]].dropna(
        subset=["cloud_cover", "precipitation_mm", "moon_illumination"]
    )
    frame = add_suitability_score(frame)
    grouped = (
        frame.groupby("local_date")
        .agg(
            score=("score", "mean"),
            night_hours=("score", "count"),
            cloud_cover=("cloud_cover", "mean"),
            precipitation_mm=("precipitation_mm", "sum"),
            visibility_km=("visibility_km", "mean"),
            temperature_c=("temperature_c", "mean"),
            wind_speed_ms=("wind_speed_ms", "mean"),
            moon_illumination=("moon_illumination", "mean"),
        )
        .reset_index()
    )
    grouped = grouped.loc[grouped["night_hours"] >= 3].sort_values("local_date")
    grouped["category"] = categorize_scores(grouped["score"])

    def rounded_or_none(value: float, digits: int) -> float | None:
        return round(float(value), digits) if pd.notna(value) else None

    return {
        "location": settings.location_name,
        "timezone": settings.timezone,
        "from_date": start_date,
        "to_date": end_date,
        "nights": [
            {
                "date": row.local_date,
                "score": round(float(row.score), 1),
                "category": row.category,
                "night_hours": int(row.night_hours),
                "cloud_cover": round(float(row.cloud_cover), 1),
                "precipitation_mm": round(float(row.precipitation_mm), 2),
                "visibility_km": rounded_or_none(row.visibility_km, 1),
                "precipitation_probability": None,
                "moon_illumination": round(float(row.moon_illumination), 3),
                "temperature_c": rounded_or_none(row.temperature_c, 1),
                "wind_speed_ms": rounded_or_none(row.wind_speed_ms, 1),
            }
            for row in grouped.itertuples()
        ],
    }
