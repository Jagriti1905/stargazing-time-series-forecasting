from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_csv(filename: str) -> pd.DataFrame:
    path = PROJECT_ROOT / filename
    if not path.exists():
        raise FileNotFoundError(f"Required model export is missing: {path}")
    return pd.read_csv(path)


def read_historical_rankings() -> pd.DataFrame:
    frame = _read_csv("historical_night_rankings.csv")
    required = {"date", "stargazing_score", "category"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Historical rankings missing columns: {sorted(missing)}")
    frame["date"] = pd.to_datetime(frame["date"]).dt.date
    frame["stargazing_score"] = pd.to_numeric(frame["stargazing_score"], errors="coerce")
    return frame.dropna(subset=["date", "stargazing_score"]).sort_values("date")


def read_model_comparison() -> list[dict]:
    frame = _read_csv("model_comparison.csv")
    required = {"Model", "RMSE", "MAE", "MAPE_percent", "sMAPE_percent"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Model comparison missing columns: {sorted(missing)}")
    return [
        {
            "model": row.Model,
            "rmse": round(float(row.RMSE), 3),
            "mae": round(float(row.MAE), 3),
            "mape_percent": round(float(row.MAPE_percent), 3),
            "smape_percent": round(float(row.sMAPE_percent), 3),
        }
        for row in frame.itertuples()
    ]


def read_model_forecast() -> list[dict]:
    frame = _read_csv("next_7_day_model_forecast.csv")
    required = {"date", "selected_model_forecast", "category"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Model forecast missing columns: {sorted(missing)}")
    frame["date"] = pd.to_datetime(frame["date"]).dt.date
    frame["selected_model_forecast"] = pd.to_numeric(
        frame["selected_model_forecast"], errors="coerce"
    ).clip(0, 100)
    return [
        {
            "date": row.date,
            "score": round(float(row.selected_model_forecast), 1),
            "category": row.category,
        }
        for row in frame.dropna(subset=["date", "selected_model_forecast"]).itertuples()
    ]


def historical_summary() -> dict:
    frame = read_historical_rankings()
    return {
        "observations": int(len(frame)),
        "from_date": frame["date"].min(),
        "to_date": frame["date"].max(),
        "average_score": round(float(frame["stargazing_score"].mean()), 1),
        "best_score": round(float(frame["stargazing_score"].max()), 1),
    }
