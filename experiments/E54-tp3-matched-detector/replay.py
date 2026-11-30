"""Compare the fixed candidate overlay with Page–Hinkley on phase residuals."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from numba import njit
from river.drift import PageHinkley

HERE = Path(__file__).resolve().parent
E53 = runpy.run_path(str(HERE.parent / "E53-tp3-phase-duration/replay.py"), run_name="duration")
E52, E48, E49 = (E53[name] for name in ("E52", "E48", "E49"))
HOUR, STEP = E52["HOUR"], E52["STEP"]
GRID = np.unique(np.r_[np.geomspace(2, 8192, 61), 50.0])
CONTINUOUS_SCORE = njit(E48["continuous_score"].py_func)


def scale(values, development):
    center = np.nanmedian(values[:development])
    mad = 1.4826 * np.nanmedian(np.abs(values[:development] - center))
    if not np.isfinite(mad) or mad <= 0:
        raise ValueError("insufficient robust scale")
    return (values - center) / mad, float(mad)


def hourly(flags):
    return flags.reshape(-1, HOUR).sum(axis=1)


def tuned_threshold(thresholds, counts, target):
    errors = np.abs(counts - target)
    return thresholds[errors == errors.min()].max()


def candidate_flags(settings, values, threshold):
    return CONTINUOUS_SCORE(
        values,
        settings["min_instances"],
        settings["delta"],
        threshold,
        settings["alpha"],
    )[1]


def native_replay(settings, values, threshold):
    detector = PageHinkley(**(settings | {"threshold": threshold}))
    flags = np.zeros(len(values), dtype=bool)
    started = perf_counter()
    for i in np.flatnonzero(np.isfinite(values)):
        detector.update(values[i])
        flags[i] = detector.drift_detected
    return flags, perf_counter() - started


def paired_interval(hours, baseline, other):
    week = hours.start.dt.to_period("W-SUN").to_numpy()
    block = pd.DataFrame({"difference": other.astype(int) - baseline, "n": 1}).groupby(week).sum()
    data = block.to_numpy()
    for seed in E48["SEEDS"]:
        i = np.random.default_rng(seed).integers(0, len(data), (4000, len(data)))
        totals = data[i].sum(axis=1)
        lo, hi = np.quantile(totals[:, 0] / totals[:, 1], [0.025, 0.975])
        yield seed, float(lo), float(hi)


def smoke():
    assert tuned_threshold(np.array([2.0, 5.0, 12.0]), np.array([31, 41, 39]), 40) == 12
    tuning = {"min_instances": 30, "delta": 0.005, "alpha": 0.9999, "mode": "both", "threshold": 50.0}
    values = np.r_[np.zeros(40), np.nan, np.full(80, 3.0), np.zeros(50)]
    np.testing.assert_array_equal(candidate_flags(tuning, values, 12), native_replay(tuning, values, 12)[0])
    hours = pd.DataFrame({"start": pd.date_range("2022-01-01", periods=2, freq="h")}, index=[90, 300])
    assert [(lo, hi) for _, lo, hi in paired_interval(hours, [False, False], np.array([True, False]))] == [
        (0.5, 0.5),
        (0.5, 0.5),
    ]


def plot(summary, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = ["Штатный порог", "Коридор", "Надстройка", "Настроен на давление", "Настроен на фазовый остаток"]
    chart = summary.set_index("method").loc[["native", "corridor", "overlay", "raw_tuned", "residual_tuned"]]
    _, ax = plt.subplots(figsize=(7.9, 4.0), layout="constrained")
    rates = chart["common_test_rate"].to_numpy() * 100
    bars = ax.barh(labels, rates, color=["#6a7891", "#6a7891", "#326d62", "#567a96", "#567a96"])
    texts = [f"{r:.2f}% · {h}/3 эпизодов".replace(".", ",") for r, h in zip(rates, chart["early_events"], strict=True)]
    ax.bar_label(bars, labels=texts, padding=6, fontsize=9)
    ax.invert_yaxis()
    ax.set(xlabel="Часы с флагом на общей поздней прокси-истории, %", xlim=(0, max(rates) * 1.58))
    ax.grid(axis="x", alpha=0.20)
    ax.figure.savefig(output / "matched-load.png", dpi=160, facecolor="white")
    plt.close(ax.figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    pressure, mode, events = E48["load"](False)
    base = E49["BASELINE"] / "results/full"
    hours = pd.read_csv(base / "hours.csv", parse_dates=["start"])
    settings = json.loads((base / "metadata.json").read_text(encoding="utf8"))["settings"]
    with np.load(base / "native-score.npz", allow_pickle=False) as archive:
        native = archive["flag"]
    indices = np.flatnonzero(native)
    ticks = pd.date_range(E48["START"], periods=len(pressure), freq=STEP)
    e52 = pd.read_csv(E52["HERE"] / "results/candidates.csv", parse_dates=["time"])
    e53_path = HERE.parent / "E53-tp3-phase-duration/results/candidates.csv"
    e53 = pd.read_csv(e53_path, parse_dates=["time"])
    releases = {"native": native}
    for src, tail, name in ((e52, "tail_corridor", "corridor"), (e53, "tail_joint", "overlay")):
        np.testing.assert_array_equal(src["index"], indices)
        np.testing.assert_array_equal(src.time, ticks[indices] + STEP)
        flags = np.zeros_like(native)
        flags[indices[src[tail].le(0.05)]] = True
        releases[name] = flags
    fit = (E48["FIT_END"] - E48["START"]) // STEP
    cutoff = (E48["BANK_END"] - E48["START"]) // STEP
    started = perf_counter()
    residual = E52["innovations"](pressure, mode, ticks, E48["FIT_END"])[:, 2]
    raw_scaled, raw_scale = scale(pressure, fit)
    residual_scaled, residual_scale = scale(residual, fit)
    preprocess_seconds = perf_counter() - started
    eligible = np.r_[False, hours.covered.to_numpy()[:-1]]
    common = eligible & hours.covered & (hourly(np.isfinite(residual)) >= 0.75 * HOUR)
    training = (hours.role.eq("bank") & common).to_numpy()
    common_test = (hours.role.eq("test") & hours.proxy_normal & common).to_numpy()
    proxy_test = (hours.role.eq("test") & hours.proxy_normal & hours.covered).to_numpy()
    target = int((hourly(releases["overlay"])[training] > 0).sum())
    training_prefix = training[: cutoff // HOUR]
    tuning, grid, runtimes = {}, [], {}
    for name, values in (("raw_tuned", raw_scaled), ("residual_tuned", residual_scaled)):
        counts = np.array(
            [
                (hourly(candidate_flags(settings, values[:cutoff], threshold))[training_prefix] > 0).sum()
                for threshold in GRID
            ]
        )
        best = float(tuned_threshold(GRID, counts, target))
        tuning[name] = best
        for threshold, count in zip(GRID, counts, strict=True):
            grid.append(
                {"method": name, "threshold": threshold, "bank_hours_with_flag": count, "chosen": threshold == best}
            )
        releases[name], runtimes[name] = native_replay(settings, values, best)
        np.testing.assert_array_equal(releases[name], candidate_flags(settings, values, best))
    bank_test = hours.role.eq("test").to_numpy()
    overlay_hit = hourly(releases["overlay"])[common_test] > 0
    summary, diagnostics, event_rows = [], [], []
    for name, flags in releases.items():
        frequency = hourly(flags)
        hit = frequency[common_test] > 0
        result = E48["event_summary"](pressure, flags, ticks + STEP, events)
        event_rows.append(result.assign(method=name))
        summary.append(
            {
                "method": name,
                "threshold": tuning.get(name),
                "before_hours": int(training.sum()),
                "before_hours_with_flag": int((frequency[training] > 0).sum()),
                "test_flags": int(frequency[bank_test].sum()),
                "test_proxy_hours": int(proxy_test.sum()),
                "test_proxy_hours_with_flag": int((frequency[proxy_test] > 0).sum()),
                "common_test_hours": int(common_test.sum()),
                "common_test_hours_with_flag": int(hit.sum()),
                "common_test_rate": float(hit.mean()),
                "difference_from_overlay": float(hit.mean() - overlay_hit.mean()),
                "within_one_point": bool(abs(hit.mean() - overlay_hit.mean()) <= 0.01),
                "early_events": int(result.early_flags.gt(0).sum()),
                "test_flags_on_native": int(hourly(flags & native)[bank_test].sum()),
            }
        )
        for seed, lo, hi in paired_interval(hours[common_test], overlay_hit, hit):
            diagnostics.append({"method": name, "seed": seed, "difference_low": lo, "difference_high": hi})
    results = pd.DataFrame(summary)
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    results.to_csv(output / "summary.csv", index=False)
    pd.DataFrame(grid).to_csv(output / "grid.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(output / "weekly-intervals.csv", index=False)
    pd.concat(event_rows, ignore_index=True).to_csv(output / "events.csv", index=False)
    hour_flags = {name: hourly(flags) for name, flags in releases.items()}
    hours.assign(common=common, common_test=common_test, tuning=training, **hour_flags).to_csv(
        output / "hours.csv", index=False
    )
    costs = {
        "preprocess_seconds": preprocess_seconds,
        "river_replay_seconds": runtimes,
        "pressure_updates": int(np.isfinite(pressure).sum()),
        "residual_updates": int(np.isfinite(residual).sum()),
        "scales_raw_residual": [raw_scale, residual_scale],
    }
    (output / "metadata.json").write_text(json.dumps(costs, indent=2) + "\n", encoding="utf8")
    plot(results, output)


if __name__ == "__main__":
    main()
