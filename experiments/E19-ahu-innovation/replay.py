"""Compare causal innovation and level scores under the same period calibration."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from fleetcal import PeriodCalibration

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E18-ahu-regime-weights"))
from replay_weights import (
    AHU,
    BANK_START,
    BUILDINGS,
    DEV_END,
    DEV_START,
    LATE,
    LEVELS,
    RANK_END,
    H,
    ahu,
    first_fault,
    fleet,
    summarize,
)

DETECTORS = ("cusum", "ewma", "mean_6h")
CHANNELS = (*ahu.CHANNELS, "group")
MODES = ("uniform", "innovation", "half", "hybrid")
ONSET_HOUR = 8
TICK = np.arange(H)
DISTURBANCES = {
    "step": 2.0 * (TICK >= ONSET_HOUR),
    "pulse": 2.0 * (TICK == ONSET_HOUR),
    "ramp": 2.0 * np.maximum(TICK - ONSET_HOUR, 0) / (H - 1 - ONSET_HOUR),
}


def transforms(frame, errors):
    if errors is None:
        errors = np.full((len(frame), len(ahu.CHANNELS)), np.nan)
    lag = np.vstack((np.full((1, 2), np.nan), errors[:-1]))
    paired = np.isfinite(errors).all(axis=1) & np.isfinite(lag).all(axis=1)
    label = frame.label.eq(ahu.NORMAL)
    normal_pair = (label & label.shift(1, fill_value=False)).to_numpy() & paired
    train = normal_pair & (np.arange(len(errors)) < ahu.FIT_DAYS * H)
    level = np.where(paired[:, None], errors, np.nan)
    out = {"uniform": level}
    parameters = {}
    if train.sum() >= 48 and frame.index[train].normalize().nunique() >= 7:
        center = np.median(errors[train], axis=0)
        x = lag[train] - center
        y = errors[train] - center
        phi = np.clip((x * y).sum(axis=0) / np.maximum((x * x).sum(axis=0), 1e-12), 0, 0.98)
        for name, coefficients in (("innovation", phi), ("half", phi / 2)):
            signal = errors - lag * coefficients
            reference = signal[train]
            quantiles = np.quantile(reference, [0.25, 0.75], axis=0)
            scale = np.maximum(0.25, quantiles[1] - quantiles[0])
            out[name] = np.where(paired[:, None], (signal - np.median(reference, axis=0)) / scale, np.nan)
            parameters[name] = (coefficients, scale)
    else:
        out["innovation"] = np.full_like(errors, np.nan)
        out["half"] = np.full_like(errors, np.nan)
    return out, parameters, train


def composition(path, normal_scale):
    path = np.where(np.isfinite(path).all(axis=2, keepdims=True), path, np.nan)
    scale = path[ahu.FIT_DAYS : BANK_START][normal_scale]
    enough = ahu.rtu.covered(scale[:, :, 0]).sum() >= 2
    return ahu.rtu.joint_paths(scale, path)[0] if enough else np.full(path.shape[:2], np.nan)


def scores(inputs, normal):
    scale = normal[ahu.FIT_DAYS : BANK_START]
    calculated = {mode: ahu.rtu.score_paths(values, H) for mode, values in inputs.items()}
    out = {}
    for detector_alias in calculated["uniform"]:
        detector = "mean_6h" if detector_alias == "mean_1h" else detector_alias
        for mode, detector_paths in calculated.items():
            raw = detector_paths[detector_alias]
            for i, channel in enumerate(ahu.CHANNELS):
                out[mode, detector, channel] = ahu.release_path(raw[:, :, i], "full")
            out[mode, detector, "group"] = ahu.release_path(composition(raw, scale), "full")
        raw = calculated["uniform"][detector_alias]
        innovation = calculated["innovation"][detector_alias]
        pairs = np.stack((raw, innovation), axis=-1)
        for i, channel in enumerate(ahu.CHANNELS):
            out["hybrid", detector, channel] = ahu.release_path(composition(pairs[:, :, i], scale), "full")
        out["hybrid", detector, "group"] = ahu.release_path(
            composition(pairs.reshape(*raw.shape[:2], 4), scale), "full"
        )
    return out


def injected(inputs, params, normal, disturbance):
    additions = np.zeros((len(normal), H, 2))
    additions[LATE:, :, 0] = normal[LATE:, None] * disturbance
    result = {"uniform": inputs["uniform"] + additions.reshape(-1, 2)}
    previous = np.zeros_like(additions)
    previous[:, 1:] = additions[:, :-1]
    for name in ("innovation", "half"):
        if name in params:
            coefficient, scale = params[name]
            result[name] = inputs[name] + ((additions - coefficient * previous) / scale).reshape(-1, 2)
        else:
            result[name] = inputs[name]
    return result


def decisions(paths, calibration):
    available = np.isfinite(ahu.rtu.maxima(paths)) & np.isfinite(calibration.threshold)
    over = paths > calibration.threshold
    flag = over.any(axis=1)
    return available, flag, np.where(flag, over.argmax(axis=1) + 1, 0)


def correlation(values, mask, i):
    pairs = mask.copy()
    pairs[0] = False
    pairs[1:] &= np.isfinite(values[:-1, i]) & np.isfinite(values[1:, i])
    positions = np.flatnonzero(pairs)
    if len(positions) < 3:
        return np.nan
    before, after = values[positions - 1, i], values[positions, i]
    if min(before.std(), after.std()) == 0:
        return np.nan
    return float(np.corrcoef(before, after)[0, 1])


def unit_rows(building, unit, frame, days):
    truth, onset = ahu.classification(frame)
    normal = truth == "normal"
    starts = np.r_[np.arange(DEV_START, DEV_END), np.arange(LATE, len(days))]
    fault = first_fault(frame, onset)
    start = perf_counter()
    initial = ahu.normalized_errors(frame, by_hour=True)
    inputs, params, train = transforms(frame, initial)
    fit_seconds = perf_counter() - start
    start = perf_counter()
    observed = scores(inputs, normal)
    alternatives = {
        event: scores(injected(inputs, params, normal, delta), normal) for event, delta in DISTURBANCES.items()
    }
    score_seconds = perf_counter() - start
    start = perf_counter()
    fields, stress, diagnostic = [], [], []
    late_null = np.flatnonzero(normal & (np.arange(len(days)) >= LATE))
    late_pairs = np.repeat(normal & (np.arange(len(days)) >= LATE), H)
    late_pairs[1:] &= np.repeat(normal, H)[:-1]
    for j, channel in enumerate(ahu.CHANNELS):
        diagnostic.append(
            {
                "building": building,
                "unit": unit,
                "channel": channel,
                "train_pairs": int(train.sum()),
                "phi": params["innovation"][0][j] if "innovation" in params else np.nan,
                "fit_acf_level": correlation(inputs["uniform"], train, j),
                "fit_acf_innovation": correlation(inputs["innovation"], train, j),
                "late_acf_level": correlation(inputs["uniform"], late_pairs, j),
                "late_acf_innovation": correlation(inputs["innovation"], late_pairs, j),
            }
        )
    intervention_observed = (
        np.isfinite(initial[:, 0]).reshape(-1, H) if initial is not None else np.zeros((len(days), H), dtype=bool)
    )
    for (mode, detector, channel), trajectory in observed.items():
        bank = ahu.rtu.maxima(trajectory[BANK_START:RANK_END][normal[BANK_START:RANK_END]])
        reference = bank[np.isfinite(bank)]
        for q in LEVELS:
            calibration = PeriodCalibration(reference, horizon=H, level=q)
            available, flag, hour = decisions(trajectory[starts], calibration)
            hit = flag & (truth[starts] == "onset") & fault[starts, np.maximum(hour - 1, 0)]
            fields.append(
                pd.DataFrame(
                    {
                        "building": building,
                        "unit": unit,
                        "day": days[starts],
                        "test_day": starts - LATE,
                        "stage": np.where(starts < LATE, "development", "late"),
                        "truth": truth[starts],
                        "detector": detector,
                        "channel": channel,
                        "mode": mode,
                        "q": q,
                        "bank": len(reference),
                        "available": available,
                        "flag": flag,
                        "alarm_hour": hour,
                        "timely": hit,
                        "delay": np.where(hit, hour - onset[starts], np.nan),
                        "early": flag & (truth[starts] == "onset") & (hour <= onset[starts]),
                    }
                )
            )
            if q != 0.05 or channel != "cooling_split":
                continue
            for event, paths in alternatives.items():
                trace = paths[mode, detector, channel][late_null]
                ready, alarm, release = decisions(trace, calibration)
                affected = intervention_observed[late_null] & (DISTURBANCES[event] != 0)
                first_visible = np.where(affected.any(axis=1), 1 + affected.argmax(axis=1), H + 1)
                timely = alarm & (release >= first_visible)
                stress.append(
                    pd.DataFrame(
                        {
                            "building": building,
                            "unit": unit,
                            "day": days[late_null],
                            "event": event,
                            "detector": detector,
                            "mode": mode,
                            "available": ready,
                            "flag": alarm,
                            "alarm_hour": release,
                            "timely": timely,
                            "first_observed_injection": first_visible,
                            "early": alarm & (release < first_visible),
                            "delay": np.where(timely, release - ONSET_HOUR, np.nan),
                        }
                    )
                )
    return fields, stress, diagnostic, fit_seconds, score_seconds, perf_counter() - start


def stress_summary(data):
    rows = []
    keys = ["building", "detector", "event"]
    for key, group in data.groupby(keys):
        baseline = group[group["mode"].eq("uniform")].set_index(["unit", "day"])
        for mode, branch in group.groupby("mode"):
            paired = branch.set_index(["unit", "day"]).merge(
                baseline[["available", "timely"]],
                left_index=True,
                right_index=True,
                suffixes=("", "_uniform"),
                validate="one_to_one",
            )
            common = paired[paired.available & paired.available_uniform]
            rows.append(
                {
                    **dict(zip(keys, key, strict=True)),
                    "mode": mode,
                    "common": len(common),
                    "timely": int(common.timely.sum()),
                    "uniform_timely": int(common.timely_uniform.sum()),
                    "early": int(common.early.sum()),
                    "median_delay": common.delay.median(),
                }
            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    read = fitting = scoring = replay = 0.0
    rows, injected_rows, parameters = [], [], []
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        start = perf_counter()
        data, days, _ = ahu.load(AHU / "input" / f"{building}.csv", building)
        grid = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        read += perf_counter() - start
        for i, (unit, stream) in enumerate(data.groupby("unit"), start=1):
            field, stress, diagnostic, fit, paths, run = unit_rows(
                building, unit, stream.set_index("start").reindex(grid), days
            )
            rows.extend(field)
            injected_rows.extend(stress)
            parameters.extend(diagnostic)
            fitting += fit
            scoring += paths
            replay += run
            if args.smoke and i == 3:
                break
    data, stress = pd.concat(rows, ignore_index=True), pd.concat(injected_rows, ignore_index=True)
    comparisons, controlled, budget = summarize(data), stress_summary(stress), fleet(data)
    details = {
        "rows": len(data),
        "injected_rows": len(stress),
        "read_seconds": read,
        "fit_seconds": fitting,
        "paths_seconds": scoring,
        "replay_seconds": replay,
    }
    if not args.smoke:
        destination = ROOT / "results"
        destination.mkdir(exist_ok=True)
        data.to_csv(destination / "field.csv.gz", index=False)
        stress.to_csv(destination / "injections.csv.gz", index=False)
        comparisons.to_csv(destination / "paired.csv", index=False)
        controlled.to_csv(destination / "injection_paired.csv", index=False)
        budget.to_csv(destination / "fleet.csv", index=False)
        pd.DataFrame(parameters).to_csv(destination / "acf.csv", index=False)
        (destination / "runtime.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(details))


if __name__ == "__main__":
    main()
