from functools import lru_cache

import numpy as np
import pandas as pd
from skyfield import almanac
from skyfield.api import Topos, load


@lru_cache(maxsize=1)
def _ephemeris():
    timescale = load.timescale()
    eph = load("de421.bsp")
    observer = eph["earth"] + Topos(latitude_degrees=28.5355, longitude_degrees=77.3910)
    return timescale, eph, observer


def add_astronomy(frame: pd.DataFrame, timezone: str) -> pd.DataFrame:
    result = frame.copy()
    local_times = pd.DatetimeIndex(result["datetime_local"]).tz_localize(timezone)
    utc_times = local_times.tz_convert("UTC")
    timescale, eph, observer = _ephemeris()
    times = timescale.utc(
        utc_times.year.to_numpy(),
        utc_times.month.to_numpy(),
        utc_times.day.to_numpy(),
        utc_times.hour.to_numpy(),
        utc_times.minute.to_numpy(),
        utc_times.second.to_numpy(),
    )
    observed = observer.at(times)
    result["sun_alt_deg"] = np.asarray(observed.observe(eph["sun"]).apparent().altaz()[0].degrees)
    result["moon_alt_deg"] = np.asarray(observed.observe(eph["moon"]).apparent().altaz()[0].degrees)
    phase = almanac.moon_phase(eph, times)
    result["moon_illumination"] = (1 - np.cos(phase.radians)) / 2
    result["is_astronomical_night"] = result["sun_alt_deg"] <= -12
    result["local_date"] = local_times.date
    return result
