"""Compare short-bank tail extrapolation with fixed-horizon empirical ranks."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import beta

from fleetcal.period import strict_threshold

ROOT = Path(__file__).resolve().parent
AHU = ROOT.parent / "E10-ahu-external"
sys.path.insert(0, str(AHU))
import external_ahu as ahu

SEEDS = (202611221601, 202611221602)
BLOCK_SEEDS = (72100, 72101)
LEVELS = (0.05, 0.025, 0.005, 0.0005)
BUILDINGS = tuple(ahu.CHECKSUMS)
BANK_START = ahu.FIT_DAYS + ahu.SCALE_DAYS
TEST_START = BANK_START + ahu.BANK_DAYS
METHODS = ("rank", "exp_plugin", "exp_predictive", "gpd_pwm")


def parameters(reference):
    """Fit batched sorted calibration maxima, preserving strict exceedance ties."""
    size = reference.shape[-1]
    if size < 80:
        return None
    k = size // 4
    u = reference[..., -k - 1]
    excess = reference[..., -k:] - np.expand_dims(u, -1)
    positive = excess > 0
    count = positive.sum(axis=-1)
    total = excess.sum(axis=-1)
    mean = total / np.maximum(1, count)
    weight = (count + 1) / (size + 1)
    positions = (positive.cumsum(axis=-1) - 1) * positive / np.expand_dims(np.maximum(1, count - 1), -1)
    b1 = (excess * positions).sum(axis=-1) / np.maximum(1, count)
    l_scale = 2 * b1 - mean
    xi = np.where(l_scale > 0, 2 - mean / np.where(l_scale > 0, l_scale, 1.0), 0.0)
    xi = np.clip(xi, 0, 0.75)
    return u, count, total, mean, weight, xi


def thresholds(reference, q, fit):
    size = reference.shape[-1] + 1
    rank = int(q * size)
    if (rank + 1) / size <= q:
        rank += 1
    if rank / size > q:
        rank -= 1
    unavailable = np.full(reference.shape[:-1], np.inf)
    ranked = reference[..., -rank] if rank else unavailable
    if fit is None:
        return dict(zip(METHODS, [ranked, unavailable, unavailable, unavailable], strict=True))
    u, count, total, mean, w, xi = fit
    log_ratio = np.maximum(0.0, np.log(w / q))
    plugin = u + mean * log_ratio
    predictive = u + total * np.expm1(log_ratio / np.maximum(1, count))
    positive_xi = np.where(xi > 0, xi, 1.0)
    gpd = u + np.where(xi > 0, mean * (1 - xi) * np.expm1(xi * log_ratio) / positive_xi, mean * log_ratio)
    return {
        "rank": ranked,
        **{
            method: np.where(count >= 16, cutoff, np.inf)
            for method, cutoff in zip(METHODS[1:], (plugin, predictive, gpd), strict=True)
        },
    }


def simulation(seed, size):
    rng = np.random.default_rng(seed)
    u = rng.random((size, 81))
    exponential = -np.log1p(-u)
    regimes = {
        "exponential": exponential,
        "pareto_0.4": np.expm1(0.4 * exponential) / 0.4,
        "exp_mixture": exponential * np.where(rng.random(u.shape) < 0.01, 8, 1),
    }
    output = []
    for label, scores in regimes.items():
        observed = scores[:, -1]
        training = np.sort(scores[:, :80], axis=1)
        fit = parameters(training)
        for q in LEVELS:
            for name, cutoff in thresholds(training, q, fit).items():
                hits = int((observed > cutoff).sum())
                lower = float(beta.ppf(0.025, hits, size - hits + 1)) if hits else 0.0
                upper = float(beta.ppf(0.975, hits + 1, size - hits)) if hits < size else 1.0
                output.append(
                    {
                        "seed": seed,
                        "null": label,
                        "level": q,
                        "method": name,
                        "total": size,
                        "available": int(np.isfinite(cutoff).sum()),
                        "false": hits,
                        "lower": lower,
                        "upper": upper,
                    }
                )
    return output


def signal_paths(frame, normal):
    residuals = ahu.normalized_errors(frame, by_hour=True)
    if residuals is None:
        return {
            (detector, channel): np.full((len(normal), ahu.HORIZON), np.nan)
            for detector in ("cusum", "ewma", "mean_6h")
            for channel in (*ahu.CHANNELS, "group")
        }
    output = {}
    for tag, path in ahu.rtu.score_paths(residuals, ahu.HORIZON).items():
        detector = "mean_6h" if tag == "mean_1h" else tag
        for i, channel in enumerate(ahu.CHANNELS):
            output[detector, channel] = ahu.release_path(path[:, :, i], "full")
        scale = path[ahu.FIT_DAYS : BANK_START][normal[ahu.FIT_DAYS : BANK_START]]
        group = (
            ahu.rtu.joint_paths(scale, path)[0]
            if ahu.rtu.covered(scale[:, :, 0]).sum() >= 2
            else np.full(path.shape[:2], np.nan)
        )
        output[detector, "group"] = ahu.release_path(group, "full")
    return output


def field_unit(building, unit, frame, days):
    roles, start_hour = ahu.classification(frame)
    normal = roles == "normal"
    paths = signal_paths(frame, normal)
    known_fault = (frame.label.notna() & ~frame.label.eq(ahu.NORMAL)).to_numpy().reshape(-1, ahu.HORIZON)
    offsets = np.arange(ahu.HORIZON)
    active_first = np.logical_and.accumulate(np.where(offsets < start_hour[:, None], True, known_fault), axis=1)
    active_first &= offsets >= start_hour[:, None]
    truth, onset = roles[TEST_START:], start_hour[TEST_START:]
    active_first = active_first[TEST_START:]
    rows = []
    fit_seconds = replay_seconds = 0.0
    for (detector, channel), path in paths.items():
        start = perf_counter()
        historical = ahu.rtu.maxima(path[BANK_START:TEST_START][normal[BANK_START:TEST_START]])
        reference = np.sort(historical[np.isfinite(historical)])
        fit = parameters(reference)
        fit_tails = {q: thresholds(reference, q, fit) for q in LEVELS}
        fit_seconds += perf_counter() - start
        test = path[TEST_START:]
        eligible = np.isfinite(test).any(axis=1)
        start = perf_counter()
        for q, by_method in fit_tails.items():
            for method, threshold in by_method.items():
                crossing = test > threshold
                cross = crossing.any(axis=1)
                time = np.where(cross, crossing.argmax(axis=1) + 1, 0)
                timely = cross & (truth == "onset") & active_first[np.arange(len(time)), np.maximum(0, time - 1)]
                rows.append(
                    pd.DataFrame(
                        {
                            "building": building,
                            "unit": unit,
                            "detector": detector,
                            "channel": channel,
                            "method": method,
                            "q": q,
                            "day": days[TEST_START:],
                            "test_day": np.arange(len(time)),
                            "truth": truth,
                            "bank_size": len(reference),
                            "excesses": int(fit[1]) if fit is not None else 0,
                            "tail_shape": float(fit[5]) if fit is not None and method == "gpd_pwm" else np.nan,
                            "threshold": float(threshold),
                            "available": eligible & np.isfinite(threshold),
                            "flag": cross,
                            "alarm_hour": time,
                            "timely": timely,
                            "early": cross & (truth == "onset") & (time <= onset),
                            "delay_hours": np.where(timely, time - onset, np.nan),
                        }
                    )
                )
        replay_seconds += perf_counter() - start
    return rows, fit_seconds, replay_seconds


def weeks_interval(data):
    normal = data[data.truth.eq("normal") & data.available]
    if normal.empty:
        return [None, None]
    total_weeks = int(data.test_day.max() // 7 + 1)
    by_week = normal.groupby(normal.test_day // 7).flag.agg(["size", "sum"]).reindex(range(total_weeks), fill_value=0)
    sample = by_week.to_numpy()
    intervals = []
    for seed in BLOCK_SEEDS:
        chosen = np.random.default_rng(seed).integers(total_weeks, size=(4000, total_weeks))
        rows = sample[chosen].sum(axis=1)
        rows = rows[rows[:, 0] > 0]
        intervals.append(np.quantile(rows[:, 1] / rows[:, 0], [0.025, 0.975]).tolist() if len(rows) else None)
    return intervals


def summarize(field):
    keys = ["building", "detector", "channel", "q"]
    tables = []
    for key, modes in field.groupby(keys):
        reference = modes[modes.method.eq("rank")].set_index(["unit", "day"])
        for method, data in modes.groupby("method"):
            data = data.set_index(["unit", "day"])
            paired = data.merge(
                reference[["available", "flag", "timely"]],
                left_index=True,
                right_index=True,
                suffixes=("", "_rank"),
                validate="one_to_one",
            )
            normal = paired[paired.truth.eq("normal")]
            onset = paired[paired.truth.eq("onset")]
            normal_pair = normal[normal.available & normal.available_rank]
            onset_pair = onset[onset.available & onset.available_rank]
            tables.append(
                {
                    **dict(zip(keys, key, strict=True)),
                    "method": method,
                    "normal": len(normal),
                    "normal_available": int(normal.available.sum()),
                    "false": int(normal.flag.sum()),
                    "onsets": len(onset),
                    "onsets_available": int(onset.available.sum()),
                    "timely": int(onset.timely.sum()),
                    "early": int(onset.early.sum()),
                    "median_delay_hours": onset.delay_hours.median(),
                    "common_normal": len(normal_pair),
                    "rank_normal_available": int(normal.available_rank.sum()),
                    "common_false": int(normal_pair.flag.sum()),
                    "common_rank_false": int(normal_pair.flag_rank.sum()),
                    "common_onsets": len(onset_pair),
                    "common_timely": int(onset_pair.timely.sum()),
                    "common_rank_timely": int(onset_pair.timely_rank.sum()),
                    "common_retained": int((onset_pair.timely & onset_pair.timely_rank).sum()),
                    "weekly_intervals": json.dumps(weeks_interval(paired)),
                }
            )
    budget = field[field.q.eq(0.025) & field.channel.ne("group") & field.truth.eq("normal")]
    by_unit = ["building", "detector", "method", "day", "unit"]
    blocks = budget.groupby(by_unit, as_index=False).agg(available=("available", "all"), flags=("flag", "sum"))
    blocks["joint_flags"] = blocks["flags"].where(blocks.available, 0)
    fleet = blocks.groupby(by_unit[:3], as_index=False).agg(
        blocks=("unit", "size"),
        available=("available", "sum"),
        flags=("flags", "sum"),
        flags_when_available=("joint_flags", "sum"),
    )
    return pd.DataFrame(tables), fleet


def smoke_checks():
    reference = np.arange(80, dtype=float)
    fit = parameters(reference)
    assert float(thresholds(reference, 0.05, fit)["rank"]) == strict_threshold(reference, 0.05)
    cutoffs = thresholds(reference, 0.0005, fit)
    assert cutoffs["exp_predictive"] > cutoffs["exp_plugin"]
    assert not np.isfinite(cutoffs["rank"])
    tied = np.ones(80)
    assert not np.isfinite(thresholds(tied, 0.005, parameters(tied))["gpd_pwm"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_checks()
    frames = []
    read_seconds = fitting = replay = 0.0
    start = perf_counter()
    for building in BUILDINGS[:1] if args.smoke else BUILDINGS:
        phase = perf_counter()
        data, days, _ = ahu.load(AHU / "input" / f"{building}.csv", building)
        grid = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=23), freq="h")
        read_seconds += perf_counter() - phase
        for position, (unit, known) in enumerate(data.groupby("unit"), start=1):
            rows, fit_time, replay_time = field_unit(building, unit, known.set_index("start").reindex(grid), days)
            frames.extend(rows)
            fitting += fit_time
            replay += replay_time
            if args.smoke and position == 3:
                break
    field = pd.concat(frames, ignore_index=True)
    summary, fleet = summarize(field)
    field_total = perf_counter() - start
    start = perf_counter()
    simulations = [
        record
        for seed in (SEEDS[:1] if args.smoke else SEEDS)
        for record in simulation(seed, 1200 if args.smoke else 40000)
    ]
    details = {
        "field_rows": len(field),
        "field_seconds": field_total,
        "read_seconds": read_seconds,
        "fitting_seconds": fitting,
        "replay_seconds": replay,
        "simulation_seconds": perf_counter() - start,
    }
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        field.to_csv(out / "field.csv.gz", index=False)
        summary.to_csv(out / "summary.csv", index=False)
        fleet.to_csv(out / "fleet.csv", index=False)
        pd.DataFrame(simulations).to_csv(out / "simulation.csv", index=False)
        (out / "runtime.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(details))


if __name__ == "__main__":
    main()
