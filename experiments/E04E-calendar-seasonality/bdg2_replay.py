"""Replay generic seasonality on frozen, non-wind electricity-forecast errors."""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from seasonal_profile import fit_profile

ROOT = Path(__file__).resolve().parent
HORIZON = ROOT.parent / "E04F-reference-and-horizon"
sys.path[:0] = [
    str(HORIZON),
    str(ROOT.parent / "E04-dependent-calibration"),
    str(ROOT.parent / "E04C-fitted-portfolio"),
]
from calibrate import daily_mask_blocks
from horizon_experiment import B, maxima, parameters
from model import fit_null
from portfolio import TAU, observed_paths

INPUT = ROOT / "input" / "electricity_cleaned.csv"
EXPECTED = "b01056f4ceec1992ce019297e674d6d6ecd0240e50a2aaeb6f958c65efdc282d"
PRIMARY_SITES = ("Bear", "Fox", "Panther", "Rat")
BACKUP_SITES = ("Bobcat", "Bull", "Eagle", "Gator")
SITES = (*PRIMARY_SITES, *BACKUP_SITES)
H, Q = 720, 0.01
FIT, PHASE_I = 4368, 8784


def records_for(path):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != EXPECTED:
        raise ValueError("Meter data do not match the frozen BDG2 release")
    header = pd.read_csv(path, nrows=0).columns
    columns = ["timestamp", *(value for value in header[1:] if value.split("_")[0] in SITES)]
    frame = pd.read_csv(path, usecols=columns)
    observed = pd.to_datetime(frame["timestamp"])
    expected = pd.date_range("2016-01-01", "2018-01-01", freq="h", inclusive="left")
    if not expected.equals(pd.DatetimeIndex(observed)):
        raise ValueError("Unexpected localized hourly grid")
    return frame


def paired_power(vector):
    values = np.where(np.isfinite(vector) & (vector > 0), vector, np.nan)
    lagged = np.r_[np.nan, values[:-1]]
    return values, lagged, np.isfinite(values) & np.isfinite(lagged)


def choose(data):
    result = []
    for site in SITES:
        chosen = []
        for meter in sorted(data.columns[data.columns.str.startswith(f"{site}_")]):
            current, prev, pairs = paired_power(data[meter].iloc[:PHASE_I].to_numpy(dtype=float))
            if (
                pairs[:FIT].mean() >= 0.85
                and pairs[FIT:].mean() >= 0.85
                and np.nanstd(current[:FIT]) > 0
                and np.nanstd(prev[:FIT]) > 0
            ):
                chosen.append(meter)
            if len(chosen) == 2:
                break
        if len(chosen) == 2:
            result.extend(chosen)
        else:
            print(f"{site}: insufficient 2016 coverage for two meters", flush=True)
        if len(result) == 8:
            return result
    raise ValueError("Insufficient eligible 2016 meters in the declared sites")


def fixed_error(vector):
    target, lag, allowed = paired_power(vector)
    train = allowed[:FIT]
    design = np.column_stack((np.ones(train.sum()), lag[:FIT][train]))
    coefficients = np.linalg.lstsq(design, target[:FIT][train], rcond=None)[0]
    prediction = coefficients[0] + coefficients[1] * lag
    return np.where(allowed, target - prediction, np.nan)


def interval_score(y, low, high):
    return np.nanmean(high - low + 20 * (np.maximum(low - y, 0) + np.maximum(y - high, 0)))


def evaluate(meter, errors, index):
    # Monday 00:00 is zero of the repeating weekly cycle in this local calendar.
    ticks = np.arange(len(errors), dtype=np.int64) + 96
    ref = errors[FIT:PHASE_I]
    outcome = errors[PHASE_I:]
    ref_ticks, monitor_ticks = ticks[FIT:PHASE_I], ticks[PHASE_I:]
    center = np.nanmedian(ref)
    active = np.isfinite(ref)
    counts = []
    replay = []
    for i, (label, periods) in enumerate((("constant", ()), ("calendar", (24, 168)))):
        profile = fit_profile(ref_ticks, ref, allowed_periods=periods)
        transformed = profile.apply(ref_ticks, ref)
        bounds = np.quantile(transformed[active], [0.05, 0.95])
        locations, spread = profile.parameters(monitor_ticks)
        low, high = locations + spread * bounds[0], locations + spread * bounds[1]
        observed = np.isfinite(outcome)
        score = interval_score(outcome, np.where(observed, low, np.nan), np.where(observed, high, np.nan))
        valid_hits = (low[observed] <= outcome[observed]) & (outcome[observed] <= high[observed])
        q90 = np.quantile(np.abs(transformed[active]), 0.9) * spread
        deviation = np.abs(outcome[observed] - locations[observed]) - q90[observed]
        counts.append(
            {
                "meter": meter,
                "site": meter.split("_")[0],
                "profile": label,
                "location": "+".join(map(str, profile.location_periods)),
                "scale": "+".join(map(str, profile.scale_periods)),
                "hours": int(observed.sum()),
                "interval_score90": score,
                "coverage90": float(valid_hits.mean()),
                "pinball90_absolute_deviation": float(np.maximum(0.9 * deviation, -0.1 * deviation).mean()),
            }
        )
        start_hour = int(monitor_ticks[0] % 24)
        fitted = fit_null(transformed, int(ref_ticks[0] % 24), garch=True)
        ordered = np.sort(np.abs(transformed[active]))
        mask_bank = daily_mask_blocks(active, int(ref_ticks[0] % 24))
        rng = np.random.default_rng(np.random.SeedSequence([202611212401, index, i]))
        bootstrap = maxima(parameters(fitted), ordered, mask_bank, start_hour, np.array([H]), B, rng.integers(2**32))
        threshold = np.sort(bootstrap[:, 0])[-int(np.floor(Q * (B + 1)))]
        for period, begin in enumerate(range(0, len(outcome) - H + 1, H)):
            series = outcome[begin : begin + H]
            hours = monitor_ticks[begin : begin + H]
            for mode in ("proxy_null", "injected_scale"):
                current = series.copy()
                if mode == "injected_scale":
                    current[TAU:] = center + 1.5 * (current[TAU:] - center)
                values = profile.apply(hours, current)
                exceed = np.flatnonzero(observed_paths(ordered, values)[:, 0] > threshold)
                replay.append(
                    {
                        "meter": meter,
                        "site": meter.split("_")[0],
                        "profile": label,
                        "period": period,
                        "mode": mode,
                        "first": int(exceed[0]) if len(exceed) else H,
                        "observed": int(np.isfinite(series).sum()),
                    }
                )
    return counts, replay


def main():
    data = records_for(INPUT)
    chosen = choose(data)
    summary, replay = [], []
    for index, meter in enumerate(chosen):
        stats, runs = evaluate(meter, fixed_error(data[meter].to_numpy(dtype=float)), index)
        summary.extend(stats)
        replay.extend(runs)
        print(meter, "complete", flush=True)
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    pd.DataFrame(summary).to_csv(output / "bdg2-intervals.csv", index=False)
    pd.DataFrame(replay).to_csv(output / "bdg2-replay.csv", index=False)


if __name__ == "__main__":
    main()
