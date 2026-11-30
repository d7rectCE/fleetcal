"""Compare frozen pressure transforms at the original TP3 flags."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

HERE = Path(__file__).resolve().parent
E50 = runpy.run_path(str(HERE.parent / "E50-pressure-cycle-evidence/replay.py"), run_name="scale")
E51 = runpy.run_path(str(HERE.parent / "E51-tp3-operating-cycle/diagnose.py"), run_name="phase")
E49, E48 = E50["E49"], E50["E48"]
HOUR, CURRENT = E49["HOUR"], E49["CURRENT"]
STEP = pd.Timedelta(seconds=E48["STEP"])
METHODS = ("pressure", "level_residual", "phase_residual", "corridor")


def innovations(pressure, mode, ticks, boundary):
    age, _ = E51["phases"](mode)
    view = E51["frame_for"](pressure, mode, age, ticks)
    training = view[(view.time < boundary) & view.delta.notna()]
    residuals = []
    for profile in ("level", "phase"):
        keys = E51["PROFILES"][profile]
        fit = E51["fit_profile"](training, keys)
        center = view.join(fit["center"], on=keys).center.to_numpy()
        residuals.append(np.r_[np.nan, view.delta.to_numpy() - center])
    return np.column_stack((pressure, *residuals))


def features(series, indices, bounds):
    rows = np.full((len(indices), len(METHODS)), np.nan)
    lo, hi = bounds
    for row, stop in enumerate(indices + 1):
        edge = stop - CURRENT
        start = edge - HOUR
        if start < 0:
            continue
        previous, recent = series[start:edge], series[edge:stop]
        previous = previous[np.isfinite(previous).all(axis=1)]
        recent = recent[np.isfinite(recent).all(axis=1)]
        if len(previous) < 0.75 * HOUR or len(recent) < 0.75 * CURRENT:
            continue
        for j, (before, after) in enumerate(zip(previous.T, recent.T, strict=True)):
            rows[row, j] = wasserstein_distance(before, after)
        rows[row, -1] = (np.maximum(lo - recent[:, 0], 0) + np.maximum(recent[:, 0] - hi, 0)).mean()
    return rows


def smoke():
    pressure = np.r_[np.ones(HOUR), np.full(CURRENT, 2.0), 99.0]
    inputs = np.column_stack((pressure, pressure - 1, pressure * 0))
    candidate = np.array([HOUR + CURRENT - 1])
    np.testing.assert_array_equal(features(inputs, candidate, (0, 1.5)), [[1, 1, 0, 0.5]])
    np.testing.assert_array_equal(features(inputs[:-1], candidate, (0, 1.5)), [[1, 1, 0, 0.5]])
    inputs[: HOUR // 4 + 1, 2] = np.nan
    assert np.isnan(features(inputs, candidate, (0, 1.5))).all()
    E49["smoke"]()
    E51["smoke"]()


def plot(candidates, events, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = {
        "native_rank": "Скор детектора",
        "pressure": "Давление",
        "level_residual": "Остаток по уровню",
        "phase_residual": "Остаток по фазе",
        "corridor": "Коридор",
    }
    _, axes = plt.subplots(1, len(events), figsize=(11.0, 4.2), layout="constrained", sharey=True)
    for ax, (onset, end) in zip(axes, events, strict=True):
        selected = candidates.time.gt(onset) & candidates.time.le(min(end, onset + pd.Timedelta(hours=1)))
        points = candidates.loc[selected]
        minutes = (points.time - onset).dt.total_seconds() / 60
        for name, label in names.items():
            ax.scatter(minutes, points[f"tail_{name}"], s=22, label=label)
        for minute, status in zip(minutes, points.status, strict=True):
            ax.axvline(minute, linewidth=0.5, color="#718094", alpha=0.4)
            if status != "estimated":
                ax.text(minute, 0.75, "Нет оценки", ha="center", va="top", fontsize=8, color="#525f6b")
        if points.empty:
            ax.text(0.5, 0.59, "Исходных флагов нет", transform=ax.transAxes, ha="center", color="#525f6b")
        ax.axhline(0.05, linewidth=0.9, linestyle="--", color="#6c4836", label="Порог 0,05")
        ax.set(title=onset.strftime("%d.%m.%Y"), xlabel="Минуты от начала", xlim=(0, 62), ylim=(0.001, 1.2))
        ax.grid(alpha=0.16)
    axes[0].set(yscale="log", ylabel="Ранговый хвост")
    axes[0].legend(fontsize=7, frameon=False, loc="lower left")
    axes[0].figure.savefig(output / "event-ranks.png", dpi=160, facecolor="white")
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
    np.testing.assert_array_equal(native.reshape(-1, HOUR).sum(axis=1), hours["flags"])
    ticks = pd.date_range(E48["START"], periods=len(pressure), freq=STEP)
    indices = np.flatnonzero(native)
    slots = indices // HOUR
    roles = hours.role.to_numpy()[slots]
    eligible = np.r_[False, hours.covered.to_numpy()[:-1]]
    bank_role = hours.role.eq("bank").to_numpy()
    time_started = perf_counter()
    series = innovations(pressure, mode, ticks, E48["FIT_END"])
    profile_seconds = perf_counter() - time_started
    bounds = np.nanquantile(pressure[ticks < E48["FIT_END"]], [0.05, 0.95])
    time_started = perf_counter()
    raw = features(series, indices, bounds)
    supported = eligible[slots] & np.isfinite(raw).all(axis=1)
    standardized, fit = E50["normalize"](raw, scores[indices], supported, roles == "development")
    candidate_seconds = perf_counter() - time_started
    candidates = pd.DataFrame(
        {
            "index": indices,
            "time": ticks[indices] + STEP,
            "role": roles,
            "score": scores[indices],
            "status": np.select(
                [~eligible[slots], ~supported],
                ["prior_hour_incomplete", "phase_window_incomplete"],
                default="estimated",
            ),
        }
    )
    banks, summaries, outcomes = [], [], []
    time_started = perf_counter()
    native_statistic = np.where(supported, scores[indices], np.nan)
    statistics = dict(zip(("native_rank", *METHODS), (native_statistic, *standardized.T), strict=True))
    for name, values in statistics.items():
        bank, tails = E49["bank_and_tails"](values, slots, eligible, bank_role)
        candidates[f"statistic_{name}"] = values
        candidates[f"tail_{name}"] = tails
        bank_candidates = bank_role[slots]
        banks.append(
            {
                "method": name,
                "hours": len(bank),
                "nonempty_hours": int(np.isfinite(bank).sum()),
                "minimum_tail": 1 / (len(bank) + 1),
                "native_candidates_in_bank": int(bank_candidates.sum()),
                "supported_candidates_in_bank": int((bank_candidates & supported).sum()),
            }
        )
    rank_seconds = perf_counter() - time_started
    for name in statistics:
        for summary, outcome in E49["summarize"](
            pressure, hours, indices, native, candidates[f"tail_{name}"].to_numpy(), name, ticks + STEP, events
        ):
            summaries.append(summary)
            outcomes.append(outcome)
    summaries.append(E48["load_summary"](hours).query("role == 'test'").assign(method="native", level=np.nan))
    outcomes.append(E48["event_summary"](pressure, native, ticks + STEP, events).assign(method="native", level=np.nan))
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    candidates.to_csv(out / "candidates.csv", index=False)
    pd.DataFrame(banks).to_csv(out / "banks.csv", index=False)
    pd.concat(summaries, ignore_index=True).to_csv(out / "summary.csv", index=False)
    pd.concat(outcomes, ignore_index=True).to_csv(out / "events.csv", index=False)
    metadata = {
        "standardization": fit,
        "corridor": bounds.tolist(),
        "profile_seconds": profile_seconds,
        "candidate_seconds": candidate_seconds,
        "rank_seconds": rank_seconds,
        "candidate_count": len(candidates),
        "series_bytes": series.nbytes,
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    plot(candidates, events, out)


if __name__ == "__main__":
    main()
