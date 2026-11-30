"""Chronological hindcast of period p-values on three NOAA tide gauges."""

import json
import time
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from download import INPUT, STATIONS
from scipy.stats import theilslopes

from fleetcal.period import empirical_tail, strict_threshold

ROOT = Path(__file__).resolve().parent
H, ONSET, REPS = 720, 72, 2048
LEVELS = (0.01, 0.05)
PROFILES = ("raw", "tidal", "calendar", "calendar_trend")
DETECTORS = ("two_sided_cusum", "ewma_absolute", "daily_mean")


def read(station, kind, value):
    tables = []
    for f in sorted(INPUT.glob(f"{station}-[0-9]*-{kind}.csv")):
        frame = pd.read_csv(f, skipinitialspace=True)
        frame.columns = frame.columns.str.strip()
        if kind == "hourly_height":
            frame[value] = frame[value].where(frame["I"].eq(0) & frame["L"].eq(0))
        frame["Date Time"] = pd.to_datetime(frame["Date Time"], utc=True)
        tables.append(frame.set_index("Date Time")[value])
    result = pd.concat(tables)
    if result.index.has_duplicates:
        raise ValueError(f"Duplicate NOAA timestamps for {station}, {kind}")
    return result


def source(station, start_year=2000):
    time = pd.date_range(f"{start_year}-01-01", "2026-01-01", freq="h", inclusive="left", tz="UTC")
    observed = read(station, "hourly_height", "Water Level").reindex(time).to_numpy()
    tide = read(station, "predictions", "Prediction").reindex(time).to_numpy()
    both = np.isfinite(observed) & np.isfinite(tide)
    return time, np.where(both, observed, np.nan), np.where(both, tide, np.nan)


def robust(x):
    if np.isfinite(x).sum() < 48:
        raise ValueError("Insufficient reference for a scale estimate")
    q25, med, q75 = np.nanquantile(x, [0.25, 0.50, 0.75])
    return med, max(1e-8, q75 - q25)


def standardizer(values, months, years, fit, seasonal, detrend):
    slope = 0.0
    if detrend:
        unique = np.unique(years[fit])
        annual = np.array([np.nanmedian(values[fit & (years == y)]) for y in unique])
        valid = np.isfinite(annual)
        if valid.sum() < 4:
            raise ValueError("At least four annual medians are needed for the fixed trend")
        slope = float(theilslopes(annual[valid], unique[valid]).slope)
    trend = slope * (years - years[fit][0] + (months - 1) / 12)
    filtered = values - trend
    center, spread = robust(filtered[fit])
    location, scale = np.full(12, center), np.full(12, spread)
    if seasonal:
        for month in range(1, 13):
            training = filtered[fit & (months == month)]
            if np.isfinite(training).sum() >= 48:
                location[month - 1], scale[month - 1] = robust(training)
    return trend + location[months - 1], scale[months - 1], slope


@nb.njit(cache=True)
def paths(z):
    out = np.full((3, len(z)), -np.inf)
    upper, lower, ewma, current = 0.0, 0.0, 0.0, 0.0
    count = 0
    for t, obs in enumerate(z):
        if np.isfinite(obs):
            upper = max(0.0, upper + obs - 0.25)
            lower = max(0.0, lower - obs - 0.25)
            ewma = 0.9 * ewma + 0.1 * abs(obs)
            out[0, t] = max(upper, lower)
            out[1, t] = ewma
            current += obs
            count += 1
        if t % 24 == 23:
            if count >= 18:
                out[2, t] = abs(current / count)
            current, count = 0.0, 0
    return out


def blocks(values, times, gap=0):
    for start in range(0, len(values) - H + 1, H + gap):
        x = values[start : start + H]
        if np.isfinite(x).sum() >= H * 0.90:
            yield times[start], x


def warm(month):
    return int(4 <= month <= 9)


def boot_windows(values, span, rng):
    accepted = []
    for _ in range(10):
        batch = np.full((REPS, H), np.nan)
        chosen = rng.integers(len(values), size=REPS)
        for hour in range(H):
            batch[:, hour] = values[chosen]
            reset = rng.random(REPS) < 1 / span
            chosen = (chosen + 1) % len(values)
            chosen[reset] = rng.integers(len(values), size=reset.sum())
        accepted.extend(batch[np.isfinite(batch).sum(axis=1) >= 0.90 * H])
        if len(accepted) >= REPS:
            return accepted[:REPS]
    raise ValueError("Stationary bootstrap failed to draw enough valid windows")


def offline(values, times, seasonal, seed):
    start = time.perf_counter_ns()
    rows = [(date, paths(x).max(axis=1)) for date, x in blocks(values, times)]
    group = {
        "whole": np.array([row for _, row in rows]),
        "cold": np.array([row for date, row in rows if not warm(date.month)]).reshape(-1, 3),
        "warm": np.array([row for date, row in rows if warm(date.month)]).reshape(-1, 3),
        "gapped_week": np.array([paths(x).max(axis=1) for _, x in blocks(values, times, gap=168)]),
    }
    if seasonal:
        for span in (24, 168):
            rng = np.random.default_rng(seed + span)
            group[f"stationary_boot_{span}"] = np.array([paths(x).max(axis=1) for x in boot_windows(values, span, rng)])
    return {key: np.sort(x, axis=0) for key, x in group.items()}, (time.perf_counter_ns() - start) / 1e6


def autocorr(x, lag):
    before, after = x[:-lag], x[lag:]
    use = np.isfinite(before) & np.isfinite(after)
    return float(np.corrcoef(before[use], after[use])[0, 1])


def replay(station):
    ticks, water, tide = source(station)
    years, months = ticks.year.to_numpy(), ticks.month.to_numpy()
    learn, cal, evaluation = years < 2007, (years >= 2007) & (years < 2016), years >= 2016
    if np.isfinite(water[learn]).mean() < 0.5 or np.isfinite(water[cal]).mean() < 0.5:
        raise ValueError(f"{station}: insufficient observations in frozen learning/calibration eras")
    _, native_iqr = robust((water - tide)[learn])
    diagnostics, results = [], []
    for profile in PROFILES:
        data = water if profile == "raw" else water - tide
        calendar = profile.startswith("calendar")
        location, spread, slope = standardizer(data, months, years, learn, calendar, profile == "calendar_trend")
        normalized = (data - location) / spread
        bank, elapsed = offline(normalized[cal], ticks[cal], calendar, 202611212211 + int(station))
        diagnostics.append(
            {
                "station": station,
                "profile": profile,
                "slope_m_per_year": slope,
                "offline_ms": elapsed,
                "cal_coverage": np.isfinite(normalized[cal]).mean(),
                "test_coverage": np.isfinite(normalized[evaluation]).mean(),
                **{f"lag_{lag}": autocorr(normalized[cal], lag) for lag in (1, 24, 168)},
                **{f"bank_{key}": len(value) for key, value in bank.items()},
            }
        )
        test_tides = tide[evaluation]
        test_times = ticks[evaluation]
        test_scales = spread[evaluation]
        test = normalized[evaluation]
        for date, current in blocks(test, test_times):
            pos = test_times.get_loc(date)
            ix = slice(pos, pos + H)
            scenarios = {"historical": current, "step": current.copy(), "scale_ramp": current.copy()}
            scenarios["step"][ONSET:] += native_iqr / test_scales[ix][ONSET:]
            anomaly = (water[evaluation][ix] - test_tides[ix]) / test_scales[ix]
            scenarios["scale_ramp"][ONSET:] += anomaly[ONSET:] * np.linspace(0.0, 0.7, H - ONSET)
            for scenario, changed in scenarios.items():
                for detector, trajectory in enumerate(paths(changed)):
                    maximum = trajectory.max()
                    for label, reference in bank.items():
                        if label in ("cold", "warm") and (label == "warm") != bool(warm(date.month)):
                            continue
                        values = reference[:, detector]
                        p = empirical_tail(values, maximum)
                        for q in LEVELS:
                            limit = strict_threshold(values, q)
                            if not np.isfinite(limit):
                                first = None
                            else:
                                events = np.flatnonzero(trajectory > limit)
                                first = int(events[0]) if len(events) else H
                                assert (first < H) == (p <= q)
                            results.append(
                                {
                                    "station": station,
                                    "anchor": str(date),
                                    "phase": warm(date.month),
                                    "profile": profile,
                                    "method": label if label not in ("cold", "warm") else "phase",
                                    "detector": DETECTORS[detector],
                                    "scenario": scenario,
                                    "p": p,
                                    "q": q,
                                    "first": first,
                                    "bank": len(values),
                                }
                            )
    return diagnostics, results


def main():
    manifest = json.loads((INPUT / "manifest.json").read_text(encoding="utf8"))
    if manifest["errors"]:
        raise ValueError("Complete NOAA byte acquisition before the full chronological analysis")
    fixture = np.ones(H)
    assert paths(fixture)[0, -1] == H * 0.75
    assert np.count_nonzero(np.isfinite(paths(fixture)[2])) == H // 24
    timing, results = [], []
    for station in STATIONS:
        t, r = replay(station)
        timing.extend(t)
        results.extend(r)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    pd.DataFrame(timing).to_csv(out / "diagnostics.csv", index=False)
    pd.DataFrame(results).to_csv(out / "field-replay.csv", index=False)
    print(f"Completed {len(results)} chronological outcomes", flush=True)


if __name__ == "__main__":
    main()
