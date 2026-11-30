"""Frozen SCADA inputs, checked River replay and independent null paths."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from river.drift import PageHinkley
from scipy import signal, stats

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E26-wind-forward-transfer"))
sys.path.insert(0, str(ROOT.parent / "E48-metropt-pressure-native"))
from replay import continuous_score, stock_replay
from source import E03, PREDICTION, load_forward_year, load_frozen_forecast, load_manifest, predict_ridge_spline
from source import ROOT as E26

WARM = 168
HOURS = 24
SEEDS = (75700, 75701)


def field_data(turbine=1):
    farm = "Kelmarsh"
    older = load_manifest(E03)[farm]
    forward = load_manifest(E26)[farm]
    _, ridge, _, _, checks = load_frozen_forecast(farm, turbine)
    history = pd.read_csv(
        E03 / "results" / f"Kelmarsh_{turbine:02d}.csv.gz", index_col="utc_hour", parse_dates=["utc_hour"]
    )
    fields = ["power_pu", "lag_wind", "healthy_soft", "soft_event", PREDICTION]
    frames = [history.loc["2019":"2022", fields]]
    for year, spec in forward["files"].items():
        projection, _, audit = load_forward_year(
            farm, [turbine], int(year), older["rated_kw"], spec, reconstruct_export=True
        )[turbine]
        projection[PREDICTION] = predict_ridge_spline(projection, ridge)
        frames.append(projection[fields])
        checks[year] = audit["archive"]
    frame = pd.concat(frames, verify_integrity=True)
    frame.index += pd.Timedelta(hours=1)
    frame = frame.loc["2020":"2024"].copy()
    expected = pd.date_range("2020-01-01", "2025-01-01", inclusive="left", freq="h", tz="UTC")
    if not frame.index.equals(expected.as_unit(frame.index.unit)):
        raise ValueError("unexpected fact-time grid")
    frame["signed"] = 100 * (frame.power_pu - frame[PREDICTION])
    frame["loss"] = frame.signed.abs()
    fit = frame.loc["2020"].loc[lambda x: x.healthy_soft & x.loss.notna()]
    global_med, global_hi = fit.loss.quantile([0.5, 0.9])
    bins = np.digitize(frame.lag_wind, [4, 7, 10, 13])
    med = np.full(len(frame), global_med)
    high = np.full(len(frame), global_hi)
    for group in range(5):
        subset = fit.loss[np.digitize(fit.lag_wind, [4, 7, 10, 13]) == group]
        if len(subset) >= 80:
            med[bins == group], high[bins == group] = subset.quantile([0.5, 0.9])
    frame["transformed"] = (frame.loss - med) * max(1, global_hi - global_med) / np.maximum(1, high - med)
    frame["excess6"] = (frame.loss - med).rolling(6, min_periods=6).mean()
    frame["raw6"] = frame.loss.rolling(6, min_periods=6).mean()
    frame["corridor"] = (frame.loss - global_hi).clip(lower=0)
    frame["upper"] = high
    return frame, checks


def native_flags(series, threshold=50):
    values = series.to_numpy()
    if threshold == 50:
        score, flags, _, _ = stock_replay(values)
    else:
        stock = PageHinkley(threshold=threshold)
        score, flags = continuous_score(values, stock.min_instances, stock.delta, threshold, stock.alpha)
        original = []
        for i in np.flatnonzero(np.isfinite(values)):
            stock.update(values[i])
            if stock.drift_detected:
                original.append(i)
        np.testing.assert_array_equal(original, np.flatnonzero(flags))
    return pd.Series(score[flags], index=series.index[flags], name="score")


def fitted_null(frame):
    signed = frame.loc["2020", "signed"].where(frame.loc["2020", "healthy_soft"])
    return fit_signed_ar(signed)


def fit_signed_ar(signed):
    center = signed.mean()
    pairs = pd.concat([signed.shift() - center, signed - center], axis=1).dropna().to_numpy()
    lag, now = pairs.T
    coef = float(lag @ now / (lag @ lag))
    if abs(coef) >= 1:
        raise ValueError("stationary AR fit required")
    df, _, scale = stats.t.fit(now - coef * lag, floc=0)
    return float(center), coef, float(df), float(scale)


def simulate(rng, size, parameters, multiplier=1.0, hours=HOURS):
    center, coef, df, scale = parameters
    noise = rng.standard_t(df, (size, WARM + hours)) * scale
    paths = abs(center + signal.lfilter([1], [1, -coef], noise, axis=1))
    paths[:, WARM:] *= multiplier
    days = []
    for values in paths:
        scores, flags = continuous_score(values, 30, 0.005, 50.0, 0.9999)
        days.append(scores[WARM:][flags[WARM:]].tolist())
    return days
