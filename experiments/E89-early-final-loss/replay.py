"""Release a final mean-loss alarm once its decision is inevitable."""

import argparse
import json
import runpy
from itertools import product
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fleetcal import LossPathPolicy
from fleetcal.period import PeriodCalibration

HERE = Path(__file__).resolve().parent
E81 = runpy.run_path(str(HERE.parent / "E81-loss-memory-transfer" / "replay.py"))


def lower_paths(losses, minimum):
    observed = np.isfinite(losses)
    if (losses[observed] < 0).any() or np.isinf(losses).any():
        raise ValueError("Expected nonnegative finite losses or missing facts")
    remaining = np.arange(losses.shape[-1] - 1, -1, -1)
    totals = np.cumsum(np.where(observed, losses, 0.0), axis=-1)
    if not np.isfinite(totals).all():
        raise ValueError("The accumulated sum overflowed")
    count = np.cumsum(observed, axis=-1)
    return np.divide(totals, count + remaining, out=np.full_like(totals, -np.inf), where=count >= minimum)


def first(lower, cutoff, ticks):
    scheduled = lower[..., ticks - 1]
    crossed = scheduled > cutoff[..., None]
    return np.where(crossed.any(axis=-1), ticks[crossed.argmax(axis=-1)], 0)


def observed_losses(path):
    return (float(x) if np.isfinite(x) else None for x in path)


def calibrated_times(calibration, paths):
    result = np.empty(int(np.prod(paths.shape[:-1])), dtype=int)
    for i, path in enumerate(paths.reshape(-1, paths.shape[-1])):
        monitor = calibration.start_period()
        for loss in observed_losses(path):
            monitor.observe(loss)
        result[i] = monitor.result().alarm_at or 0
    return result.reshape(paths.shape[:-1])


def verify_package_roles(policy, loss, roles, expected):
    actual = np.empty_like(expected)
    for i, paths in enumerate(loss):
        for j, case in enumerate(roles):
            bank = np.delete(paths[0, 0], case, axis=0)
            calibration = policy.calibrate(map(observed_losses, bank), level=0.025)
            actual[i, :, :, j] = calibrated_times(calibration, paths[:, :, case])
    np.testing.assert_array_equal(actual, expected)


def verify_package_bank(policy, loss, bank, test, expected):
    result = []
    for paths in loss:
        rule = policy.calibrate(map(observed_losses, paths[bank]), level=0.025)
        result.append(calibrated_times(rule, paths[test]))
    np.testing.assert_array_equal(result, expected)


def verify_completions():
    horizon = 4
    alphabet = (np.nan, 0.0, 1.0, 10.0)
    rows = np.asarray(list(product(alphabet, repeat=horizon)))
    for minimum in (1, 2, 4):
        bound = lower_paths(rows, minimum)
        assert np.all(bound[:, 1:] >= bound[:, :-1])
        for t in range(1, horizon + 1):
            for i, row in enumerate(rows):
                if not np.isfinite(bound[i, t - 1]):
                    continue
                complete = (rows[:, :t] == row[:t]) | (np.isnan(rows[:, :t]) & np.isnan(row[:t]))
                assert bound[i, t - 1] == bound[complete.all(axis=1), -1].min()
        every = np.arange(1, horizon + 1)
        for cutoff in (0.0, 0.25, 2.5, 10.0):
            np.testing.assert_array_equal(first(bound, np.full(len(rows), cutoff), every) > 0, bound[:, -1] > cutoff)
    tie = lower_paths(np.array([[10.0, 0, 0, 0]]), 1)
    assert first(tie, np.array([2.5]), np.arange(1, horizon + 1))[0] == 0


def outcome(releases, target, horizon, earlier, reference):
    table = []
    goal = target.sum(axis=-1)
    known = (releases > 0) & target
    for model, (row, match, n, false) in enumerate(zip(releases, known, goal, reference, strict=True)):
        times = row[match]
        table.append(
            {
                "model": model,
                "target": int(n),
                "false": int(false),
                "hit_by_early_deadline": int((times <= earlier).sum()),
                "hits": len(times),
                "median_time": float(np.median(times)) if len(times) else None,
                "median_gain": float(np.median(horizon - times)) if len(times) else None,
                "strictly_earlier": int((times < horizon).sum()),
            }
        )
    return table


def zema(source, smoke, output, *, package=False):
    folder, original = E81["source"](source)
    loss_measurements = original["load"]()[-1][:2]
    horizon, minimum = 60, 10
    grid = {"dense": np.arange(10, 61), "sparse": np.arange(10, 61, 10)}
    result = []
    with np.load(folder / "results/paths.npz", allow_pickle=False) as saved:
        for seed in original["SEEDS"][:1] if smoke else original["SEEDS"]:
            indices = saved[f"targets_{seed}"]
            forecasts = saved[f"forecasts_{seed}" if source == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(loss_measurements[:, :, :, indices] - forecasts[:, None, None, None, :])
            lower = lower_paths(loss, minimum)
            assert np.all(lower[..., 1:] >= lower[..., :-1])
            all_roles = range(len(indices))
            use = list(all_roles)[:3] if smoke else list(all_roles)
            c = saved[f"end_thresholds_{seed}" if source == "E69" else f"end_threshold_{seed}_60_1"][:2]
            old = saved[f"end_alarms_{seed}" if source == "E69" else f"endpoint_{seed}_60_1"][:2]
            eligible = lower[..., -1]
            support = eligible[:, 0, 0]
            direct = np.array(
                [
                    [PeriodCalibration(np.delete(v, index), horizon=horizon, level=0.025).threshold for index in use]
                    for v in support
                ]
            )
            np.testing.assert_allclose(direct, c[:, use], atol=3e-15, rtol=3e-15)
            delta = np.ones(2) if source == "E69" else original["DELTA"][:2]
            bound = np.maximum(1.5 * eligible[:, :, 0], eligible[:, :, 0] + delta[:, None, None])
            target = eligible[:, :, 1:] >= bound[:, :, None]
            current = {"seed": seed, "schedules": {}}
            for name, ticks in grid.items():
                alarms = first(lower[:, :, :, use], c[:, None, None, use], ticks)
                np.testing.assert_array_equal(alarms > 0, old[..., use] > 0)
                if package:
                    policy = LossPathPolicy(horizon, ticks, minimum_targets=minimum, closing_mean_bound=True)
                    verify_package_roles(policy, loss, use, alarms)
                if not smoke or package:
                    output[f"{source}_{seed}_{name}"] = alarms
                summaries = []
                for r in range(2):
                    alerts = alarms[:, r]
                    false = (alerts[:, 0] > 0).sum(axis=-1)
                    summaries.append(
                        [
                            outcome(alerts[:, level], target[:, r, level - 1, use], horizon, 30, false)
                            for level in (1, 2)
                        ]
                    )
                current["schedules"][name] = summaries
            result.append(current)
    return result


def bike(smoke, output, *, package=False):
    folder, original = E81["source"]("E78")
    summary = json.loads((folder / "results/summary.json").read_text(encoding="utf-8"))
    with np.load(folder / "results/paths.npz", allow_pickle=False) as saved:
        dates = pd.DatetimeIndex(saved["dates"])
        bank, test, roles = (saved[name] for name in ("bank", "test", "roles"))
        loss = saved["losses"].transpose(2, 0, 1)
        end = saved["end"].T
    lower = lower_paths(loss, 18)
    count = np.isfinite(loss).sum(axis=-1)
    common = (count >= 18).all(axis=0)
    assert np.all(lower[..., 1:] >= lower[..., :-1])
    cut = np.asarray(summary["decisions"]["end"]["thresholds"])
    rebuilt = [PeriodCalibration(row, horizon=24, level=0.025).threshold for row in lower[:, bank, -1]]
    np.testing.assert_allclose(cut, rebuilt, atol=1e-12, rtol=1e-14)
    expected = lower[..., -1] >= np.asarray(summary["target"])[:, None]
    result = {}
    for label, ticks in (("dense", np.arange(1, 25)), ("sparse", np.arange(3, 25, 3))):
        evaluated = test[:6] if smoke else test
        alarms = first(lower[:, evaluated], cut[:, None], ticks)
        np.testing.assert_array_equal(alarms > 0, end[:, evaluated] > 0)
        if package:
            policy = LossPathPolicy(24, ticks, minimum_targets=18, closing_mean_bound=True)
            verify_package_bank(policy, loss, bank, evaluated, alarms)
        if not smoke or package:
            output[f"E78_{label}"] = alarms
        if smoke:
            continue
        full = np.zeros_like(end)
        full[:, evaluated] = alarms
        quarters = {}
        for q in (3, 4):
            chosen = evaluated[common[evaluated] & (dates[evaluated].quarter == q)]
            healthy = chosen[roles[chosen] == "workday"]
            out = chosen[roles[chosen] == "weekend"]
            false = (full[:, healthy] > 0).sum(axis=-1)
            quarters[str(q)] = {
                "healthy_days": len(healthy),
                "targets": outcome(full[:, out], expected[:, out], 24, 12, false),
                "interval": original["interval"](healthy, full.T, dates),
            }
        result[label] = quarters
    return result


def chart(result, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6), layout="constrained")
    for index, source in enumerate(("E69", "E70")):
        for i, cohort in enumerate(result[source]):
            rows = cohort["schedules"]["dense"]
            for j, repetition in enumerate(rows):
                for k, model in enumerate(repetition[0]):
                    if model["median_gain"] is not None:
                        axes[0].scatter(
                            index * 2 + k + (i * 2 + j - 1.5) * 0.1, model["median_gain"], color=f"C{index}"
                        )
    pane = result["E78"]["dense"]
    for i, q in enumerate(("3", "4")):
        for j, r in enumerate(pane[q]["targets"]):
            axes[1].scatter(2 * i + j, r["median_gain"], color=f"C{i}")
    axes[0].set_xticks(range(4), ("E69 TS1", "E69 TS2", "E70 PS1", "E70 FS1"))
    axes[1].set_xticks(range(4), ("III Разовые", "III Регулярные", "IV Разовые", "IV Регулярные"))
    axes[0].set_ylabel("Медианный выигрыш, с")
    axes[1].set_ylabel("Медианный выигрыш, ч")
    for axis in axes:
        axis.axhline(0, color="0.4", linestyle="--")
        axis.grid(axis="y", alpha=0.2)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--smoke", action="store_true")
    cli.add_argument("--verify-package", action="store_true")
    args = cli.parse_args()
    verify_completions()
    output = {}
    result = {source: zema(source, args.smoke, output, package=args.verify_package) for source in ("E69", "E70")}
    result["E78"] = bike(args.smoke, output, package=args.verify_package)
    if args.verify_package:
        print(json.dumps({"smoke": args.smoke, "package_release_comparisons": sum(v.size for v in output.values())}))
    elif not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **output)
        chart(result, folder / "timing.png")
    if not args.verify_package:
        print(json.dumps({"smoke": args.smoke, "sources": list(result)}))


if __name__ == "__main__":
    main()
