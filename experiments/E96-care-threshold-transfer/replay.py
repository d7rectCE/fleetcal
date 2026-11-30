"""Audit CARE first-alarm threshold feasibility and held-site transfer."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E95_ROOT = EXPERIMENTS / "E95-care-conditional-scale"
E95 = runpy.run_path(str(E95_ROOT / "replay.py"))
E75 = E95["E75"]
E13 = E95["E13"]
HOUR = E75["HOUR"]
DAY = E75["DAY"]
ADDRESSES = E75["ADDRESSES"]
SITES = ("A", "B", "C")
MODES = ("raw", "scaled")
POLICY = LossPathPolicy(DAY, range(1, DAY + 1), minimum_targets=6)
MISSING = -np.inf


def archive(site, mode):
    if mode == "scaled":
        folder, suffix = E95_ROOT, f"-{site}"
    elif site == "C":
        folder, suffix = E95["E75_ROOT"], ""
    else:
        folder, suffix = E95["E94_ROOT"], f"-{site}"
    past = folder / "results"
    cases = json.loads((past / f"episodes{suffix}.json").read_text(encoding="utf-8"))
    rows = pd.read_csv(
        past / f"decisions{suffix}.csv",
        parse_dates=["start"],
        converters={f"{address}_cutoff": float for address in ADDRESSES},
    )
    return {x["episode"]: x for x in cases}, {k: g for k, g in rows.groupby("episode", sort=False)}


def normal_peaks_and_intervals(args, case, table, mode):
    source, _, hourly, _, channels, exogenous = args
    frame, split, onset, _ = hourly
    fit_end = source["FIT_HOURS"]
    assert table.start.tolist() == frame.index[split::DAY].tolist()
    residuals, fit_pairs = source["residuals"](frame, fit_end)
    assert fit_pairs == case["fit_pairs"]
    losses = np.abs(residuals["context"][:, :2])
    if mode == "scaled":
        context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
        losses, _ = E95["scaled_losses"](context, losses, fit_end)
    return path_endpoints(losses, split, onset, case, table)


def path_endpoints(losses, split, onset, case, table, *, policy=POLICY):
    positions = []
    normal = []
    timely = [None, None]
    deadline = onset + DAY * HOUR

    for i, row in enumerate(table.itertuples(index=False)):
        current = losses[split + i * DAY : split + (i + 1) * DAY]
        times = row.start + HOUR * np.arange(1, len(current) + 1)
        assert (len(current), np.isfinite(current).all(axis=1).sum()) == (row.calendar_hours, row.paired_hours)
        early = times <= onset
        during = (times > onset) & (times <= deadline)
        peaks = []
        window = []
        for j, address in enumerate(ADDRESSES):
            cutoff = getattr(row, f"{address}_cutoff")
            assert np.isfinite(cutoff) and cutoff > 0
            daily_losses = [*E75["loss_values"](current[:, j]), *([None] * (DAY - len(current)))]
            scores = np.fromiter(
                (x if x is not None else MISSING for x in policy.scores(daily_losses)),
                dtype=float,
            )[: len(current)]
            relative = scores / cutoff
            exceed = np.flatnonzero(relative > 1)
            previous = getattr(row, f"{address}_alert")
            observed = int(exceed[0] + 1) if len(exceed) else None
            assert observed == (int(previous) if pd.notna(previous) else None)
            peaks.append(relative.max(initial=MISSING))
            if during.any():
                window.append([relative[early].max(initial=MISSING), relative[during].max(initial=MISSING)])
                if exceed.size and during[exceed[0]] and timely[j] is None:
                    timely[j] = float((times[exceed[0]] - onset) / HOUR)
        if case["label"] == "normal" and row.calendar_hours == DAY and row.paired_hours >= 18:
            normal.append((row.asset, peaks))
        if window:
            positions.append(window)

    targets = [None, None]
    if positions:
        cases = np.asarray(positions).transpose(1, 0, 2)
        for j, needed in enumerate(case["targets"]):
            if needed:
                assert (timely[j] is not None) == case["timely"][j]
                if timely[j] is not None:
                    assert timely[j] == case["delay"][j]
                targets[j] = cases[j]
    assert [x is not None for x in targets] == [x is True for x in case["targets"]]
    return normal, targets


def assemble(site, smoke):
    past = {mode: archive(site, mode) for mode in MODES}
    measures = {mode: {"normals": [], "targets": [[], []]} for mode in MODES}
    for j, args in enumerate(E95["site_inputs"](site)):
        episode = args[1].event_id
        for mode, (cases, days) in past.items():
            case = cases[episode]
            if not case["available"]:
                assert episode not in days
                continue
            normal, targets = normal_peaks_and_intervals(args, case, days[episode], mode)
            measures[mode]["normals"].extend(normal)
            for i, window in enumerate(targets):
                if window is not None:
                    assert len(window) <= 2
                    padded = np.pad(window, ((0, 2 - len(window)), (0, 0)), constant_values=MISSING)
                    measures[mode]["targets"][i].append((episode, padded))
        if smoke and j == 2:
            break

    return {mode: collect_series(sample["normals"], sample["targets"]) for mode, sample in measures.items()}


def collect_series(normals, targets):
    ids = np.array([x[0] for x in normals], dtype=int)
    peaks = np.asarray([x[1] for x in normals], dtype=float).reshape(-1, 2)
    return [
        {
            "assets": ids,
            "normal": peaks[:, i],
            "events": np.array([x[0] for x in targets[i]], dtype=int),
            "windows": np.asarray([x[1] for x in targets[i]], dtype=float).reshape(-1, 2, 2),
        }
        for i in range(2)
    ]


def evaluate_at(rows, cutoffs):
    pre, response = rows["windows"][..., 0], rows["windows"][..., 1]
    comparisons = (pre <= cutoffs[:, None, None]) & (response > cutoffs[:, None, None])
    hits = comparisons.any(axis=-1)
    false = rows["normal"] > cutoffs[:, None]
    return false, hits


def minimum_cutoff(rows):
    peaks = rows["normal"]
    index = len(peaks) - len(peaks) // 40 - 1
    return max(1.0, np.partition(peaks, index)[index]) if len(peaks) else 1.0


def release_summary(data, cutoff):
    false, hits = evaluate_at(data, np.array([cutoff]))
    _, baseline = evaluate_at(data, np.array([1.0]))
    return {
        "false": int(false.sum()),
        "days": len(data["normal"]),
        "hits": int(hits.sum()),
        "target": len(data["events"]),
        "baseline_hits": int(baseline.sum()),
        "gained": data["events"][hits[0] & ~baseline[0]].tolist(),
        "lost": data["events"][~hits[0] & baseline[0]].tolist(),
    }


def frontier(collection, trace):
    values = np.concatenate([np.array([1.0]), *[np.r_[r["normal"], r["windows"].ravel()] for r in collection.values()]])
    candidates = np.unique(values[np.isfinite(values) & (values >= 1)])
    false, detected = [], []
    for rows in collection.values():
        error, alarm = evaluate_at(rows, candidates)
        false.append(error.sum(axis=1))
        detected.append(alarm.sum(axis=1))
    counts = np.column_stack(false)
    hits = np.column_stack(detected)
    normal = np.array([len(r["normal"]) for r in collection.values()])
    target = np.array([len(r["events"]) for r in collection.values()])
    allowed = np.flatnonzero(np.all(40 * counts <= normal, axis=1))
    fraction = (hits / np.maximum(1, target)).min(axis=1)
    best = allowed[
        np.lexsort((-candidates[allowed], -counts[allowed].sum(axis=1), hits[allowed].sum(axis=1), fraction[allowed]))[
            -1
        ]
    ]
    trace.update({"threshold": candidates, "false": counts, "hits": hits})
    return {
        "threshold_candidates": len(candidates),
        "minimum_feasible_multiplier": float(candidates[allowed[0]]),
        "multiplier": float(candidates[best]),
        "nominal_blocked": {
            site: int((rows["windows"][..., 0] > 1).any(axis=1).sum()) for site, rows in collection.items()
        },
        "sites": {site: release_summary(rows, candidates[best]) for site, rows in collection.items()},
        "allows_sixty_percent": bool(np.all(target > 0) and fractional_hits(hits[best], target)),
    }


def fractional_hits(hits, targets):
    return np.all(5 * hits >= 3 * targets)


def transfer(data, held):
    others = tuple(site for site in SITES if site != held)
    multipliers = [float(max(minimum_cutoff(data[site][i]) for site in others)) for i in range(2)]
    models = [release_summary(row, multiplier) for row, multiplier in zip(data[held], multipliers, strict=True)]
    ids = data[held][0]["assets"]
    assert np.array_equal(ids, data[held][1]["assets"])
    false_rows = np.column_stack(
        [row["normal"] > multiplier for row, multiplier in zip(data[held], multipliers, strict=True)]
    )
    clusters = pd.Series(false_rows.sum(axis=1)).groupby(ids)
    interval = E75["clustered_interval"](clusters.sum().to_numpy(), clusters.size().to_numpy())
    qualifies = bool(
        len(ids)
        and all(40 * row["false"] <= len(ids) for row in models)
        and 20 * sum(row["false"] for row in models) <= len(ids)
        and all(row["hits"] >= row["baseline_hits"] for row in models)
    )
    hit_goal = all(row["target"] and 5 * row["hits"] >= 3 * row["target"] for row in models)
    baseline = {"A": E95["E94_ROOT"], "B": E95["E94_ROOT"], "C": E95["E75_ROOT"]}[held]
    published = json.loads((baseline / "results/summary.json").read_text(encoding="utf-8"))
    coverage = published if held == "C" else published["sites"][held]
    sufficient = (
        coverage["normal_with_rank"] >= 20
        and coverage["normal_scored_days"] >= 200
        and coverage["normal_scored_assets"] >= 12
        and all(row["target"] >= 10 and row["target_assets"] >= 8 for row in coverage["models"])
    )
    return {
        "learned_on": list(others),
        "multipliers": multipliers,
        "models": dict(zip(ADDRESSES, models, strict=True)),
        "interval": interval,
        "preserves_baseline_within_budget": qualifies,
        "meets_detection_and_budget": bool(qualifies and hit_goal),
        "passes": bool(qualifies and hit_goal and sufficient),
    }


def check_intervals():
    sample = {
        "normal": np.r_[1.3, np.zeros(39)],
        "events": np.array([7, 12]),
        "windows": np.array([[[1.2, 1.5], [MISSING, 0.9]], [[1.7, 1.9], [MISSING, 1.1]]]),
    }
    multipliers = np.array([1.0, 1.1, 1.2, 1.5, 1.7, 1.9])
    error, found = evaluate_at(sample, multipliers)
    expected = np.array([[False, True], [False, False], [True, False], [False, False], [False, True], [False, False]])
    np.testing.assert_array_equal(found, expected)
    assert minimum_cutoff(sample) == 1.0
    assert error.sum(axis=1).tolist() == [1, 1, 1, 0, 0, 0]
    result = frontier({"smoke": sample}, {})
    assert result["sites"]["smoke"]["hits"] == 1


def chart(result, path):
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.4), layout="constrained", sharex=True)
    for i, mode in enumerate(MODES):
        record = result[mode]
        for j, name in enumerate(ADDRESSES):
            ax = axes[i, j]
            transferred = [record["transfer"][site]["models"][name] for site in SITES]
            local = [record["frontier"][name][site]["sites"][site] for site in SITES]
            x = np.arange(len(SITES))
            for offset, rows, label in ((-0.17, transferred, "Перенос"), (0.17, local, "Граница на архиве")):
                heights = [r["hits"] / r["target"] if r["target"] else np.nan for r in rows]
                ax.bar(x + offset, heights, width=0.34, label=label)
                for point, y, row in zip(x + offset, heights, rows, strict=True):
                    if np.isfinite(y):
                        ax.text(point, y + 0.03, f"{row['hits']}/{row['target']}", ha="center", fontsize=8)
            ax.axhline(0.6, color="0.5", linestyle="--")
            ax.set_ylim(0, 1.1)
            ax.set_xticks(x, SITES)
            ax.set_title(("MAE" if i == 0 else "С учётом режима") + (" · Мощность" if j == 0 else " · Масло"))
    axes[0, 0].legend(loc="upper right", fontsize=8)
    fig.supylabel("Доля целевых эпизодов в срок")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        check_intervals()
    archive_data = {site: assemble(site, args.smoke) for site in SITES}
    if args.smoke:
        print("Passed the early-alert interval and first-three-episode checks.")
        return
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    profiles = {}
    curve_arrays = {}
    summary = {"versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    historical = json.loads((E95_ROOT / "results/summary.json").read_text(encoding="utf-8"))
    for mode in MODES:
        data = {site: archive_data[site][mode] for site in SITES}
        result = {}
        for i, name in enumerate(ADDRESSES):
            curves = {}
            for site, series in data.items():
                record = series[i]
                prefix = f"{mode}_{name}_{site}"
                profiles.update({f"{prefix}_{k}": v for k, v in record.items()})
                chart_values = {}
                curves[site] = frontier({site: record}, chart_values)
                curve_arrays.update({f"{prefix}_{k}": v for k, v in chart_values.items()})
                baseline = release_summary(record, 1.0)
                old = historical["sites"][site]["baseline" if mode == "raw" else "scaled"]
                assert baseline["days"] == old["normal_scored_days"]
                assert all(baseline[k] == old["models"][i][k] for k in ("false", "hits", "target"))
            chart_values = {}
            curves["common"] = frontier({site: record[i] for site, record in data.items()}, chart_values)
            curve_arrays.update({f"{mode}_{name}_common_{k}": v for k, v in chart_values.items()})
            result[name] = curves
        summary[mode] = {"frontier": result, "transfer": {site: transfer(data, site) for site in SITES}}
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(output / "scores.npz", **profiles)
    np.savez_compressed(output / "curves.npz", **curve_arrays)
    chart(summary, output / "comparison.png")
    print("Completed both CARE scores and all three held-site transfers.")


if __name__ == "__main__":
    main()
