"""Separate calendar-hour risk resets from a causal ten-minute loss window."""

import argparse
import json
import platform
import runpy
from itertools import product
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E99_ROOT = HERE.parent / "E99-metropt-phase-loss"
E99 = runpy.run_path(str(E99_ROOT / "replay.py"))
E71 = E99["E71"]
START, STEP, BINS = (E99[name] for name in ("START", "STEP", "BINS"))
MODES = ("cumulative", "rolling", "reset")
CLOCKS = {name: E99["CLOCKS"][name] for name in ("minute", "five_minutes")}
WINDOW = 60
OIL = 1


def rolling_minutes(loss):
    windows = np.lib.stride_tricks.sliding_window_view(loss, WINDOW, axis=0)[::6]
    good = windows.mean(axis=-1)
    out = np.full((len(loss) // 6, loss.shape[1]), np.nan)
    out[WINDOW // 6 - 1 :] = good
    return out.reshape(-1, 60, loss.shape[1])


def physical_windows(events, minute_grid):
    return [
        (minute_grid > start) & (minute_grid <= min(end, start + pd.Timedelta(minutes=10))) for start, end in events
    ]


def event_results(hours, alerts, events, target):
    clock = hours.to_numpy()[:, None] + alerts * np.timedelta64(1, "m")
    rows = []
    for (start, end), wanted in zip(events, target, strict=True):
        deadline = min(end, start + pd.Timedelta(minutes=10))
        scope = (hours < deadline) & (hours + pd.Timedelta(hours=1) > start)
        hit = (alerts > 0) & (clock > start) & (clock <= deadline)
        before = scope[:, None] & (alerts > 0) & (clock <= start)
        rows.append(
            {
                "start": start.isoformat(),
                "target": wanted,
                "delay": [
                    float((clock[h, j][0] - start) / pd.Timedelta(minutes=1)) if np.any(h) else None
                    for j, h in enumerate(hit.T)
                ],
                "early": before.any(axis=0).tolist(),
            }
        )
    return rows


def profile_frontier(scores, normal, windows, allowed, *, common=False):
    """Choose possible true first releases, then retain the most protective profile."""
    selections = [np.argwhere(w & np.isfinite(scores)) for w in windows]
    minimum = [None] * (len(windows) + 1)
    best = None
    count = 0
    for selected in product(*[[(None, None), *map(tuple, entry)] for entry in selections]):
        cutoff = np.full(scores.shape[1], np.inf)
        for hour, phase in selected:
            if hour is not None:
                cutoff[phase] = min(cutoff[phase], np.nextafter(scores[hour, phase], -np.inf))
        if common:
            cutoff.fill(cutoff.min())
        crossing = scores > cutoff
        first = crossing.argmax(axis=1)
        occurs = crossing.any(axis=1)
        hit = [bool((window[np.arange(len(first)), first] & occurs).any()) for window in windows]
        found = sum(hit)
        wrong = int(occurs[normal].sum())
        count += 1
        for k in range(found + 1):
            minimum[k] = wrong if minimum[k] is None else min(minimum[k], wrong)
        if wrong <= allowed and (best is None or (found, -wrong) > best[0]):
            best = (found, -wrong), cutoff.copy(), hit
    (_, false), cutoff, hit = best
    return {
        "assignments": count,
        "available_reviews": [len(s) for s in selections],
        "minimum_false_for_hits": minimum,
        "allowed_false": allowed,
        "best_false": -false,
        "best_hits": hit,
        "best_profile": [float(x) if np.isfinite(x) else None for x in cutoff],
    }


def check_frontier():
    # The early review of hour zero must not consume the only address before its event.
    scores = np.array([[3.0, 2.0], [1.0, 1.0], [2.0, 1.5]])
    a = np.array([[False, True], [False, False], [False, False]])
    b = np.array([[False, False], [True, False], [False, False]])
    result = profile_frontier(scores, [2], [a, b], allowed=1)
    assert result["best_hits"] == [True, False]
    assert result["minimum_false_for_hits"] == [0, 0, None]


def charts(summary, path):
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    x = np.arange(4)
    labels = ("С начала часа", "10 мин с предысторией", "10 мин внутри часа")
    for i, name in enumerate(MODES):
        values = [
            count / summary["test_hours"]
            for clock in CLOCKS
            for count in summary["schedules"][clock][name]["test_false"]
        ]
        ax.bar(x + (i - 1) * 0.24, values, width=0.24, label=labels[i])
    ax.axhline(0.025, color="0.45", linestyle="--")
    ax.set_xticks(x, ["Давление\n1 мин", "Масло\n1 мин", "Давление\n5 мин", "Масло\n5 мин"])
    ax.set_ylabel("Ложных адресов за час")
    ax.legend(fontsize=9)
    fig.savefig(path, dpi=145)
    plt.close(fig)


def replay(smoke):
    calendar, events, values = E71["load"]()
    ticks = pd.date_range(START, periods=len(values), freq=STEP)
    with np.load(E71["SOURCE"] / "telemetry-10s.npz", allow_pickle=False) as source:
        mode = source["mode"][: len(ticks)]
    loss, _, _ = E99["errors"](values, mode, ticks)
    with np.load(E99_ROOT / "results/paths.npz", allow_pickle=False) as source:
        bank, test, hours = source["bank"], source["test"], source["hours"]
        reference = {name: source[f"{name}_release"][:, 1] for name in CLOCKS}
        finite_reference = {name: source[f"{name}_pool_release"][:, 1] for name in CLOCKS}
    offset = (pd.Timestamp(hours[0]) - START) // pd.Timedelta(hours=1)
    end = json.loads((E99_ROOT / "results/summary.json").read_text(encoding="utf-8"))
    wanted = [row["deadlines"]["10"]["target"][1] for row in end["schedules"]["minute"]["events"]]
    assert np.sum(wanted, axis=0).tolist() == [0, 2]

    cumulative = E99["whole_scores"](loss.reshape(-1, BINS, 2, 2))[:, :, 1]
    rolling = rolling_minutes(loss[:, 1])
    reset = rolling.copy()
    reset[:, : WINDOW // 6 - 1] = np.nan
    if smoke:
        check_frontier()
        sample = np.arange(BINS * 2, dtype=float)[:, None]
        sample[BINS - 30] = np.nan
        windows = rolling_minutes(sample)
        assert np.isnan(windows[1, :5]).all()
        assert windows[1, 5, 0] == np.mean(sample[BINS - 24 : BINS + 36])
        assert windows[0, 9, 0] == 29.5

    schedules = {}
    arrays = {"hours": hours, "bank": bank, "test": test}
    for clock, minutes in CLOCKS.items():
        minute_grid = calendar.to_numpy()[:, None] + minutes[None, :] * np.timedelta64(1, "m")
        windows = physical_windows(events, minute_grid)
        targets = [mask for mask, target in zip(windows, wanted, strict=True) if target[OIL]]
        scenarios = {}
        for name, paths in zip(MODES, (cumulative, rolling, reset), strict=True):
            score = paths[:, minutes - 1]
            bank_paths = score[offset + bank]
            maxima = np.where(np.isfinite(bank_paths), bank_paths, -np.inf).max(axis=1)
            assert np.isfinite(maxima).all()
            cut = np.array([E99["threshold"](row) for row in maxima.T])
            release = E99["first_release"](score, cut, minutes)
            finite = np.empty((len(bank), 2), dtype=int)
            for i, path in enumerate(bank_paths):
                rest = np.delete(maxima, i, axis=0)
                local = np.array([E99["threshold"](row) for row in rest.T])
                finite[i] = E99["first_release"](path, local, minutes)
            if name == "cumulative":
                np.testing.assert_array_equal(release, reference[clock])
                np.testing.assert_array_equal(finite, finite_reference[clock])
            assert np.all((finite > 0).sum(axis=0) <= len(bank) // 40)
            normal_flags = release[offset + test]
            cases = event_results(calendar, release, events, wanted)
            for i, case in enumerate(cases):
                if name == "cumulative":
                    saved = end["schedules"][clock]["events"][i]["deadlines"]["10"]
                    assert case["delay"] == saved["delay"][1] and case["early"] == saved["preempted_hours"][1]
            scenarios[name] = {
                "cutoff": cut.tolist(),
                "test_false": (normal_flags > 0).sum(axis=0).tolist(),
                "finite_false": (finite > 0).sum(axis=0).tolist(),
                "interval": E99["intervals"](calendar[offset + test], normal_flags),
                "events": cases,
                "frontier_oil": profile_frontier(score[:, :, OIL], offset + test, targets, len(test) // 40),
                "common_oil": profile_frontier(score[:, :, OIL], offset + test, targets, len(test) // 40, common=True),
            }
            arrays[f"{clock}_{name}_release"] = release
            arrays[f"{clock}_{name}_finite"] = finite
        schedules[clock] = scenarios
    main = schedules["minute"]["rolling"]
    passes = all(40 * false <= len(test) for false in main["test_false"]) and all(
        case["delay"][OIL] is not None for case in main["events"] if case["target"][OIL]
    )
    return {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "bank_hours": len(bank),
        "test_hours": len(test),
        "primary_passes": passes,
        "schedules": schedules,
    }, arrays


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    result, arrays = replay(args.smoke)
    if args.smoke:
        print("Passed temporal boundaries, recovery after gaps, first-release frontier and E99 parity.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    charts(result, out / "comparison.png")


if __name__ == "__main__":
    main()
