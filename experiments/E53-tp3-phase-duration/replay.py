"""Use unusually long compressor phases as context for the original TP3 flags."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
E52 = runpy.run_path(str(HERE.parent / "E52-tp3-phase-candidates/replay.py"), run_name="previous")
E48, E49, E51 = (E52[name] for name in ("E48", "E49", "E51"))
HOUR, RECENT, STEP = E52["HOUR"], E52["CURRENT"], E52["STEP"]


def training_phases(mode):
    _, starts = E51["phases"](mode)
    begin = np.flatnonzero(starts & np.isin(mode, [1, 2]))
    transitions = np.r_[np.flatnonzero(mode[1:] != mode[:-1]) + 1, len(mode)]
    end = transitions[np.searchsorted(transitions, begin, side="right")]
    complete = (end < len(mode)) & (np.r_[mode, -1][end] >= 0)
    return pd.DataFrame({"mode": mode[begin], "observed_bins": end - begin, "complete": complete})


def upper_tail(sorted_durations, censored, age):
    shorter = np.searchsorted(sorted_durations, age, side="left")
    return 1 - shorter / (len(sorted_durations) + censored + 1)


def duration_series(mode, age, training):
    evidence = np.full(len(mode), np.nan)
    for code, phase in training.groupby("mode"):
        exact = np.sort(phase.loc[phase.complete, "observed_bins"].to_numpy())
        if len(exact) < 19:
            continue
        selected = (mode == code) & (age >= 1)
        evidence[selected] = -np.log(upper_tail(exact, len(phase) - len(exact), age[selected]))
    return evidence


def at_candidates(series, indices):
    duration = np.full(len(indices), np.nan)
    coverage = np.zeros(len(indices), dtype=int)
    peak = np.full(len(indices), -1, dtype=int)
    for row, stop in enumerate(indices + 1):
        start = max(0, stop - RECENT)
        window = series[start:stop]
        coverage[row] = np.isfinite(window).sum()
        if coverage[row] >= 0.75 * RECENT:
            newest_peak = len(window) - 1 - np.nanargmax(window[::-1])
            duration[row] = window[newest_peak]
            peak[row] = start + newest_peak
    return duration, coverage, peak


def combine(residual, duration, development):
    values = np.column_stack((residual, duration))
    scales = np.maximum(0.01, np.nanquantile(values[development], 0.9, axis=0))
    if not np.isfinite(scales).all():
        raise ValueError("missing development data for a combined statistic")
    first, second = (values / scales).T
    return np.fmax(first, second), scales


def smoke():
    mode = np.array([1, 2, 2, 1, 1, -1, 1, 1, 2, 2])
    training = training_phases(mode)
    np.testing.assert_array_equal(training["mode"], [2, 1, 2])
    np.testing.assert_array_equal(training["observed_bins"], [2, 2, 2])
    np.testing.assert_array_equal(training["complete"], [True, False, False])
    np.testing.assert_allclose(upper_tail(np.array([2, 3]), 1, [1, 2, 3, 4, 5]), [1, 1, 0.75, 0.5, 0.5])
    age, _ = E51["phases"](mode)
    np.testing.assert_array_equal(age[5:8], [-1, -1, -1])
    np.testing.assert_array_equal(E51["phases"](mode[:5])[0], age[:5])
    values = np.r_[np.zeros(RECENT - 1), 4.0, 100.0]
    np.testing.assert_array_equal(at_candidates(values, np.array([RECENT - 1]))[0], [4.0])
    scores, _ = combine(np.array([1, 2, np.nan, np.nan]), np.array([2, np.nan, 3, np.nan]), [0, 1, 2])
    np.testing.assert_array_equal(np.isfinite(scores), [True, True, True, False])
    E49["smoke"]()


def plot(candidates, events, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, axes = plt.subplots(1, len(events), figsize=(11, 4.0), layout="constrained", sharey=True)
    styles = {
        "residual": ("Остаток", "#477293", "o"),
        "duration": ("Длительность", "#b67134", "s"),
        "joint": ("Оба признака", "#2b7666", "D"),
    }
    for ax, (start, end) in zip(axes, events, strict=True):
        selected = candidates.time.gt(start) & candidates.time.le(min(end, start + pd.Timedelta(hours=1)))
        points = candidates.loc[selected]
        minutes = (points.time - start).dt.total_seconds() / 60
        for name, (label, color, marker) in styles.items():
            ax.scatter(minutes, points[f"tail_{name}"], label=label, s=32, c=color, marker=marker)
        if points.empty:
            ax.text(0.5, 0.63, "Исходных флагов нет", transform=ax.transAxes, ha="center")
        ax.axhline(0.05, c="#8c5132", lw=1, ls="--", label="Порог 0,05")
        ax.set(title=start.strftime("%d.%m"), xlabel="Минуты от начала", xlim=(0, 60))
        ax.grid(alpha=0.18)
    axes[0].set(yscale="log", ylabel="Ранговая оценка", ylim=(0.001, 1.2))
    axes[0].legend(loc="lower left", fontsize=8)
    axes[0].figure.savefig(output / "early-candidates.png", facecolor="white", dpi=160)
    plt.close(axes[0].figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        return
    pressure, mode, events = E48["load"](False)
    baseline = E49["BASELINE"] / "results/full"
    hours = pd.read_csv(baseline / "hours.csv", parse_dates=["start"])
    with np.load(baseline / "native-score.npz", allow_pickle=False) as source:
        native, scores = source["flag"], source["score"]
    indices = np.flatnonzero(native)
    slots = indices // HOUR
    ticks = pd.date_range(E48["START"] + STEP, periods=len(pressure), freq=STEP)
    prior = pd.read_csv(E52["HERE"] / "results/candidates.csv", parse_dates=["time"])
    np.testing.assert_array_equal(prior["index"], indices)
    np.testing.assert_array_equal(prior.time, ticks[indices])
    np.testing.assert_allclose(prior.score, scores[indices], rtol=0, atol=5e-14)
    np.testing.assert_array_equal(prior.role, hours.role.to_numpy()[slots])
    eligible = np.r_[False, hours.covered.to_numpy()[:-1]]
    development = hours.role.eq("development").to_numpy()[slots]
    duration_started = perf_counter()
    cutoff = (E48["FIT_END"] - E48["START"]) // STEP
    training = training_phases(mode[:cutoff])
    age, _ = E51["phases"](mode)
    duration = duration_series(mode, age, training)
    age_seconds = (age * STEP.total_seconds()).astype(int)
    series_seconds = perf_counter() - duration_started
    candidate_started = perf_counter()
    duration, visible, peak = at_candidates(duration, indices)
    duration[~eligible[slots]] = np.nan
    phase = prior.statistic_phase_residual.to_numpy()
    joint, scales = combine(phase, duration, development)
    candidate_seconds = perf_counter() - candidate_started
    has_duration = np.isfinite(duration)
    has_phase = np.isfinite(phase)
    candidate = prior[["index", "time", "role", "score"]].copy()
    candidate["known_age_bins"] = visible
    candidate["peak_age_seconds"] = np.where(has_duration, age_seconds[peak], np.nan)
    candidate["peak_mode"] = np.where(has_duration, mode[peak], np.nan)
    candidate["status"] = np.select(
        [has_phase & has_duration, has_phase, has_duration], ["both", "residual", "duration"], default="unavailable"
    )
    bank_role = hours.role.eq("bank").to_numpy()
    summaries, outcomes, banks = [], [], []
    rank_seconds = 0.0
    for name, statistic in (("residual", phase), ("duration", duration), ("joint", joint)):
        rank_started = perf_counter()
        bank, tail = E49["bank_and_tails"](statistic, slots, eligible, bank_role)
        rank_seconds += perf_counter() - rank_started
        if name == "residual":
            np.testing.assert_allclose(tail, prior.tail_phase_residual, rtol=0, atol=1e-15)
        candidate[f"statistic_{name}"] = statistic
        candidate[f"tail_{name}"] = tail
        banks.append(
            {
                "method": name,
                "hours": len(bank),
                "nonempty_hours": int(np.isfinite(bank).sum()),
                "minimum_tail": 1 / (len(bank) + 1),
                "bank_candidates": int((bank_role[slots] & np.isfinite(tail)).sum()),
            }
        )
        for summary, outcome in E49["summarize"](pressure, hours, indices, native, tail, name, ticks, events):
            summaries.append(summary)
            outcomes.append(outcome)
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    candidate.to_csv(output / "candidates.csv", index=False)
    training.to_csv(output / "phase-bank.csv", index=False)
    pd.DataFrame(banks).to_csv(output / "banks.csv", index=False)
    pd.concat(summaries, ignore_index=True).to_csv(output / "summary.csv", index=False)
    pd.concat(outcomes, ignore_index=True).to_csv(output / "events.csv", index=False)
    metadata = {
        "combined_scales_residual_duration": scales.tolist(),
        "duration_series_seconds": series_seconds,
        "duration_at_candidates_seconds": candidate_seconds,
        "three_ranks_seconds": rank_seconds,
        "bins": len(pressure),
        "candidates": len(indices),
    }
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    plot(candidate, events, output)


if __name__ == "__main__":
    main()
