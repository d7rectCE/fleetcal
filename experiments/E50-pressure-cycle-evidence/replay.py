"""Add temporal evidence at exactly the native MetroPT detector flags."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

ROOT = Path(__file__).resolve().parent
E49 = runpy.run_path(str(ROOT.parent / "E49-native-score-significance/replay.py"), run_name="candidate_baseline")
E48 = E49["E48"]
HOUR, CURRENT, LAG = E49["HOUR"], E49["CURRENT"], 6


def increments(values):
    counts = np.r_[0, np.cumsum(~np.isfinite(values))]
    complete = counts[LAG + 1 :] == counts[: -(LAG + 1)]
    return (values[LAG:] - values[:-LAG])[complete]


def slope_distances(pressure, indices):
    slope = np.full(len(indices), np.nan)
    for i, stop in enumerate(indices + 1):
        middle = stop - CURRENT
        start = middle - HOUR
        if start < 0:
            continue
        past, near = increments(pressure[start:middle]), increments(pressure[middle:stop])
        if len(past) >= 0.75 * (HOUR - LAG) and len(near) >= 0.75 * (CURRENT - LAG):
            slope[i] = wasserstein_distance(past, near)
    return slope


def normalize(values, scores, supported, development):
    train = supported & development
    split = float(np.median(scores[train]))
    group = (scores > split).astype(np.intp)
    counts = [int((train & (group == j)).sum()) for j in (0, 1)]
    if min(counts) < 19:
        raise ValueError("insufficient development candidates per score band")
    scales = np.stack([np.maximum(0.01, np.median(values[train & (group == j)], axis=0)) for j in (0, 1)])
    adjusted = np.where(supported[:, None], values / scales[group], np.nan)
    return adjusted, {"score_split": split, "development_counts": counts, "median_scales": scales.tolist()}


def smoke():
    values = np.tile(np.arange(6.0), 75)
    same_values = np.r_[values[:HOUR], np.tile(np.arange(6.0), 15).reshape(-1, 6).T.ravel()]
    index = np.array([HOUR + CURRENT - 1])
    np.testing.assert_array_equal(E49["check_distance"](same_values, index), [0.0])
    assert slope_distances(same_values, index)[0] > 0
    np.testing.assert_array_equal(
        slope_distances(np.r_[same_values, 800.0], index), slope_distances(same_values, index)
    )
    assert len(increments(np.r_[np.arange(6.0), np.nan, np.arange(6.0)])) == 0


def plot(candidates, ticks, events, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, axes = plt.subplots(1, len(events), figsize=(10, 3.9), sharey=True, layout="constrained")
    labels = {"level": "Давление", "increment": "Приращения", "combined": "Оба признака"}
    time = ticks[candidates["index"].to_numpy()]
    for ax, (onset, end) in zip(axes, events, strict=True):
        window = (time > onset) & (time <= min(end, onset + pd.Timedelta(hours=1)))
        minute = (time[window] - onset).total_seconds() / 60
        for name, label in labels.items():
            ax.scatter(minute, candidates.loc[window, f"p_{name}"], s=25, label=label)
        if not window.any():
            ax.text(0.5, 0.58, "Исходных флагов нет", transform=ax.transAxes, ha="center", color="#525f6b")
        ax.axhline(0.05, color="#a95516", ls="--", lw=1)
        ax.set(title=f"{onset:%d.%m}", xlabel="Минуты от начала по журналу", xlim=(0, 60))
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Ранговая оценка")
    axes[0].legend(fontsize=8, frameon=False)
    axes[0].set_yscale("log")
    axes[0].figure.suptitle("Значимость исходных флагов TP3 в ранних интервалах")
    axes[0].figure.savefig(output / "early-candidates.png", dpi=155)
    plt.close(axes[0].figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    pressure, _, events = E48["load"](False)
    baseline = E49["BASELINE"] / "results/full"
    hours = pd.read_csv(baseline / "hours.csv", parse_dates=["start"])
    with np.load(baseline / "native-score.npz", allow_pickle=False) as source:
        native, raw = source["flag"], source["score"]
    np.testing.assert_array_equal(native.reshape(-1, HOUR).sum(axis=1), hours["flags"])
    ticks = pd.date_range(E48["START"] + pd.Timedelta(seconds=10), periods=len(pressure), freq="10s")
    indices = np.flatnonzero(native)
    slots = indices // HOUR
    eligible = np.r_[False, hours.covered.to_numpy()[:-1]]
    start = perf_counter()
    values = np.column_stack((E49["check_distance"](pressure, indices), slope_distances(pressure, indices)))
    supported = eligible[slots] & np.isfinite(values).all(axis=1)
    adjusted, fit = normalize(values, raw[indices], supported, hours.role.eq("development").to_numpy()[slots])
    feature_seconds = perf_counter() - start
    candidates = pd.DataFrame(
        {
            "index": indices,
            "time": ticks[indices],
            "score": raw[indices],
            "level_w1": values[:, 0],
            "increment_w1": values[:, 1],
        }
    )
    rows, outcomes, banks, timings = [], [], [], {}
    for name, statistic in zip(("level", "increment", "combined"), (*adjusted.T, adjusted.max(axis=1)), strict=True):
        start = perf_counter()
        bank, tails = E49["bank_and_tails"](statistic, slots, eligible, hours.role.eq("bank").to_numpy())
        timings[name] = perf_counter() - start
        candidates[f"p_{name}"] = tails
        banks.append({"method": name, "hours": len(bank), "nonempty": int(np.isfinite(bank).sum())})
        for summary, event in E49["summarize"](pressure, hours, indices, native, tails, name, ticks, events):
            rows.append(summary)
            outcomes.append(event)
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    candidates.to_csv(output / "candidates.csv", index=False)
    pd.DataFrame(banks).to_csv(output / "banks.csv", index=False)
    pd.concat(rows, ignore_index=True).to_csv(output / "summary.csv", index=False)
    pd.concat(outcomes, ignore_index=True).to_csv(output / "events.csv", index=False)
    (output / "metadata.json").write_text(
        json.dumps({"fit": fit, "features_seconds": feature_seconds, "rank_seconds": timings}, indent=2),
        encoding="utf8",
    )
    plot(candidates, ticks, events, output)


if __name__ == "__main__":
    main()
