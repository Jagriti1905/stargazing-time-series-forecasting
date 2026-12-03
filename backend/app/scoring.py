import numpy as np
import pandas as pd


def add_suitability_score(frame: pd.DataFrame) -> pd.DataFrame:
    """Apply the notebook's documented 70/20/10 score to astronomical-night rows."""
    scored = frame.copy()
    cloud_suitability = 100 - scored["cloud_cover"].clip(0, 100)
    precipitation_suitability = 100 * (
        1 - (scored["precipitation_mm"].clip(lower=0) / 2).clip(upper=1)
    )
    moon_darkness_suitability = 100 * (1 - scored["moon_illumination"].clip(0, 1))
    scored["score"] = (
        0.70 * cloud_suitability
        + 0.20 * precipitation_suitability
        + 0.10 * moon_darkness_suitability
    ).clip(0, 100)
    return scored


def categorize_scores(scores: pd.Series) -> pd.Series:
    if scores.empty:
        return pd.Series(dtype=str)
    lower = scores.quantile(1 / 3)
    upper = scores.quantile(2 / 3)
    return np.where(
        scores >= upper,
        "Best relative night",
        np.where(scores <= lower, "Least suitable relative night", "Moderate relative night"),
    )
