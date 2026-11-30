"""Read Greenbyte telemetry and events while preserving the UTC time grid."""

import re
from pathlib import PurePosixPath

import numpy as np
import pandas as pd

TIME = "# Date and time"
WIND = "Wind speed (m/s)"
POWER = "Power (kW)"
POWER_LIMIT = r"curtail|derat|power limit|reduced power"
INACTIVE = r"outage|standby|maintenance|grid loss"
HOURS_PER_WINDOW = 720
POWER_FEATURES = ["lag_wind", "lag_change", "lag_sd"]


def power_basis(values):
    wind = values[:, :1]
    knots = np.array([3, 6, 9, 12, 15, 20, 25])
    return np.column_stack((values, np.maximum(wind - knots, 0)))


def fit_ridge_spline(train):
    x = power_basis(train[POWER_FEATURES].to_numpy())
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    normalized = (x - center) / scale
    y = train["power_pu"].to_numpy()
    mean = float(y.mean())
    gram = normalized.T @ normalized + np.eye(normalized.shape[1]) * (0.01 * len(x))
    coefficients = np.linalg.solve(gram, normalized.T @ (y - mean))
    return center, scale, coefficients, mean


def predict_ridge_spline(frame, fit):
    center, scale, coefficients, mean = fit
    normalized = (power_basis(frame[POWER_FEATURES].to_numpy()) - center) / scale
    nonlinear = normalized @ coefficients + mean
    return nonlinear.clip(0, 1.15)


def member_index(archive, farm):
    pattern = re.compile(rf"(Turbine_Data|Status)_{re.escape(farm)}_0*(\d+)_.*\.csv$", re.IGNORECASE)
    members = {}
    for entry in archive.namelist():
        match = pattern.fullmatch(PurePosixPath(entry).name)
        if match:
            key = match[1].casefold(), int(match[2])
            if key in members:
                raise ValueError(f"{archive.filename}: multiple members for {key}")
            members[key] = entry
    return members


def read_member(archive, name, header, columns):
    with archive.open(name) as stream:
        utc = False
        for skipped, line in enumerate(stream):
            value = line.decode("utf-8-sig", errors="replace").strip()
            if value.casefold() == "# time zone: utc":
                utc = True
            if value.startswith((header + ",", f'"{header}",')):
                break
            if skipped == 40:
                raise ValueError(f"{name}: header not found")
        else:
            raise ValueError(f"{name}: empty export")
        if not utc:
            raise ValueError(f"{name}: export does not explicitly declare UTC")
        stream.seek(0)
        return pd.read_csv(
            stream,
            skiprows=skipped,
            usecols=columns,
            encoding="utf-8-sig",
            encoding_errors="replace",
            low_memory=False,
        )


def hourly_telemetry(raw, year, rated_kw):
    start = pd.Timestamp(year, 1, 1, tz="UTC")
    end = pd.Timestamp(year + 1, 1, 1, tz="UTC")
    times = pd.to_datetime(raw[TIME], format="mixed", utc=True, errors="coerce")
    in_year = times.ge(start) & times.lt(end)
    on_grid = times.eq(times.dt.floor("10min"))
    data = pd.DataFrame(
        {
            "wind": pd.to_numeric(raw[WIND], errors="coerce"),
            "power": pd.to_numeric(raw[POWER], errors="coerce"),
        },
    ).loc[in_year & on_grid]
    data.index = pd.DatetimeIndex(times.loc[data.index])

    duplicates = int(data.index.duplicated().sum())
    data = data.reset_index().drop_duplicates().set_index(TIME)
    conflicting = data.index.duplicated(keep=False)
    conflict_times = data.index[conflicting].nunique()
    data = data.loc[~conflicting]

    valid = data["wind"].between(0, 60) & data["power"].between(-0.1 * rated_kw, 1.15 * rated_kw)
    valid_samples = data.loc[valid].resample("1h")
    hourly = valid_samples.agg(
        valid_samples=("power", "size"), wind=("wind", "mean"), wind_sd=("wind", "std"), power_kw=("power", "mean")
    ).reindex(pd.date_range(start, end, freq="1h", inclusive="left", name="utc_hour"))
    hourly["valid_samples"] = hourly["valid_samples"].fillna(0).astype("int8")
    hourly.loc[hourly["valid_samples"] < 5, ["wind", "wind_sd", "power_kw"]] = np.nan
    audit = {
        "input_rows": len(raw),
        "invalid_time": int(times.isna().sum()),
        "offgrid": int((in_year & ~on_grid).sum()),
        "out_of_year": int((times.notna() & ~in_year).sum()),
        "duplicate_rows": duplicates,
        "conflicting_times": int(conflict_times),
        "range_or_missing_rows": int((~valid).sum()),
    }
    return hourly, audit


def status_intervals(raw):
    start = pd.to_datetime(raw["Timestamp start"], format="mixed", utc=True, errors="coerce")
    end = pd.to_datetime(raw["Timestamp end"], format="mixed", utc=True, errors="coerce")
    labels = raw["Status"].astype("string").str.casefold()
    stop = labels.str.contains("stop", na=False)
    warnings = labels.str.contains("warning", na=False)
    inactive = raw["IEC category"].astype("string").str.contains(INACTIVE, case=False, regex=True, na=False)
    limited = raw["Message"].astype("string").str.contains(POWER_LIMIT, case=False, regex=True, na=False)
    soft = stop | inactive | limited
    positive_duration = end.gt(start)
    uncertain_stop = stop & ~positive_duration
    fallback_end = (start + pd.Timedelta(seconds=1)).where(~uncertain_stop, start + pd.Timedelta(hours=24))
    supported = start.notna() & (soft | warnings)
    intervals = pd.DataFrame(
        {
            "start": start,
            "end": end.where(positive_duration, fallback_end),
            "soft": soft,
            "warning": warnings,
        },
    ).loc[supported]
    audit = {
        "event_rows": len(raw),
        "event_unparsed_start": int(start.isna().sum()),
        "event_relevant": int(supported.sum()),
        "event_relevant_without_valid_end": int((supported & ~positive_duration).sum()),
        "stop_without_valid_end": int((supported & uncertain_stop).sum()),
    }
    return intervals, audit


def event_mask(index, intervals):
    begin = index.searchsorted(intervals["start"].dt.floor("1h").array)
    end = index.searchsorted(intervals["end"].dt.ceil("1h").array)
    mask = np.zeros(len(index) + 1, dtype=int)
    np.add.at(mask, begin, 1)
    np.add.at(mask, end, -1)
    return mask[:-1].cumsum() > 0


def prepare_features(hourly, events, rated_kw):
    frame = hourly.copy()
    frame["power_pu"] = frame["power_kw"] / rated_kw
    frame["lag_power_pu"] = frame["power_pu"].shift()
    frame["lag_wind"] = frame["wind"].shift()
    frame["lag_change"] = frame["wind"].diff().shift()
    frame["lag_sd"] = frame["wind_sd"].shift()
    frame["soft_event"] = event_mask(frame.index, events.loc[events["soft"]])
    frame["warning_event"] = event_mask(frame.index, events.loc[events["warning"]])
    frame["telemetry"] = np.isfinite(
        frame[["power_pu", "lag_power_pu", "lag_wind", "lag_change", "lag_sd"]].to_numpy()
    ).all(axis=1)
    soft = frame["soft_event"]
    strict = soft | frame["warning_event"]
    frame["healthy_soft"] = frame["telemetry"] & ~(soft | soft.shift(fill_value=True) | soft.shift(2, fill_value=True))
    frame["healthy_strict"] = frame["telemetry"] & ~(
        strict | strict.shift(fill_value=True) | strict.shift(2, fill_value=True)
    )
    return frame


def count_windows(mask, width=HOURS_PER_WINDOW):
    number = len(mask) // width
    availability = np.asarray(mask[: number * width], dtype=bool).reshape(number, width).sum(axis=1)
    return int((availability >= np.ceil(0.95 * width)).sum()), int((availability == width).sum())
