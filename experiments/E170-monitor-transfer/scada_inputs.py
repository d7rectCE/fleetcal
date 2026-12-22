"""Почасовые прогнозы E03 для двух фиксированных панелей из пяти турбин."""

import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

SOURCE = Path(__file__).resolve().parents[1] / "E03-scada-residuals" / "results"
TURBINES = {"Kelmarsh": range(1, 6), "Penmanshiel": range(11, 16)}
# Fixed fit on 2019. The E03 r_* and loss_* columns include model selection on 2021.
PREDICTION = "prediction_healthy_soft_ridge_spline"
LAGS = ["lag_power_pu", "lag_wind", "lag_change", "lag_sd"]
COLUMNS = [
    "utc_hour",
    "target_year",
    "forecast_nominal_utc",
    "fact_nominal_utc",
    "telemetry",
    "valid_samples",
    "power_pu",
    "wind",
    "wind_sd",
    *LAGS,
    PREDICTION,
]


def _read(name: str, expected_hash: str, grid: pd.DatetimeIndex) -> tuple[np.ndarray, dict]:
    raw = (SOURCE / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_hash:
        raise ValueError(f"{name}: E03 SHA-256 mismatch")
    frame = pd.read_csv(io.BytesIO(raw), compression="gzip", usecols=COLUMNS)
    frame = frame.loc[frame.target_year.between(2020, 2022)]
    for column, offset in (("utc_hour", 0), ("forecast_nominal_utc", 0), ("fact_nominal_utc", 1)):
        stamps = pd.DatetimeIndex(pd.to_datetime(frame[column], utc=True))
        if not np.array_equal(stamps, grid + pd.Timedelta(hours=offset)):
            raise ValueError(f"{name}: invalid {column} grid")
    if not np.array_equal(grid.year, frame.target_year):
        raise ValueError(f"{name}: target years inconsistent with UTC")

    # E03 constructs all lags within each year, before applying any availability filter.
    by_year = frame.groupby("target_year")
    previous = by_year[["power_pu", "wind", "wind_sd"]].shift(1)
    change = previous.wind - by_year.wind.shift(2)
    for lag, value in zip(LAGS, (previous.power_pu, previous.wind, change, previous.wind_sd), strict=True):
        # E03 stored nine significant digits. Subtracting two rounded winds adds roundoff.
        if not np.allclose(frame[lag], value, atol=2e-7 if lag == "lag_change" else 0, rtol=0, equal_nan=True):
            raise ValueError(f"{name}: {lag} disagrees with prior observations")
    ok = np.isfinite(frame[["power_pu", *LAGS]].to_numpy()).all(axis=1)
    if frame.telemetry.dtype != np.bool_ or not np.array_equal(ok, frame.telemetry):
        raise ValueError(f"{name}: invalid telemetry indicator")
    if np.any(frame.valid_samples[ok] < 5) or not np.isfinite(frame[PREDICTION][ok]).all():
        raise ValueError(f"{name}: incomplete target or forecast on eligible rows")
    deviation = np.abs(frame.power_pu.to_numpy() - frame[PREDICTION].to_numpy())
    return np.where(ok, deviation, np.nan), {"sha256": digest, "available_hours": int(ok.sum())}


def load_scada(site: str) -> tuple[np.ndarray, np.ndarray, list[str], dict]:
    """Return nominal fact times in UTC, absolute forecast errors, addresses and coverage.

    Selection uses target-hour years. Each retained fact arrives nominally one hour
    after forecast issue. No outage or health labels enter this selection.
    """
    if site not in TURBINES:
        raise ValueError(f"Unknown E03 panel: {site}")
    raw = (SOURCE / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    if manifest["split"]["train"] != 2019:
        raise ValueError("Expected fixed E03 training year 2019")
    grid = pd.date_range("2020-01-01", "2023-01-01", inclusive="left", freq="h", tz="UTC")
    names = [f"{site}_{i:02}" for i in TURBINES[site]]
    files, columns = {}, []
    for name in names:
        filename = f"{name}.csv.gz"
        values, files[filename] = _read(filename, manifest["results_sha256"][filename], grid)
        columns.append(values)
    deviations = np.column_stack(columns)
    selected = np.flatnonzero(np.isfinite(deviations).all(axis=1))
    if not len(selected):
        raise ValueError(f"{site}: no shared observations")
    times = (grid[selected] + pd.Timedelta(hours=1)).tz_localize(None).to_numpy(dtype="datetime64[s]")
    missing_between = np.diff(selected) - 1
    meta = {
        "site": site,
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "files": files,
        "prediction": PREDICTION,
        "train_year": 2019,
        "calendar_hours": len(grid),
        "excluded_hours": len(grid) - len(selected),
        "common_hours": len(selected),
        "gap_count": int(np.count_nonzero(missing_between)),
        "max_gap_missing_hours": int(missing_between.max(initial=0)),
        "internal_missing_hours": int(missing_between.sum()),
        "leading_missing_hours": int(selected[0]),
        "trailing_missing_hours": int(len(grid) - 1 - selected[-1]),
        "first_fact_utc": str(times[0]),
        "last_fact_utc": str(times[-1]),
    }
    return times, deviations[selected], names, meta
