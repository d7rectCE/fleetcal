"""Recalibrate complete CARE loss paths after applying log1p to hourly scaled errors."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E96_ROOT = EXPERIMENTS / "E96-care-threshold-transfer"
E96 = runpy.run_path(str(E96_ROOT / "replay.py"))
E95 = E96["E95"]
E75 = E96["E75"]
E13 = E96["E13"]
SITES = E96["SITES"]
ADDRESSES = E96["ADDRESSES"]


def evaluate_episode(args, old, profile, smoke):
    source, meta, hourly, flags, channels, exogenous = args
    frame, split, onset, _ = hourly
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    monitored = []

    def transform(_, losses, fit_stop):
        scaled, records = E95["scaled_losses"](context, losses, fit_stop)
        assert records == profile
        transformed = np.log1p(scaled)
        monitored.append(transformed)
        if smoke:
            changed = frame.copy()
            first = split + 3
            changed.iloc[first:] = changed.iloc[first:] + 3
            lag = E13["lagged_context"](changed, channels, exogenous)[:, [0, 2]]
            next_residuals, _ = source["residuals"](changed, fit_stop)
            again, next_records = E95["scaled_losses"](lag, np.abs(next_residuals["context"][:, :2]), fit_stop)
            assert records == next_records
            np.testing.assert_array_equal(transformed[:first], np.log1p(again[:first]))
        return transformed

    case, days, bank = E75["episode"](source, meta, hourly=hourly, status_hours=flags, score_losses=transform)
    assert all(row["end_exclusive"] <= frame.index[split] for row in bank)
    if "prediction_start" in old:
        case["prediction_start"] = frame.index[split].isoformat()
    excluded = E95["TIMING"]
    assert {k: v for k, v in case.items() if k not in excluded} == {k: v for k, v in old.items() if k not in excluded}
    assert bool(monitored) == case["available"]
    if not days:
        return case, days, [], [None, None]
    table = pd.DataFrame(days)
    assert table.start.tolist() == frame.index[split :: E96["DAY"]].tolist()
    normal, targets = E96["path_endpoints"](monitored[0], split, onset, case, table)
    return case, days, normal, targets


def paired_targets(baseline, candidate):
    report = {}
    for i, address in enumerate(ADDRESSES):
        old = {x["episode"]: x["delay"][i] for x in baseline if x["timely"][i] is True}
        new = {x["episode"]: x["delay"][i] for x in candidate if x["timely"][i] is True}
        report[address] = {
            "gained": {k: new[k] for k in sorted(new.keys() - old.keys())},
            "lost": {k: old[k] for k in sorted(old.keys() - new.keys())},
            "common_delay": {k: [old[k], new[k]] for k in sorted(old.keys() & new.keys())},
        }
    return report


def evaluate(site, smoke):
    folder = E96["E95_ROOT"] / "results"
    baseline = json.loads((folder / f"episodes-{site}.json").read_text(encoding="utf-8"))
    by_event = {x["episode"]: x for x in baseline}
    profiles = json.loads((folder / f"scales-{site}.json").read_text(encoding="utf-8"))
    by_scale = {x["episode"]: x["scales"] for x in profiles}
    before = pd.read_csv(folder / f"decisions-{site}.csv", parse_dates=["start"])
    cases, days, normal, targets = [], [], [], [[], []]
    for j, args in enumerate(E95["site_inputs"](site)):
        episode = args[1].event_id
        case, predicted, peaks, windows = evaluate_episode(args, by_event[episode], by_scale.get(episode), smoke)
        cases.append(case)
        days.extend(predicted)
        normal.extend(peaks)
        for i, interval in enumerate(windows):
            if interval is not None:
                assert len(interval) <= 2
                padded = np.pad(interval, ((0, 2 - len(interval)), (0, 0)), constant_values=E96["MISSING"])
                targets[i].append((episode, padded))
        if smoke and j == 2:
            break
    if smoke:
        before = before[before.episode.isin([x["episode"] for x in cases])].reset_index(drop=True)
        baseline = [by_event[x["episode"]] for x in cases]
    after = pd.DataFrame(days)
    keys = ["episode", "asset", "label", "start", "calendar_hours", "paired_hours"]
    pd.testing.assert_frame_equal(before[keys], after[keys], check_dtype=False)
    old = E75["summary"](baseline, before)
    new = E75["summary"](cases, after)
    result = {
        "baseline": old,
        "log": new,
        "paired_false": E95["paired"](before, after),
        "paired_targets": paired_targets(baseline, cases),
        "observed_screen": E95["screen"](old, new),
    }
    return result, cases, after, E96["collect_series"](normal, targets)


def chart(results, path):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.6), layout="constrained")
    x = np.arange(6)
    labels = [f"{site}\n{target}" for site in SITES for target in ("мощность", "масло")]
    for i, (name, label) in enumerate((("baseline", "Режимная шкала E95"), ("log", "Логарифм до накопления"))):
        budgets, hits = [], []
        for site in SITES:
            summary = results[site][name]
            for model in summary["models"]:
                budgets.append(model["false"] / summary["normal_scored_days"])
                hits.append(model["hits"] / model["target"])
        for axis, y in zip(axes, (budgets, hits), strict=True):
            axis.bar(x + (i - 0.5) * 0.34, y, width=0.34, label=label)
    axes[0].set_ylabel("Ложных адресов за сутки")
    axes[1].set_ylabel("Доля целевых эпизодов в срок")
    for axis, cutoff in zip(axes, (0.025, 0.60), strict=True):
        axis.axhline(cutoff, color="0.45", linestyle="--")
        axis.set_xticks(x, labels, fontsize=9)
    axes[0].legend(fontsize=9)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    data = {site: evaluate(site, args.smoke) for site in SITES}
    if args.smoke:
        print("Passed frozen scales, causal prefix, exact goal, and first-alarm checks.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    streams = {site: entry[3] for site, entry in data.items()}
    results = {}
    scores = {}
    curves = {}
    for site, (result, episodes, decisions, rows) in data.items():
        results[site] = result
        (out / f"episodes-{site}.json").write_text(json.dumps(episodes, indent=2, allow_nan=False), encoding="utf-8")
        decisions.to_csv(out / f"decisions-{site}.csv", index=False)
        for name, series in zip(ADDRESSES, rows, strict=True):
            scores.update({f"{site}_{name}_{key}": value for key, value in series.items()})
    # A site-independent multiplier uses only normal days outside the held-out site.
    transfer = {site: E96["transfer"](streams, site) for site in SITES}
    for site, held in transfer.items():
        for i, name in enumerate(ADDRESSES):
            comparison = held["models"][name]
            old_hits = results[site]["baseline"]["models"][i]["hits"]
            comparison["e95_hits"] = old_hits
        held["preserves_e95_within_budget"] = bool(
            all(40 * row["false"] <= row["days"] and row["hits"] >= row["e95_hits"] for row in held["models"].values())
        )
    frontier = {}
    for i, name in enumerate(ADDRESSES):
        scopes = {site: {site: streams[site][i]} for site in SITES}
        scopes["common"] = {site: streams[site][i] for site in SITES}
        comparisons = {}
        for scope, collection in scopes.items():
            result = {}
            comparisons[scope] = E96["frontier"](collection, result)
            curves.update({f"{name}_{scope}_{k}": v for k, v in result.items()})
        frontier[name] = comparisons
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": results,
        "transfer": transfer,
        "frontier": frontier,
        "c_oil_frontier_expanded": frontier["gearbox_oil"]["C"]["sites"]["C"]["hits"] >= 2,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "scores.npz", **scores)
    np.savez_compressed(out / "curves.npz", **curves)
    chart(results, out / "comparison.png")
    print({site: result["observed_screen"] for site, result in results.items()})


if __name__ == "__main__":
    main()
