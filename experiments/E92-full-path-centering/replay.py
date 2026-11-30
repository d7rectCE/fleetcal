"""Calibrate one full-path rank with phase centering over all path roles."""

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
EXPERIMENTS = HERE.parent
METHODS = ("centered", "raw", "closing_bound", "retrospective")
PRIMARY_LEVELS = {"E69": 3, "E70": 2}


class RankBank:
    def __init__(self, scores):
        self.scores = scores
        self.slots = (len(scores) + 1) // 40
        center_values = np.sort(np.maximum(scores, 0), axis=0)
        midpoint = len(scores) // 2
        self.median_lower = center_values[midpoint - 1] if midpoint else 0.0
        self.median_upper = center_values[midpoint]
        above_lower = scores - self.median_lower
        future = np.maximum.accumulate(above_lower[:, ::-1], axis=1)[:, ::-1]
        self.future = np.column_stack((future[:, 1:], np.full(len(scores), -np.inf)))
        if self.slots:
            self.raw_cutoff = np.partition(scores.max(axis=1), -self.slots)[-self.slots]
            self.closing_cutoff = np.partition(scores[:, -1], -self.slots)[-self.slots]

    def compare(self, scores, closing_bound, ticks):
        if not self.slots:
            return np.zeros(len(METHODS), dtype=int)
        centers = np.clip(np.maximum(scores, 0), self.median_lower, self.median_upper)
        observed = np.maximum.accumulate(self.scores - centers, axis=1)
        eligible = np.maximum(observed, self.future)
        cutoffs = np.partition(eligible, -self.slots, axis=0)[-self.slots]
        tested = np.maximum.accumulate(scores - centers)
        candidates = np.stack(
            (
                tested > cutoffs,
                scores > self.raw_cutoff,
                closing_bound > self.closing_cutoff,
                tested > cutoffs[-1],
            )
        )
        release = np.where(candidates.any(axis=1), ticks[candidates.argmax(axis=1)], 0)
        assert bool(release[0]) == bool(release[3])
        assert release[3] <= release[0]
        return release


def features(loss, ticks, minimum):
    observed = np.isfinite(loss)
    totals = np.cumsum(np.where(observed, loss, 0), axis=-1)
    counts = np.cumsum(observed, axis=-1)
    index = ticks - 1
    number = counts[..., index]
    value = totals[..., index]
    out = np.full(value.shape, -np.inf)
    scores = np.divide(value, number, out=out.copy(), where=number >= minimum)
    possible = number + ticks[-1] - ticks
    lower = np.divide(value, possible, out=out, where=number >= minimum)
    return scores, lower


def brier_features(loss, ticks):
    integers = np.round(loss * 450).astype(int)
    np.testing.assert_allclose(integers / 450, loss, rtol=0, atol=2e-15)
    totals = integers.cumsum(axis=-1)[..., ticks - 1]
    return totals * (60 // ticks), totals * (60 // 5)


def collect_fixed(bank, paths, lower, ticks):
    monitor = RankBank(bank)
    return np.stack([monitor.compare(path, bound, ticks) for path, bound in zip(paths, lower, strict=True)], axis=-1)


def collect_held(bank, paths, lower, ticks):
    return np.stack(
        [
            RankBank(np.delete(bank, ix, axis=0)).compare(path, bound, ticks)
            for ix, (path, bound) in enumerate(zip(paths, lower, strict=True))
        ],
        axis=-1,
    )


def check_full_pool(bank, releases):
    midpoint = (len(bank) - 1) // 2
    centers = np.sort(np.maximum(bank, 0), axis=0)[midpoint]
    maxima = (bank - centers).max(axis=1)
    ranks = (maxima[None, :] >= maxima[:, None]).sum(axis=1)
    expected = ranks <= len(bank) // 40
    np.testing.assert_array_equal(releases > 0, expected)


def invariants():
    ticks = np.arange(1, 4)
    prefix = np.broadcast_to(np.arange(39)[:, None], (39, 3)).astype(float)
    for endpoints in product((-np.inf, 0.0, 40.0), repeat=3):
        candidate = np.array(endpoints)
        all_paths = np.vstack((prefix, candidate))
        monitor = RankBank(prefix)
        times = monitor.compare(candidate, candidate, ticks)
        swapped = RankBank(prefix[::-1]).compare(candidate, candidate, ticks)
        np.testing.assert_array_equal(times, swapped)
        reverse = np.vstack((prefix, candidate[::-1]))
        for n in (1, 2):
            other = candidate.copy()
            other[n:] = reverse[-1, n:]
            altered = monitor.compare(other, other, ticks)
            np.testing.assert_array_equal(
                np.where((times[:3] <= n), times[:3], 0),
                np.where((altered[:3] <= n), altered[:3], 0),
            )
        held = collect_held(all_paths, all_paths, all_paths, ticks)
        check_full_pool(all_paths, held[0])
    zero = np.zeros((40, 3))
    assert not collect_held(zero, zero, zero, ticks).any()
    values = np.array([[np.nan, 0, 0, 1]])
    points, lower = features(values, np.array([2, 3, 4]), 2)
    np.testing.assert_array_equal(points, [[-np.inf, 0, 1 / 3]])
    np.testing.assert_array_equal(lower, [[-np.inf, 0, 1 / 3]])


def outcome(release, wanted, deadlines):
    times = release[wanted]
    return {
        "target": int(wanted.sum()),
        "hits": [int(((times > 0) & (times <= tick)).sum()) for tick in deadlines],
        "alarms": int((release > 0).sum()),
        "median": float(np.median(times[times > 0])) if (times > 0).any() else None,
    }


def rows(releases, goals, deadlines):
    return {name: outcome(times, goals, deadlines) for name, times in zip(METHODS, releases, strict=True)}


def successful(row, minimum, proportions):
    n = row["target"]
    return n >= minimum and all(count >= p * n for count, p in zip(row["hits"], proportions, strict=True))


def delay_counts(causal, retrospective):
    selected = causal > 0
    extra = causal[selected] - retrospective[selected]
    return {
        "detected": len(extra),
        "waited": int((extra > 0).sum()),
        "median_extra": float(np.median(extra)) if extra.size else None,
        "maximum_extra": int(extra.max()) if extra.size else None,
    }


def wait_summary(outcomes, target):
    return delay_counts(outcomes[0, target], outcomes[3, target])


def full_wait_audit(arrays):
    return {
        key: delay_counts(times[..., 0, :], times[..., 3, :]) for key, times in arrays.items() if key != "bike_indices"
    }


def hydraulic(tag, smoke, arrays):
    (folder,) = EXPERIMENTS.glob(tag + "-*")
    recipe = runpy.run_path(str(folder / "replay.py"))
    measurements = recipe["load"]()[-1][:2]
    levels = recipe["LEVELS"]
    primary = levels.index(PRIMARY_LEVELS[tag])
    findings = {}
    with np.load(folder / "results/paths.npz", allow_pickle=False) as data:
        for seed in recipe["SEEDS"]:
            indices = data[f"targets_{seed}"]
            forecasts = data[f"forecasts_{seed}" if tag == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(measurements[:, :, :, indices] - forecasts[:, None, None, None, :])
            full, _ = features(loss, np.array([60]), 10)
            full = full[..., 0]
            np.testing.assert_array_equal(full, data[f"mae_{seed}"][:2])
            healthy = full[:, :, 0]
            delta = np.ones(2) if tag == "E69" else recipe["DELTA"][:2]
            eligible = full[:, :, 1:] >= np.maximum(1.5 * healthy, healthy + delta[:, None, None])[:, :, None]
            count = 3 if smoke else len(indices)
            seed_result = {}
            for key, ticks in (("dense", np.arange(10, 61)), ("sparse", np.arange(10, 61, 10))):
                scores, bound = features(loss, ticks, 10)
                releases = np.empty((*loss.shape[:3], len(METHODS), count), dtype=int)
                for address, repeat, severity in product(range(2), range(2), range(3)):
                    base = scores[address, 0, 0]
                    trace = scores[address, repeat, severity, :count]
                    lower = bound[address, repeat, severity, :count]
                    releases[address, repeat, severity] = collect_held(base, trace, lower, ticks)
                if not smoke:
                    for address in range(2):
                        check_full_pool(scores[address, 0, 0], releases[address, 0, 0, 0])
                end = data[f"end_alarms_{seed}" if tag == "E69" else f"endpoint_{seed}_60_1"][:2, ..., :count]
                np.testing.assert_array_equal(releases[..., 2, :] > 0, end > 0)
                if tag == "E70" or key == "dense":
                    stride = ticks[1] - ticks[0]
                    raw = data[f"alarms_{seed}" if tag == "E69" else f"alerts_{seed}_60_{stride}"][:2, ..., :count]
                    np.testing.assert_array_equal(releases[..., 1, :], raw)
                arrays[f"{tag}_{seed}_{key}"] = releases
                seed_result[key] = {
                    "false": (releases[:, :, 0] > 0).sum(axis=-1).tolist(),
                    "effects": [
                        [
                            {
                                level: rows(
                                    releases[address, repeat, severity],
                                    eligible[address, repeat, severity - 1, :count],
                                    (30, 60),
                                )
                                for severity, level in enumerate(levels[1:], 1)
                            }
                            for repeat in range(2)
                        ]
                        for address in range(2)
                    ],
                    "wait": [
                        [
                            wait_summary(
                                releases[address, repeat, primary],
                                eligible[address, repeat, primary - 1, :count],
                            )
                            for repeat in range(2)
                        ]
                        for address in range(2)
                    ],
                }
            findings[seed] = seed_result
    return findings


def gas(smoke, arrays):
    folder = EXPERIMENTS / "E77-gas-classifier-selection" / "results"
    source = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    findings = {}
    with np.load(folder / "paths.npz", allow_pickle=False) as data:
        for case in source["evaluation"]:
            seed = case["seed"]
            for address in ("odd", "even"):
                key = f"{seed}_brier_{address}"
                loss = {batch: data[f"losses_{key}_{batch}"] for batch in range(2, 11)}
                target = case["predictions"]["brier"][address]["magnitude"]
                wanted = {batch: paths.mean(axis=1) >= target for batch, paths in loss.items()}
                schedules = {}
                for schedule, ticks in (("dense", np.arange(2, 6)), ("sparse", np.array([3, 5]))):
                    processed = {batch: brier_features(paths, ticks) for batch, paths in loss.items()}
                    bank, bound = processed[2]
                    count = 3 if smoke else len(bank)
                    healthy = collect_held(bank, bank[:count], bound[:count], ticks)
                    if not smoke:
                        check_full_pool(bank, healthy[0])
                    np.testing.assert_array_equal(healthy[2] > 0, data[f"reference_releases_{key}_end"][:count] > 0)
                    changed, lower = processed[10]
                    mixed = collect_held(bank, changed[:count], lower[:count], ticks)
                    np.testing.assert_array_equal(mixed[2] > 0, data[f"mixed_releases_{key}_end"][:count] > 0)
                    arrays[f"gas_{key}_{schedule}_normal"] = healthy
                    arrays[f"gas_{key}_{schedule}_mixed"] = mixed
                    days = {}
                    for batch in range(3, 11):
                        test, lower = processed[batch]
                        if smoke:
                            test, lower = test[:3], lower[:3]
                        alarms = collect_fixed(bank, test, lower, ticks)
                        np.testing.assert_array_equal(
                            alarms[2] > 0, data[f"fixed_releases_{key}_end_{batch}"][: len(test)] > 0
                        )
                        arrays[f"gas_{key}_{schedule}_{batch}"] = alarms
                        days[batch] = {
                            "effects": rows(alarms, wanted[batch][: len(test)], (4, 5)),
                            "wait": wait_summary(alarms, wanted[batch][: len(test)]),
                        }
                    schedules[schedule] = {
                        "false": (healthy > 0).sum(axis=1).tolist(),
                        "mixed": rows(mixed, wanted[10][:count], (4, 5)),
                        "late": days,
                    }
                findings[key] = schedules
    return findings


def bicycle(smoke, arrays):
    folder = EXPERIMENTS / "E78-bike-sharing-chronological"
    source = json.loads((folder / "results/summary.json").read_text(encoding="utf-8"))
    recipe = runpy.run_path(str(folder / "replay.py"))
    with np.load(folder / "results/paths.npz", allow_pickle=False) as data:
        dates = pd.DatetimeIndex(data["dates"])
        bank, test, roles = (data[key] for key in ("bank", "test", "roles"))
        normal = bank[:3] if smoke else bank
        checked = test[:3] if smoke else test
        loss = data["losses"].transpose(2, 0, 1)
        full, _ = features(loss, np.array([24]), 18)
        coverage = np.isfinite(full[..., 0]).all(axis=0)
        target = full[..., 0] >= np.asarray(source["target"])[:, None]
        expected_end = data["end"][checked].T
    findings = {}
    for schedule, ticks in (("dense", np.arange(18, 25)), ("sparse", np.array([18, 24]))):
        values, bounds = features(loss, ticks, 18)
        finite, fixed = [], []
        for scores, lower in zip(values, bounds, strict=True):
            finite.append(collect_held(scores[bank], scores[normal], lower[normal], ticks))
            fixed.append(collect_fixed(scores[bank], scores[checked], lower[checked], ticks))
            if not smoke:
                check_full_pool(scores[bank], finite[-1][0])
        finite, fixed = np.asarray(finite), np.asarray(fixed)
        np.testing.assert_array_equal(fixed[:, 2] > 0, expected_end > 0)
        fallback = np.zeros((2, len(METHODS), len(dates)), dtype=int)
        fallback[..., checked] = fixed
        arrays[f"bike_{schedule}_finite"] = finite
        arrays[f"bike_{schedule}_fixed"] = fixed
        arrays["bike_indices"] = checked
        quarters = {}
        for q in (3, 4):
            sampled = checked[dates[checked].quarter == q]
            workday = sampled[roles[sampled] == "workday"]
            healthy = workday[coverage[workday]]
            weekend = sampled[(roles[sampled] == "weekend") & coverage[sampled]]
            quarters[q] = {
                "covered": len(healthy),
                "workday": len(workday),
                "excluded_alerts": (fallback[..., workday[~coverage[workday]]] > 0).sum(axis=-1).tolist(),
                "false": (fallback[..., healthy] > 0).sum(axis=-1).tolist(),
                "effects": [
                    rows(fallback[address][:, weekend], target[address, weekend], (18, 24)) for address in range(2)
                ],
                "wait": [wait_summary(fallback[address][:, weekend], target[address, weekend]) for address in range(2)],
                "interval": {
                    method: recipe["interval"](healthy, fallback[:, ix].T, dates)
                    for ix, method in enumerate(METHODS[:3])
                },
            }
        findings[schedule] = {"finite_false": (finite > 0).sum(axis=-1).tolist(), "quarters": quarters}
    return findings


def summaries(result):
    hydraulic_passes = {
        tag: all(
            case["false"][address][repeat][0] <= 1
            and successful(case["effects"][address][repeat][level]["centered"], 20, (0, 0.6))
            for variant in result[tag].values()
            for case in variant.values()
            for address, repeat in product(range(2), repeat=2)
        )
        for tag, level in PRIMARY_LEVELS.items()
    }
    gas_pass = all(
        successful(case["dense"]["late"][10]["effects"]["centered"], 40, (0.6, 0.95)) for case in result["gas"].values()
    )
    bike_pass = all(
        case["covered"] >= 39
        and max(entry[0] for entry in case["false"]) * 40 <= case["covered"]
        and sum(entry[0] for entry in case["false"]) * 20 <= case["covered"]
        and all(successful(entry["centered"], 12, (0.6, 0.6)) for entry in case["effects"])
        for case in result["bike"]["dense"]["quarters"].values()
    )
    return {
        **hydraulic_passes,
        "gas": gas_pass,
        "bike": bike_pass,
        "primary": hydraulic_passes["E69"] and (gas_pass or bike_pass),
    }


def chart(result, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    positions = np.arange(4)
    for index, method in enumerate(METHODS[:3]):
        label = ("Центр по фазе", "Сырой максимум", "Нижняя граница")[index]
        effects = [case["dense"]["late"][10]["effects"][method] for case in result["gas"].values()]
        axes[0].bar(positions + (index - 1) * 0.24, [x["hits"][0] / x["target"] for x in effects], 0.24, label=label)
        bike = result["bike"]["dense"]["quarters"]
        axes[1].bar(
            np.array([3, 4]) + (index - 1) * 0.24,
            [sum(row[index] for row in item["false"]) / item["covered"] for item in bike.values()],
            0.24,
            label=label,
        )
    axes[0].axhline(0.6, color="0.45", linestyle="--")
    axes[0].set_xticks(positions, ["77601\nнечётные", "77601\nчётные", "77602\nнечётные", "77602\nчётные"])
    axes[0].set(ylabel="Доля целей к 4-му измерению", title="Измеренные газы")
    axes[1].axhline(0.05, color="0.45", linestyle="--")
    axes[1].set_xticks([3, 4])
    axes[1].set(xlabel="Квартал", ylabel="Ложных адресов за сутки", title="Велопрокат")
    axes[0].legend(fontsize="small", loc="best")
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--smoke", action="store_true")
    args = cli.parse_args()
    if args.smoke:
        invariants()
    arrays = {}
    results = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "E69": hydraulic("E69", args.smoke, arrays),
        "E70": hydraulic("E70", args.smoke, arrays),
        "gas": gas(args.smoke, arrays),
        "bike": bicycle(args.smoke, arrays),
    }
    if args.smoke:
        print("Passed causal prefix, permutation, tie, endpoint, and measured smoke checks.")
        return
    results["passes"] = summaries(results)
    results["wait_all"] = full_wait_audit(arrays)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(results, out / "comparison.png")


if __name__ == "__main__":
    main()
