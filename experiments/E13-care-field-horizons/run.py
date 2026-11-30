"""Chronological fixed-horizon calibration on the held-out CARE wind farm C."""

import argparse
import hashlib
import json
import platform
import sys
from math import ceil
from time import perf_counter

import numpy as np
import pandas as pd
from prepare import CHANNELS, EXOGENOUS, INPUT, ROOT, SOURCE, event_index

from fleetcal import PeriodCalibration, PeriodMonitor

sys.path.insert(0, str(SOURCE))
from replay import DETECTORS, fit_norm, score

FIT_HOURS = 90 * 24
HORIZONS = (168, 720)
HISTORY_DAYS = (90, 180, 270)
MODES = ("overall", "context")
LEVELS = (0.0005, 0.05 / 3, 0.05, 0.10)
SCOPES = ("power", "gearbox_oil", "hydraulic_oil", "joint_max")
VALID_DECISIONS = {"alarm", "no_alarm"}
HOUR = pd.Timedelta(hours=1)


def load_hourly(meta):
    path = INPUT / f"{meta.event_id}.csv.gz"
    provenance = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != provenance["sha256"]:
            raise ValueError(f"Episode {meta.event_id}: feature subset checksum mismatch")
    data = pd.read_csv(path, parse_dates=["time_stamp"]).set_index("time_stamp")
    if len(data) != provenance["rows"] or not data.index.is_unique or not data.index.is_monotonic_increasing:
        raise ValueError(f"Episode {meta.event_id}: invalid time grid or projection length")
    if data.asset_id.nunique() != 1 or int(data.asset_id.iloc[0]) != meta.asset_id:
        raise ValueError(f"Episode {meta.event_id}: asset mismatch")
    onset, end = pd.Timestamp(meta.event_start), pd.Timestamp(meta.event_end)
    for instant, row_id in ((onset, meta.event_start_id), (end, meta.event_end_id)):
        if instant not in data.index or data.loc[instant, "id"] != row_id:
            raise ValueError(f"Episode {meta.event_id}: label time disagrees with row ID")
    prediction = data.train_test.eq("prediction")
    start = data.index[prediction][0]
    if not (data.loc[data.index < start, "train_test"].eq("train").all() and prediction.loc[start:].all()):
        raise ValueError(f"Episode {meta.event_id}: train and prediction roles overlap")
    tick = pd.Timedelta(minutes=10)
    if ((data.index - start) % tick != pd.Timedelta(0)).any():
        raise ValueError(f"Episode {meta.event_id}: off-grid measurements")

    # Historical state is known for training; the live path uses measurements only.
    values = data.loc[:, [*CHANNELS, *EXOGENOUS]].where(prediction | data.status_type_id.eq(0), axis=0)
    hourly = values.resample("h", origin=start)
    frame = hourly.mean().where(hourly.count() >= 3)
    begin = start - HOUR * ((start - data.index[0]) // HOUR)
    complete_prediction_hours = (data.index[-1] + pd.Timedelta(minutes=10) - start) // HOUR
    grid = pd.date_range(begin, start + complete_prediction_hours * HOUR, freq="h", inclusive="left")
    return frame.reindex(grid), int((start - begin) // HOUR), onset, end


def lagged_context(frame, channels, exogenous):
    wind = frame[exogenous[0]].shift(1).to_numpy()
    ambient = frame[exogenous[1]].shift(1).to_numpy()
    load = frame[channels[0]].shift(1).rolling(6, min_periods=4).mean().to_numpy()
    return np.column_stack((wind, ambient, load))


def residuals(frame, fit_stop, *, channels=CHANNELS, exogenous=EXOGENOUS):
    targets = frame.loc[:, list(channels)].to_numpy()
    power = targets[:, 0]
    context = lagged_context(frame, channels, exogenous)
    wind = context[:, 0]
    observed = np.isfinite(targets).all(axis=1) & np.isfinite(context).all(axis=1)
    train = observed.copy()
    train[fit_stop:] = False
    if train.sum() < ceil(0.60 * FIT_HOURS):
        return None, int(train.sum())

    center = np.median(targets[train], axis=0)
    conditioned = np.tile(center, (len(targets), 1))
    wind_bin = np.searchsorted([4, 7, 10, 13], wind, side="right")
    for group in range(5):
        mask = train & (wind_bin == group)
        count = int(mask.sum())
        if count >= 24:
            weight = count / (count + 150)
            conditioned[wind_bin == group, 0] += weight * (np.median(power[mask]) - center[0])

    weather = context[:, 1:]
    scale = np.maximum(weather[train].std(axis=0), 1e-12)
    design = np.column_stack((np.ones(len(weather)), (weather - weather[train].mean(axis=0)) / scale))
    sample = design[train]
    penalty = np.diag([0, 10, 10])
    beta = np.linalg.solve(sample.T @ sample + penalty, sample.T @ targets[train, 1:])
    conditioned[:, 1:] = design @ beta

    centers = (center, conditioned)
    return {
        mode: np.where(observed[:, None], targets - baseline, np.nan)
        for mode, baseline in zip(MODES, centers, strict=True)
    }, int(train.sum())


def cusum_limit(norm, horizon):
    highest = (255 / 256 - norm.rank_center) / norm.rank_spread
    limit = 0.0
    for _ in range(horizon):
        limit = max(0.0, limit + highest - 0.10)
    return limit


def paths_for(norms, values, first, horizon):
    block = values[first : first + horizon]
    hours = np.zeros(horizon, dtype=int)
    local = np.stack([score(n, x, hours) for n, x in zip(norms, block.T, strict=True)])
    return np.concatenate((local, local.max(axis=0, keepdims=True)))


def decision(bank, path, horizon, minimum, level, maximum):
    calibration = PeriodCalibration(
        bank, horizon=horizon, level=level, minimum_observations=minimum, score_upper_bound=maximum
    )
    monitor = PeriodMonitor(calibration)
    for value in path:
        monitor.observe(value if np.isfinite(value) else None)
    return monitor.result()


def episode(meta):
    started = perf_counter()
    frame, split, onset, end = load_hourly(meta)
    loaded = perf_counter()
    signals, fit_observations = residuals(frame, FIT_HOURS) if split >= FIT_HOURS else (None, 0)
    norms = {
        mode: [
            fit_norm(channel[:FIT_HOURS], np.zeros(len(channel[:FIT_HOURS]), dtype=int), False) for channel in array.T
        ]
        for mode, array in (signals or {}).items()
    }
    fitted = perf_counter()
    rows, coverage = [], []
    for horizon in HORIZONS:
        future_starts = list(range(split, len(frame) - horizon + 1, horizon))
        minimum = ceil(horizon * 0.60)
        history_starts = list(range(split - horizon, max(FIT_HOURS, split - HISTORY_DAYS[-1] * 24) - 1, -horizon))
        common = np.isfinite(next(iter(signals.values()))).all(axis=1) if signals else np.zeros(len(frame), dtype=bool)
        history_valid = [first for first in history_starts if common[first : first + horizon].sum() >= minimum]
        for days in HISTORY_DAYS:
            earliest = split - days * 24
            coverage.append(
                {
                    "episode": int(meta.event_id),
                    "asset": int(meta.asset_id),
                    "label": meta.event_label,
                    "horizon": horizon,
                    "history_days": days,
                    "fit_observations": fit_observations,
                    "prediction_hours": len(frame) - split,
                    "full_blocks": len(future_starts),
                    "eligible_blocks": sum(common[first : first + horizon].sum() >= minimum for first in future_starts),
                    "bank": sum(first >= earliest for first in history_valid),
                }
            )
        for mode in MODES:
            if mode in norms:
                model = norms[mode]
                limits = [cusum_limit(norm, horizon) for norm in model]
                limits.append(max(limits))
                history = {
                    first: paths_for(model, signals[mode], first, horizon).max(axis=-1) for first in history_valid
                }
                test = {first: paths_for(model, signals[mode], first, horizon) for first in future_starts}
            else:
                limits = [None] * len(SCOPES)
                history = {}
                empty = np.full((len(SCOPES), len(DETECTORS), horizon), -np.inf)
                test = dict.fromkeys(future_starts, empty)
            for days in HISTORY_DAYS:
                bank = np.array([peaks for first, peaks in history.items() if first >= split - days * 24])
                bank = bank.reshape(-1, len(SCOPES), len(DETECTORS))
                for s, scope in enumerate(SCOPES):
                    for d, detector in enumerate(DETECTORS):
                        limit = limits[s] if detector == "rank_cusum" else None
                        for level in LEVELS:
                            for first, future in test.items():
                                output = decision(bank[:, s, d], future[s, d], horizon, minimum, level, limit)
                                status = output.status if mode in norms else "insufficient_fit"
                                start = frame.index[first]
                                alarm_time = start + (output.alarm_at or 0) * HOUR
                                delay = (alarm_time - onset) / HOUR if output.alarm_at is not None else None
                                rows.append(
                                    {
                                        "episode": int(meta.event_id),
                                        "asset": int(meta.asset_id),
                                        "label": meta.event_label,
                                        "mode": mode,
                                        "scope": scope,
                                        "detector": detector,
                                        "level": level,
                                        "horizon": horizon,
                                        "history_days": days,
                                        "block_start": start,
                                        "status": status,
                                        "bank": output.calibration_periods,
                                        "measured": output.observations,
                                        "tail": output.tail,
                                        "alarm_at": output.alarm_at,
                                        "delay_hours": delay,
                                        "pre_event": delay is not None and alarm_time < onset,
                                        "during_event": delay is not None and onset <= alarm_time <= end,
                                        "post_event": delay is not None and alarm_time > end,
                                    }
                                )
    return (
        rows,
        coverage,
        {
            "episode": int(meta.event_id),
            "read_seconds": loaded - started,
            "fit_seconds": fitted - loaded,
            "replay_seconds": perf_counter() - fitted,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    labels = event_index()
    if args.smoke:
        labels = labels.iloc[:3]
    rows, coverage, timings = [], [], []
    for meta in labels.itertuples(index=False):
        result, included, elapsed = episode(meta)
        rows.extend(result)
        coverage.extend(included)
        timings.append(elapsed)
        print(json.dumps(elapsed), flush=True)
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        pd.DataFrame(rows).to_csv(out / "decisions.csv", index=False)
        pd.DataFrame(coverage).to_csv(out / "coverage.csv", index=False)
        provenance = {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "episodes": timings,
        }
        (out / "runtime.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} decisions, {len(coverage)} coverage rows", flush=True)


if __name__ == "__main__":
    main()
