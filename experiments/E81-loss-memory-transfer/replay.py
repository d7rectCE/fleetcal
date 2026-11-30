"""Compare configurable causal memory under whole-period rank calibration."""

import argparse
import json
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy
from fleetcal.period import PeriodCalibration

HERE = Path(__file__).resolve().parent
METHODS = ("cumulative", "half", "sixth", "closing")
LOCAL = 0.025


def source(name):
    path = next(HERE.parent.glob(name + "-*"))
    return path, runpy.run_path(str(path / "replay.py"))


def policy_set(horizon, minimum):
    ticks = range(minimum, horizon + 1)
    return {
        "cumulative": LossPathPolicy(horizon, ticks, minimum_targets=minimum),
        "half": LossPathPolicy(horizon, ticks, minimum_targets=minimum, window_ticks=horizon // 2),
        "sixth": (
            LossPathPolicy(horizon, ticks, minimum_targets=minimum, window_ticks=horizon // 6)
            if horizon // 6 >= minimum
            else None
        ),
        "closing": LossPathPolicy(horizon, (horizon,), minimum_targets=minimum),
    }


def score_paths(loss, policy):
    flattened = loss.reshape(-1, policy.horizon)
    output = []
    for row in flattened:
        path = (value if np.isfinite(value) else None for value in row)
        scores = tuple(value if value is not None else -np.inf for value in policy.scores(path))
        output.append(scores)
    return np.asarray(output).reshape(loss.shape)


def crossings(scores, cutoff):
    exceeds = scores > cutoff
    return np.where(exceeds.any(axis=-1), exceeds.argmax(axis=-1) + 1, 0)


def summarize(periods, reference_false, alarms, eligible, deadlines, minimum, baseline=None):
    opportunities = eligible.sum(axis=1)
    counts = []
    for deadline in deadlines:
        timely = (alarms > 0) & (alarms <= deadline) & eligible
        paired = (baseline > 0) & (baseline <= deadline) & timely if baseline is not None else np.zeros_like(timely)
        hits = timely.sum(axis=1)
        row = {
            "deadline": deadline,
            "hit": hits.tolist(),
            "target": opportunities.tolist(),
            "delay_median": [
                float(np.median(alarm[success])) if success.any() else None
                for alarm, success in zip(alarms, timely, strict=True)
            ],
            "pair_median_gain": [
                float(np.median(b[common] - a[common])) if common.any() else None
                for b, a, common in zip(baseline, alarms, paired, strict=True)
            ]
            if baseline is not None
            else [None, None],
            "passes": bool(
                periods >= 39
                and np.all(40 * reference_false <= periods)
                and 20 * reference_false.sum() <= periods
                and np.all(opportunities >= minimum)
                and np.all(5 * hits >= 3 * opportunities)
            ),
        }
        counts.append(row)
    return counts


def hydraulic(experiment, smoke, arrays):
    path, existing = source(experiment)
    loaded = existing["load"]()
    values = loaded[-1][:2]
    result = []
    with np.load(path / "results" / "paths.npz", allow_pickle=False) as old:
        for seed in existing["SEEDS"][:1] if smoke else existing["SEEDS"]:
            targets = old[f"targets_{seed}"]
            phase = old[f"forecasts_{seed}" if experiment == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(values[:, :, :, targets] - phase[:, None, None, None, :])
            full = loss.mean(axis=-1)
            normal = full[:, :, 0]
            delta = np.ones(2) if experiment == "E69" else existing["DELTA"][:2]
            eligible = full[:, :, 1:] >= np.maximum(1.5 * normal, normal + delta[:, None, None])[:, :, None]
            saved = old[f"alarms_{seed}" if experiment == "E69" else f"alerts_{seed}_60_1"]
            keep = slice(3) if smoke else slice(None)
            alternatives = np.arange(len(targets))
            outcomes = {}
            for method, policy in policy_set(60, 10).items():
                scores = score_paths(loss, policy)
                maxima = scores[:, 0, 0].max(axis=-1)
                thresholds = np.stack(
                    [
                        np.array(
                            [
                                PeriodCalibration(row[alternatives != i], horizon=60, level=LOCAL).threshold
                                for i in alternatives[keep]
                            ]
                        )
                        for row in maxima
                    ]
                )
                alarms = crossings(scores[:, :, :, keep], thresholds[:, None, None, :, None])
                if method == "cumulative":
                    np.testing.assert_array_equal(alarms, saved[:, :, :, keep])
                if smoke:
                    changed = loss[:, :, :, :1].copy()
                    changed[..., 30:] += 200
                    duplicated = score_paths(changed, policy)
                    assert np.array_equal(duplicated[..., :30], scores[:, :, :, :1, :30])
                if not smoke:
                    arrays[f"{experiment}_{seed}_{method}_thresholds"] = thresholds
                    arrays[f"{experiment}_{seed}_{method}_alarms"] = alarms
                outcomes[method] = [
                    {
                        "recording": repeat,
                        "false": (false := (alarms[:, repeat, 0] > 0).sum(axis=1)).tolist(),
                        "periods": alarms.shape[-1],
                        "levels": {
                            str(eff): summarize(
                                alarms.shape[-1],
                                false,
                                alarms[:, repeat, j, :],
                                eligible[:, repeat, j - 1, keep],
                                (30, 60),
                                20,
                                saved[:, repeat, j, keep],
                            )
                            for j, eff in enumerate(existing["LEVELS"][1:], 1)
                        },
                    }
                    for repeat in range(2)
                ]
            result.append({"seed": seed, "methods": outcomes})
    return result


def bike(smoke, arrays):
    path, previous = source("E78")
    data = json.loads((path / "results" / "summary.json").read_text(encoding="utf-8"))
    with np.load(path / "results" / "paths.npz", allow_pickle=False) as old:
        dates = pd.DatetimeIndex(old["dates"])
        bank, test, roles = (old[key] for key in ("bank", "test", "roles"))
        loss = old["losses"].transpose(2, 0, 1)
        original = old["live"].T
    count = np.isfinite(loss).all(axis=0).sum(axis=1)
    full = np.divide(np.nansum(loss, axis=-1), count, where=count > 0, out=np.full(loss.shape[:2], np.nan))
    eligible = full >= np.asarray(data["target"])[:, None]
    tested = test[:3] if smoke else test
    output = {}
    for method, policy in policy_set(24, 6).items():
        if method == "sixth":
            output[method] = {"status": "unattainable_coverage", "window": 4, "minimum": 6}
            continue
        if method == "closing":
            policy = LossPathPolicy(24, (24,), minimum_targets=18)
        scores = score_paths(loss, policy)
        thresholds = np.array(
            [PeriodCalibration(row, horizon=24, level=LOCAL).threshold for row in scores[:, bank].max(axis=-1)]
        )
        alarm = np.zeros_like(original)
        alarm[:, tested] = crossings(scores[:, tested], thresholds[:, None, None])
        if method == "cumulative":
            np.testing.assert_array_equal(alarm[:, tested], original[:, tested])
        if smoke:
            continue
        arrays[f"bike_{method}_alarms"] = alarm
        arrays[f"bike_{method}_thresholds"] = thresholds
        output[method] = {
            str(quarter): {
                "periods": len(
                    normal := test[(dates[test].quarter == quarter) & (roles[test] == "workday") & (count[test] >= 18)]
                ),
                "false": (false := (alarm[:, normal] > 0).sum(axis=1)).tolist(),
                "interval": previous["interval"](normal, alarm.T, dates),
                "deadlines": summarize(
                    len(normal),
                    false,
                    alarm[:, weekend],
                    eligible[:, weekend],
                    (12, 24),
                    12,
                    original[:, weekend],
                ),
            }
            for quarter in (3, 4)
            for weekend in [test[(dates[test].quarter == quarter) & (roles[test] == "weekend") & (count[test] >= 18)]]
        }
    return output


def plot(outcomes, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 3.5), layout="constrained")
    cases = {}
    for key, level in (("E69", "3"), ("E70", "2")):
        cases[key] = [[record["methods"][method][1] for record in outcomes[key]] for method in METHODS[:3]]
        for j, group in enumerate(cases[key]):
            for row in group:
                score = row["levels"][level][-1]
                hits = [h / n for h, n in zip(score["hit"], score["target"], strict=True) if n]
                x = (0 if key == "E69" else 1) + 0.18 * (j - 1)
                axes[0].scatter(x, min(hits), color=f"C{j}")
                axes[1].scatter(x, sum(row["false"]) / row["periods"], color=f"C{j}")
    for j, method in enumerate(("cumulative", "half", "closing")):
        row = outcomes["E78"][method]["4"]
        hit = row["deadlines"][-1]
        x = 2 + 0.18 * (j - 1)
        color = j if j < 2 else 3
        axes[0].scatter(x, min(n / k for n, k in zip(hit["hit"], hit["target"], strict=True)), color=f"C{color}")
        axes[1].scatter(x, sum(row["false"]) / row["periods"], color=f"C{color}")
    for i, label in enumerate(("Накопленный", "Половина", "Одна шестая", "На закрытии")):
        axes[0].scatter([], [], color=f"C{i}", label=label)
    for axis, line, label in zip(
        axes, (0.6, 0.05), ("Худшая своевременная доля", "Ложные адреса за период"), strict=True
    ):
        axis.axhline(line, color="0.4", linestyle="--")
        axis.set_ylabel(label)
        axis.set_xticks([0, 1, 2], ["Охлаждение", "Утечка", "Спрос · IV кв."])
        axis.grid(alpha=0.2, axis="y")
    axes[0].set_ylim(0, 1.05)
    axes[0].legend(fontsize=8)
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    arrays = {}
    outcome = {name: hydraulic(name, args.smoke, arrays) for name in ("E69", "E70")}
    outcome["E78"] = bike(args.smoke, arrays)
    if not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "summary.json").write_text(json.dumps(outcome, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "replay.npz", **arrays)
        plot(outcome, folder / "comparison.png")
    print(json.dumps({"scenarios": list(outcome), "smoke": args.smoke}))


if __name__ == "__main__":
    main()
