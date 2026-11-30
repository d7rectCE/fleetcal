"""Test a six-hour deadline with a one-day false alarm budget."""

import argparse
import json
import runpy
import sys
from importlib import import_module
from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal
from scipy.stats import binomtest

from fleetcal.period import PeriodCalibration, strict_threshold

HERE = Path(__file__).resolve().parent
E57 = HERE.parent / "E57-candidate-calibration"
sys.path.insert(0, str(E57))
source = import_module("paths")
previous = runpy.run_path(str(E57 / "run.py"))
HOURS = 24
WINDOW = 6
WARM = 168
ALPHA = 0.05
RANK_LEVEL = 0.04
MIN_DETECTION = 0.60
SHIFT = 8.0
COHORTS = ((76301, 76302, 76303), (76311, 76312, 76313))
METHODS = ("mean6", "ph_replay", "ph_stock")


def loss_paths(seed, count):
    innovations = np.random.default_rng(seed).standard_t(4, (count, WARM + HOURS)) * 6
    return np.abs(signal.lfilter([1], [1, -0.45], innovations, axis=1))


def scores(paths):
    head = paths[:, -(HOURS + WINDOW - 1) :]
    mean = np.lib.stride_tricks.sliding_window_view(head, WINDOW, axis=1).mean(axis=2)
    ph = []
    for path in paths:
        contrast, flags = source.continuous_score(path, 30, 0.005, 50.0, 0.9999)
        ph.append(np.where(flags[-HOURS:], contrast[-HOURS:], -np.inf))
    return {"mean6": mean, "ph_replay": np.stack(ph)}


def calibrate(bank):
    maxima = {name: np.nanmax(value, axis=1) for name, value in bank.items()}
    mean_cal = PeriodCalibration(maxima["mean6"], horizon=HOURS, level=RANK_LEVEL)
    ph_cutoff = strict_threshold(np.sort(maxima["ph_replay"]), RANK_LEVEL)
    return {"mean6": mean_cal.threshold, "ph_replay": float(ph_cutoff), "ph_stock": -np.inf}, maxima


def first_crossing(values, cutoff):
    crossed = values > cutoff
    return np.where(crossed.any(axis=1), crossed.argmax(axis=1), -1)


def first_by_method(stats, thresholds):
    return {key: first_crossing(stats["ph_replay" if key == "ph_stock" else key], thresholds[key]) for key in METHODS}


def rate(count, total, side):
    interval = binomtest(int(count), total, alternative=side).proportion_ci(confidence_level=0.95)
    return {
        "count": int(count),
        "total": int(total),
        "estimate": count / total,
        "ci95": [float(interval.low), float(interval.high)],
    }


def outcome(first, start):
    issued = first >= 0
    early = issued & (first < start)
    timely = issued & (first >= start) & (first < start + WINDOW)
    late = issued & (first >= start + WINDOW)
    assert int((early | timely | late).sum()) == int(issued.sum())
    delays = first[timely] - start[timely] + 1
    return {
        "timely": rate(int(timely.sum()), len(first), "greater"),
        "early": int(early.sum()),
        "late": int(late.sum()),
        "no_alert": int((~issued).sum()),
        "median_delay_hours": float(np.median(delays)) if delays.size else None,
    }


def synthetic(seeds, bank_size, null_size, alt_size):
    start_time = perf_counter()
    threshold, maxima = calibrate(scores(loss_paths(seeds[0], bank_size)))
    test = loss_paths(seeds[1], null_size)
    starts = np.random.default_rng(seeds[2]).integers(6, HOURS - WINDOW + 1, size=alt_size)
    alt = test[:alt_size].copy()
    alt[np.arange(alt_size)[:, None], WARM + starts[:, None] + np.arange(WINDOW)] += SHIFT
    null_first = first_by_method(scores(test), threshold)
    alt_first = first_by_method(scores(alt), threshold)

    methods = {}
    for name in METHODS:
        evaluation = outcome(alt_first[name], starts)
        evaluation["null"] = rate(int((null_first[name] >= 0).sum()), null_size, "less")
        evaluation["threshold"] = threshold[name] if name != "ph_stock" else None
        methods[name] = evaluation
    main = methods["mean6"]
    passed = main["null"]["ci95"][1] <= ALPHA and main["timely"]["ci95"][0] >= MIN_DETECTION
    values = {"starts": starts, **{f"bank_{name}": values for name, values in maxima.items()}}
    for name in METHODS:
        values[f"null_{name}"] = null_first[name]
        values[f"alt_{name}"] = alt_first[name]
    return {
        "seeds": seeds,
        "methods": methods,
        "main_passed": bool(passed),
        "elapsed_s": perf_counter() - start_time,
    }, values


def first_by_date(score, cutoff):
    filtered = score[score > cutoff]
    return filtered.index.to_series().groupby(filtered.index.normalize()).first()


def archive(output):
    frame, _ = source.field_data()
    mean = frame.loss.rolling(WINDOW, min_periods=WINDOW).mean()
    ph = source.native_flags(frame.loss)
    measured = frame.loss.resample("D").count()
    past = frame.loss.rolling(HOURS + WINDOW - 1, min_periods=HOURS + WINDOW - 1).count()
    complete = past.resample("D").last().eq(HOURS + WINDOW - 1)
    event_day = frame.soft_event.resample("D").max()
    proxy = complete & ~event_day
    bank_days = proxy.loc["2022"].loc[lambda series: series].index

    mean_bank = mean.resample("D").max().reindex(bank_days).to_numpy()
    ph_bank = ph.resample("D").max().reindex(bank_days).fillna(-np.inf).to_numpy()
    thresholds, _ = calibrate({"mean6": mean_bank[:, None], "ph_replay": ph_bank[:, None]})
    first = {
        "mean6": first_by_date(mean, thresholds["mean6"]),
        "ph_replay": first_by_date(ph, thresholds["ph_replay"]),
        "ph_stock": first_by_date(ph, thresholds["ph_stock"]),
    }

    event_list, cutoff = previous["episodes"](frame)
    days = pd.DataFrame({"observations": measured, "complete_with_history": complete, "normal_proxy": proxy})
    for name, values in first.items():
        days[name] = values
    archive_days = days.loc["2023":"2024"]
    archive_days.to_csv(output / "archive_days.csv", index_label="day")
    event_rows = []
    for start, subsequent_mae in event_list:
        deadline = start + pd.Timedelta(hours=WINDOW)
        row = {"start": start, "deadline": deadline, "next_block_mae": subsequent_mae}
        for name, values in first.items():
            hits = values[(values >= start) & (values < deadline)]
            row[name] = hits.iloc[0] if not hits.empty else pd.NaT
        row["ph_candidate"] = bool(((ph.index >= start) & (ph.index < deadline)).any())
        event_rows.append(row)
    events = pd.DataFrame(event_rows)
    events.to_csv(output / "archive_episodes.csv", index=False)
    by_year = []
    for year in ("2023", "2024"):
        year_days = archive_days.loc[year]
        event_rows_year = events[events.start.dt.year == int(year)]
        denominator = year_days[year_days.normal_proxy]
        by_year.append(
            {
                "year": year,
                "calendar_days": len(year_days),
                "observed_complete": int(year_days.complete_with_history.sum()),
                "proxy_days": len(denominator),
                "episodes": len(event_rows_year),
                "methods": {
                    name: {
                        "alerts_on_proxy": int(denominator[name].notna().sum()),
                        "timely": int(event_rows_year[name].notna().sum()),
                    }
                    for name in METHODS
                },
                "episodes_with_raw_ph_candidate": int(event_rows_year.ph_candidate.sum()),
                "mean6_hits_without_raw_ph": int((event_rows_year.mean6.notna() & ~event_rows_year.ph_candidate).sum()),
            }
        )
    return {
        "bank_days": len(bank_days),
        "ph_bank_days_without_flags": int(np.isneginf(ph_bank).sum()),
        "rank_floor": 1 / (1 + len(bank_days)),
        "thresholds": {key: value for key, value in thresholds.items() if key != "ph_stock"},
        "episode_cutoff": cutoff,
        "years": by_year,
    }


def plot_result(cohorts, path):
    labels = {"mean6": "Среднее за 6 ч", "ph_replay": "Калиброванный PH", "ph_stock": "Штатный PH"}
    colors = {"mean6": "#174868", "ph_replay": "#9a512d", "ph_stock": "#386751"}
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4), layout="constrained")
    for index, name in enumerate(METHODS):
        positions = np.arange(1, len(cohorts) + 1) + (index - 1) * 0.14
        rows = [cohort["methods"][name] for cohort in cohorts]
        for axis, metric in zip(axes, ("null", "timely")):
            rates = 100 * np.array([row[metric]["estimate"] for row in rows])
            bounds = 100 * np.array([row[metric]["ci95"][1 if metric == "null" else 0] for row in rows])
            errors = np.abs(bounds - rates)
            zero = np.zeros_like(errors)
            yerr = [zero, errors] if metric == "null" else [errors, zero]
            axis.errorbar(positions, rates, yerr=yerr, fmt="o", capsize=4, color=colors[name], label=labels[name])
    for axis, title, target in zip(axes, ("Ложный выпуск за сутки", "Обнаружение за 6 ч"), (ALPHA, MIN_DETECTION)):
        axis.axhline(100 * target, linestyle="--", color="#66717a")
        axis.set(
            title=title, xlabel="Когорта", ylabel="Доля суток, %", ylim=(0, None), xticks=[1, 2], xlim=(0.55, 2.45)
        )
    axes[1].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def check_contract():
    found = first_crossing(np.array([[4, 4, 5], [0, 0, 0], [6, 4, 9]]), 4)
    np.testing.assert_array_equal(found, [2, -1, 0])
    start = np.full(5, 7)
    result = outcome(np.array([6, 7, 12, 13, -1]), start)
    assert result["early"] == result["late"] == result["no_alert"] == 1
    assert result["timely"]["count"] == 2 and result["median_delay_hours"] == 3.5
    path = np.arange(WARM + HOURS, dtype=float)
    observed = scores(path[None, :])["mean6"][0]
    expected = [path[end - WINDOW + 1 : end + 1].mean() for end in range(WARM, WARM + HOURS)]
    np.testing.assert_allclose(observed, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_contract()
    if args.smoke:
        for bank_size in (49, 99, 199):
            outcome_small, _ = synthetic(COHORTS[0], bank_size, 50, 20)
            json.dumps(outcome_small, allow_nan=False)
        print("Smoke: crossing, deadline, rolling window, and three synthetic sizes passed.")
        return

    start = perf_counter()
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    cohorts, arrays = [], {}
    for index, seeds in enumerate(COHORTS, start=1):
        summary, values = synthetic(seeds, 3999, 8000, 2000)
        cohorts.append(summary)
        arrays.update({f"cohort_{index}_{key}": value for key, value in values.items()})
    results = {"synthetic": cohorts, "archive": archive(out)}
    np.savez_compressed(out / "synthetic_paths.npz", **arrays)
    plot_result(cohorts, out / "comparison.png")
    results["elapsed_s"] = perf_counter() - start
    (out / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()
