"""Test the terminal mean bound on the frozen E77 measured Brier losses."""

import argparse
import json
from itertools import product
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
E77 = HERE.parent / "E77-gas-classifier-selection" / "results"
SCALE = 450
HORIZON = 5
LEVEL = 0.025
SCHEDULES = {"dense": (2, 3, 4, 5), "sparse": (3, 5)}
MODELS = ("odd", "even")


def releases(rule, paths):
    alarm = np.zeros(len(paths), dtype=int)
    for index, row in enumerate(paths):
        monitor = rule.start_period()
        for loss in row:
            monitor.observe(int(loss))
        alarm[index] = monitor.result().alarm_at or 0
    return alarm


def direct(paths, cutoff_sum, clock):
    crossed = np.cumsum(paths, axis=-1)[:, np.asarray(clock) - 1] > cutoff_sum
    return np.where(crossed.any(axis=-1), np.asarray(clock)[crossed.argmax(axis=-1)], 0)


def outcomes(times, eligible):
    wanted = times[eligible]
    counts = np.array([((wanted > 0) & (wanted <= i)).sum() for i in range(1, HORIZON + 1)])
    emitted = wanted[wanted > 0]
    return {
        "target": int(eligible.sum()),
        "cumulative_hits": counts.tolist(),
        "median_tick": float(np.median(emitted)) if emitted.size else None,
        "all_alarms": int((times > 0).sum()),
    }


def model_loss_floor():
    neighbors, classes = 5, 5
    denominator = 2 * neighbors + classes
    return min(
        sum((2 * count + 1 - denominator * (i == 0)) ** 2 for i, count in enumerate(counts))
        for counts in product(range(neighbors + 1), repeat=classes)
        if sum(counts) == neighbors
    )


def collect(archive, seed, model, definition, smoke, artifacts, floor):
    key = f"{seed}_brier_{model}"
    losses = {group: archive[f"losses_{key}_{group}"] for group in range(2, 11)}
    paths = {group: np.rint(loss * SCALE).astype(int) - floor for group, loss in losses.items()}
    for group, path in paths.items():
        np.testing.assert_allclose((path + floor) / SCALE, losses[group], atol=2e-15, rtol=0)
        assert (path >= 0).all()
    reference = paths[2]
    assert reference.shape == (100, HORIZON)
    expected = {group: loss.mean(axis=-1) >= definition["magnitude"] for group, loss in losses.items()}
    early = np.arange(3 if smoke else len(reference))
    health = np.ones(len(early), dtype=bool)
    check = archive[f"reference_thresholds_{key}_end"]
    results = {
        "target_loss": definition["magnitude"],
        "terminal_threshold": definition["modes"]["end"]["threshold"],
        "old_live_10": definition["modes"]["live"]["late"]["10"],
        "schedules": {},
    }
    for name, clock in SCHEDULES.items():
        policy = LossPathPolicy(
            HORIZON, clock, minimum_targets=2, loss_upper_bound=SCALE - floor, closing_mean_bound=True
        )
        null, mixed = np.zeros_like(early), np.zeros_like(early)
        for i in early:
            training = np.delete(reference, i, axis=0)
            rule = policy.calibrate(training, level=LEVEL, null_basis="exchangeable_maxima")
            rank = int((len(training) + 1) * LEVEL)
            cutoff = np.sort(training.sum(axis=-1))[-rank]
            assert rule.period.threshold == cutoff / HORIZON
            assert (cutoff + floor * HORIZON) / HORIZON / SCALE == check[i]
            test = np.stack((reference[i], paths[10][i]))
            null[i], mixed[i] = empirical = releases(rule, test)
            np.testing.assert_array_equal(empirical, direct(test, cutoff, clock))
        np.testing.assert_array_equal(null > 0, archive[f"reference_releases_{key}_end"][early] > 0)
        np.testing.assert_array_equal(mixed > 0, archive[f"mixed_releases_{key}_end"][early] > 0)
        calibration = policy.calibrate(reference, level=LEVEL)
        cutoff = np.sort(reference.sum(axis=-1))[-int((len(reference) + 1) * LEVEL)]
        assert calibration.period.threshold == cutoff / HORIZON
        assert (cutoff + floor * HORIZON) / HORIZON / SCALE == results["terminal_threshold"]
        days = {}
        for group, whole in paths.items():
            test = whole[:10] if smoke else whole
            current = releases(calibration, test)
            np.testing.assert_array_equal(current, direct(test, cutoff, clock))
            np.testing.assert_array_equal(current > 0, archive[f"fixed_releases_{key}_end_{group}"][: len(test)] > 0)
            days[str(group)] = outcomes(current, expected[group][: len(test)])
            if not smoke:
                artifacts[f"fixed_{key}_{name}_{group}"] = current
        healthy = outcomes(null, health)
        if not smoke:
            artifacts[f"reference_{key}_{name}"] = null
            artifacts[f"mixed_{key}_{name}"] = mixed
        results["schedules"][name] = {
            "reference_alarms": healthy["all_alarms"],
            "reference_cumulative": healthy["cumulative_hits"],
            "changed_mixed": outcomes(mixed, expected[10][early]),
            "fixed": days,
        }
    return results


def chart(summary, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.5), layout="constrained")
    for axis, row in zip(axes, summary, strict=True):
        for i, (model, data) in enumerate(row["models"].items()):
            dense = data["schedules"]["dense"]["fixed"]["10"]
            sparse = data["schedules"]["sparse"]["fixed"]["10"]
            label = "Нечётные" if model == "odd" else "Чётные"
            axis.step(
                range(1, 6),
                np.asarray(dense["cumulative_hits"]) / dense["target"],
                where="post",
                color=f"C{i}",
                label=label,
            )
            axis.step(
                range(1, 6),
                np.asarray(sparse["cumulative_hits"]) / sparse["target"],
                where="post",
                color=f"C{i}",
                linestyle=":",
            )
        axis.set_title(f"Сид {row['seed']}")
        axis.set_xticks(range(1, 6))
        axis.set_xlabel("Номер измерения")
        axis.axhline(0.60, color="0.4", linestyle="--")
        axis.set_ylim(-0.03, 1.07)
        axis.grid(axis="y", alpha=0.2)
    axes[0].set_ylabel("Доля обнаруженных целевых серий")
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--smoke", action="store_true")
    cli.add_argument("--floor-diagnostic", action="store_true")
    args = cli.parse_args()
    base = json.loads((E77 / "summary.json").read_text(encoding="utf-8"))
    assert base["winner"] == "knn5"
    floor = model_loss_floor() if args.floor_diagnostic else 0
    arrays = {}
    results = []
    with np.load(E77 / "paths.npz", allow_pickle=False) as archive:
        for row in base["evaluation"][:1] if args.smoke else base["evaluation"]:
            seed = row["seed"]
            models = {
                name: collect(archive, seed, name, row["predictions"]["brier"][name], args.smoke, arrays, floor)
                for name in MODELS
            }
            alarms = sum(m["schedules"]["dense"]["reference_alarms"] for m in models.values())
            passed = all(
                (sample := m["schedules"]["dense"]["fixed"]["10"])["target"] >= 40
                and 5 * sample["cumulative_hits"][3] >= 3 * sample["target"]
                and m["schedules"]["dense"]["reference_alarms"] <= 2
                for m in models.values()
            )
            results.append({"seed": seed, "models": models, "park_reference_alarms": alarms, "passes": passed})
    if not args.smoke and args.floor_diagnostic:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "floor.json").write_text(
            json.dumps({"loss_floor": floor, "results": results}, indent=2) + "\n", encoding="utf-8"
        )
    elif not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        (folder / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(folder / "paths.npz", **arrays)
        chart(results, folder / "timing.png")
    print(json.dumps({"smoke": args.smoke, "splits": len(results)}))


if __name__ == "__main__":
    main()
