"""Calibrate only the candidates already emitted by the input detector."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "E48-metropt-pressure-native"
E48 = runpy.run_path(str(BASELINE / "replay.py"), run_name="pressure_baseline")
LEVELS = (0.01, 0.05, 0.10)
HOUR = E48["BINS_PER_HOUR"]
CURRENT = HOUR // 4


def check_distance(pressure, indices):
    """Compare recent and preceding measured windows at supplied indices."""
    distances = np.full(len(indices), np.nan)
    for i, stop in enumerate(indices + 1):
        edge = stop - CURRENT
        start = edge - HOUR
        if start < 0:
            continue
        previous = pressure[start:edge]
        current = pressure[edge:stop]
        previous = previous[np.isfinite(previous)]
        current = current[np.isfinite(current)]
        if len(previous) >= 0.75 * HOUR and len(current) >= 0.75 * CURRENT:
            distances[i] = wasserstein_distance(previous, current)
    return distances


def bank_and_tails(statistic, candidate_hour, hour_eligible, opora):
    maxima = np.full(len(hour_eligible), -np.inf)
    usable = hour_eligible[candidate_hour] & np.isfinite(statistic)
    np.maximum.at(maxima, candidate_hour[usable], statistic[usable])
    bank = np.sort(maxima[hour_eligible & opora])
    tails = np.full(len(statistic), np.nan)
    if len(bank):
        count = len(bank) - np.searchsorted(bank, statistic[usable], side="left")
        tails[usable] = (1 + count) / (len(bank) + 1)
    return bank, tails


def smoke():
    statistic = np.array([3.0, 4.0, 2.0, np.nan, 4.0, 5.0])
    slots = np.array([0, 0, 1, 2, 3, 3])
    usable = np.array([True, True, True, True])
    reference = np.array([True, True, True, False])
    bank, tails = bank_and_tails(statistic, slots, usable, reference)
    np.testing.assert_array_equal(bank, [-np.inf, 2, 4])
    np.testing.assert_array_equal(tails, [0.5, 0.5, 0.75, np.nan, 0.5, 0.25])
    np.testing.assert_array_equal(bank_and_tails(3 * statistic + 2, slots, usable, reference)[1], tails)
    pressure = np.r_[np.ones(HOUR), np.full(CURRENT, 1.5), np.full(30, 200.0)]
    np.testing.assert_array_equal(check_distance(pressure, np.array([9, HOUR + CURRENT - 1])), [np.nan, 0.5])
    pressure[:100] = np.nan
    assert np.isnan(check_distance(pressure, np.array([HOUR + CURRENT - 1]))[0])


def scores_for_candidates(pressure, scores, indices, candidate_eligible, candidate_roles):
    distance = check_distance(pressure, indices)
    usable = candidate_eligible & np.isfinite(distance)
    development = usable & (candidate_roles == "development")
    split = np.median(scores[development])
    group = (scores > split).astype(np.intp)
    samples = [distance[development & (group == j)] for j in (0, 1)]
    if min(map(len, samples)) < 19:
        raise ValueError("insufficient development support for a score band")
    scales = np.maximum(0.01, [np.median(sample) for sample in samples])
    normalized = distance / scales[group]
    statistics = {
        "native_score": np.where(usable, scores, np.nan),
        "pressure_distance": distance,
        "distance_by_score_band": normalized,
    }
    fit = {
        "score_split": float(split),
        "development_support": list(map(len, samples)),
        "distance_scales": scales.tolist(),
    }
    return statistics, fit


def summarize(pressure, hours, indices, native, tails, method, ticks, events):
    candidate_hours = indices // HOUR
    candidate_proxy = (hours.covered & hours.proxy_normal & hours.role.eq("test")).to_numpy()[candidate_hours]
    support = int(np.isfinite(tails[candidate_proxy]).sum())
    for level in LEVELS:
        kept = tails <= level
        alerts = np.zeros(len(pressure), dtype=bool)
        alerts[indices[kept]] = True
        assert np.all(~alerts | native)
        recorded = hours.assign(flags=np.bincount(candidate_hours[kept], minlength=len(hours)))
        aggregates = E48["load_summary"](recorded).query("role == 'test'").copy()
        aggregates = aggregates.assign(
            method=method,
            level=level,
            available_proxy_candidates=support,
            raw_proxy_candidates=int(candidate_proxy.sum()),
        )
        outcomes = E48["event_summary"](pressure, alerts, ticks, events).assign(method=method, level=level)
        yield aggregates, outcomes


def plot(candidates, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    values = candidates.query("role == 'test' and 50 <= input_score <= 51.2").dropna(
        subset=["p_distance_by_score_band"]
    )
    _, ax = plt.subplots(figsize=(8.8, 4.35), layout="constrained")
    ax.scatter(values.input_score, values.p_distance_by_score_band, s=10, color="#467795", alpha=0.32)
    for stamp, offset in (
        ("2022-02-28 22:48:30", (18, -14)),
        ("2022-05-30 12:21:50", (18, 4)),
    ):
        hit = values.loc[values.time.eq(pd.Timestamp(stamp))].iloc[0]
        point = hit.input_score, hit.p_distance_by_score_band
        number = f"{point[1]:.3f}".replace(".", ",")
        ax.scatter(*point, color="#b93f35", s=32, zorder=5)
        ax.annotate(
            f"{hit.time:%d.%m} · p = {number}",
            point,
            xytext=offset,
            textcoords="offset points",
            color="#8c3028",
            fontsize=9,
            arrowprops={"arrowstyle": "-", "color": "#8c3028"},
        )
    ax.axhline(0.05, linestyle="--", color="#a86d2f", linewidth=1, label="Порог 0,05")
    ax.set_yscale("log")
    ax.set_ylim(0.001, 1.13)
    ax.set(
        title="Два почти одинаковых скора Page–Hinkley · TP3", xlabel="Входной скор детектора", ylabel="Ранговый хвост"
    )
    ax.legend(loc="lower right")
    ax.grid(alpha=0.22)
    ax.figure.savefig(output / "candidate-significance.png", dpi=160, facecolor="white")
    plt.close(ax.figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        print("E49 replay checks passed")
        return
    pressure, _, events = E48["load"](False)
    hours = pd.read_csv(BASELINE / "results/full/hours.csv", parse_dates=["start"])
    with np.load(BASELINE / "results/full/native-score.npz", allow_pickle=False) as source:
        native, raw = source["flag"], source["score"]
    if len(pressure) != len(raw) or len(hours) * HOUR != len(pressure):
        raise ValueError("incompatible E48 artifacts")
    np.testing.assert_array_equal(native.reshape(-1, HOUR).sum(axis=1), hours["flags"])
    ticks = pd.date_range(E48["START"] + pd.Timedelta(seconds=10), periods=len(pressure), freq="10s")
    indices = np.flatnonzero(native)
    slots = indices // HOUR
    hour_eligible = np.r_[False, hours.covered.to_numpy()[:-1]]
    started = perf_counter()
    stats, fit = scores_for_candidates(
        pressure, raw[indices], indices, hour_eligible[slots], hours.role.to_numpy()[slots]
    )
    distance_seconds = perf_counter() - started
    archived = pd.DataFrame({"time": ticks[indices], "input_score": raw[indices], "role": hours.role.to_numpy()[slots]})
    bank_rows, summaries, outcomes, timings = [], [], [], {}
    for name, values in stats.items():
        started = perf_counter()
        bank, tails = bank_and_tails(values, slots, hour_eligible, hours.role.eq("bank").to_numpy())
        timings[name] = perf_counter() - started
        archived[f"statistic_{name}"] = values
        archived[f"p_{name}"] = tails
        for level in LEVELS:
            allowed = int(np.sum(np.arange(1, len(bank) + 1) / (len(bank) + 1) <= level))
            bank_rows.append(
                {
                    "method": name,
                    "level": level,
                    "hours": len(bank),
                    "nonempty_hours": int(np.isfinite(bank).sum()),
                    "minimum_p": 1 / (len(bank) + 1),
                    "threshold": bank[-allowed] if allowed else np.inf,
                }
            )
        for summary, event in summarize(pressure, hours, indices, native, tails, name, ticks, events):
            summaries.append(summary)
            outcomes.append(event)
    output = HERE / "results/full"
    output.mkdir(parents=True, exist_ok=True)
    archived.to_csv(output / "candidates.csv", index=False)
    pd.DataFrame(bank_rows).to_csv(output / "banks.csv", index=False)
    pd.concat(summaries, ignore_index=True).to_csv(output / "summary.csv", index=False)
    pd.concat(outcomes, ignore_index=True).to_csv(output / "events.csv", index=False)
    metadata = {"development": fit, "distance_and_fit_seconds": distance_seconds, "rank_seconds": timings}
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    plot(archived, output)


if __name__ == "__main__":
    main()
