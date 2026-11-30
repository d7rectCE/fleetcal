"""Allocate held-path rank slots across two scheduled loss summaries."""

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

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E77 = EXPERIMENTS / "E77-gas-classifier-selection" / "results"
E78 = EXPERIMENTS / "E78-bike-sharing-chronological"
METHODS = ("recycle", "split", "close", "guaranteed")


def winners(scores, slots, available):
    eligible = available & np.isfinite(scores)
    values = np.sort(scores[eligible])
    if slots == 0 or not len(values):
        return np.zeros_like(available)
    if slots >= len(values):
        return eligible
    return eligible & (scores > values[-slots - 1])


def schedules(panel, lower):
    slots = len(panel) // 40
    available = np.ones(len(panel), dtype=bool)
    early = winners(panel[:, 0], slots // 2, available)
    close = winners(panel[:, 1], slots, available)
    late = winners(panel[:, 1], slots - early.sum(), ~early)
    split = winners(panel[:, 1], slots - slots // 2, available)
    # Compare the lower bound with the common terminal order cutoff.
    end = np.sort(panel[np.isfinite(panel[:, 1]), 1])
    cutoff = end[-slots - 1] if len(end) > slots else -np.inf
    guaranteed = close & (lower > cutoff)
    return np.stack(
        (
            np.where(early, 1, 2 * late),
            np.where(early, 1, 2 * split),
            2 * close,
            np.where(guaranteed, 1, 2 * close),
        )
    )


def review(panel, lower, bank, candidates, *, held=False):
    result = np.empty((len(METHODS), len(candidates)), dtype=int)
    for i, index in enumerate(candidates):
        other = bank[bank != index] if held else bank
        ordered = np.r_[other, index]
        result[:, i] = schedules(panel[ordered], lower[ordered])[:, -1]
    return result


def replacement(panel, lower, changed, changed_lower, roles):
    result = np.empty((len(METHODS), len(roles)), dtype=int)
    for i, role in enumerate(roles):
        sample = panel.copy()
        lower_path = lower.copy()
        sample[role] = changed[role]
        lower_path[role] = changed_lower[role]
        result[:, i] = schedules(sample, lower_path)[:, role]
    return result


def scores(loss, ticks, minimum):
    present = np.isfinite(loss)
    count = np.cumsum(present, axis=-1)
    total = np.cumsum(np.where(present, loss, 0), axis=-1)
    cols = np.asarray(ticks) - 1
    panel = np.divide(
        total[..., cols],
        count[..., cols],
        out=np.full((*loss.shape[:-1], 2), np.nan),
        where=count[..., cols] >= np.asarray(minimum),
    )
    lower = np.divide(
        total[..., cols[0]],
        count[..., cols[0]] + ticks[1] - ticks[0],
        out=np.full(loss.shape[:-1], np.nan),
        where=count[..., cols[0]] >= minimum[0],
    )
    return panel, lower


def outcome(releases, target):
    return {
        "targets": int(target.sum()),
        "early": int((releases[target] == 1).sum()),
        "final": int((releases[target] > 0).sum()),
        "alarms": int((releases > 0).sum()),
    }


def invariants():
    for values in product((np.nan, 0.0, 1.0), repeat=8):
        tiny = np.asarray(values).reshape(4, 2)
        # 116 added tied, low-score rows give three available slots.
        sample = np.vstack((tiny, np.full((116, 2), -1.0)))
        lower = np.r_[np.minimum(tiny[:, 0], tiny[:, 1]), np.full(116, -1.0)]
        actual = schedules(sample, lower)
        np.testing.assert_array_equal(actual, schedules(sample[::-1], lower[::-1])[:, ::-1])
        assert ((actual > 0).sum(axis=1) <= 3).all()
        assert ((actual[1] == 0) | (actual[0] > 0)).all()
        np.testing.assert_array_equal(actual[2] > 0, actual[3] > 0)
        changed = sample.copy()
        changed[:, 1] = 1.0
        np.testing.assert_array_equal(actual[:2] == 1, schedules(changed, lower)[:2] == 1)
    sample = np.column_stack((np.arange(40), np.arange(40)))
    assert not (schedules(sample, np.arange(40))[:2] == 1).any()
    assert not schedules(sample[:39], np.arange(39)).any()


def gas(smoke, artifacts):
    source = json.loads((E77 / "summary.json").read_text(encoding="utf-8"))
    data = np.load(E77 / "paths.npz", allow_pickle=False)
    result = {}
    for report in source["evaluation"]:
        seed = report["seed"]
        for model in ("odd", "even"):
            key = f"{seed}_brier_{model}"
            loss = {batch: data[f"losses_{key}_{batch}"] for batch in range(2, 11)}
            units = {batch: np.rint(row * 450).astype(int) for batch, row in loss.items()}
            threshold = report["predictions"]["brier"][model]["magnitude"]
            target = {batch: row.mean(axis=-1) >= threshold for batch, row in loss.items()}
            views = {}
            for batch, unit in units.items():
                np.testing.assert_allclose(unit / 450, loss[batch], atol=2e-15, rtol=0)
                # All paths are complete, so the sums are exact rank scores.
                assert unit.shape[1] == 5
                early = unit[:, :4].sum(axis=1)
                terminal = unit.sum(axis=1)
                views[batch] = np.column_stack((early, terminal)), early
            panel, lower = views[2]
            bank = np.arange(len(panel))
            roles = bank[:3] if smoke else bank
            normal = review(panel, lower, bank, roles, held=True)
            np.testing.assert_array_equal(normal[2] > 0, data[f"reference_releases_{key}_end"][roles] > 0)
            mixed = replacement(panel, lower, *views[10], roles)
            np.testing.assert_array_equal(mixed[2] > 0, data[f"mixed_releases_{key}_end"][roles] > 0)
            if not smoke:
                assert (normal[0] > 0).sum() <= len(bank) // 40
            artifacts[f"gas_normal_{key}"] = normal
            artifacts[f"gas_mixed_{key}"] = mixed
            days = {}
            for batch in range(3, 11):
                changed, bound = views[batch]
                combined = np.vstack((panel, changed))
                indices = len(bank) + np.arange(min(len(changed), 3) if smoke else len(changed))
                releases = review(combined, np.r_[lower, bound], bank, indices)
                np.testing.assert_array_equal(
                    releases[2] > 0, data[f"fixed_releases_{key}_end_{batch}"][: len(indices)] > 0
                )
                artifacts[f"gas_{key}_{batch}"] = releases
                days[batch] = {
                    name: outcome(row, target[batch][: len(indices)])
                    for name, row in zip(METHODS, releases, strict=True)
                }

            result[key] = {
                "normal": {
                    name: outcome(row, np.ones(len(roles), dtype=bool))
                    for name, row in zip(METHODS, normal, strict=True)
                },
                "mixed": {name: outcome(row, target[10][roles]) for name, row in zip(METHODS, mixed, strict=True)},
                "late": days,
            }
    return result


def bike(smoke, artifacts):
    source = json.loads((E78 / "results/summary.json").read_text(encoding="utf-8"))
    old = runpy.run_path(str(E78 / "replay.py"))
    with np.load(E78 / "results/paths.npz", allow_pickle=False) as data:
        dates = pd.DatetimeIndex(data["dates"])
        bank, test, roles = (data[name] for name in ("bank", "test", "roles"))
        panel, lower = scores(data["losses"].transpose(2, 0, 1), (18, 24), (18, 18))
        coverage = np.isfinite(panel[:, :, 1]).all(axis=0)
        targets = panel[:, :, 1] >= np.asarray(source["target"])[:, None]
        evaluated = test[:3] if smoke else test
        null = bank[:3] if smoke else bank
        fixed = np.stack([review(p, b, bank, evaluated) for p, b in zip(panel, lower, strict=True)], axis=-1)
        np.testing.assert_array_equal(fixed[2] > 0, data["end"][evaluated] > 0)
        finite = np.stack([review(p, b, bank, null, held=True) for p, b in zip(panel, lower, strict=True)], axis=-1)
        if not smoke:
            assert ((finite > 0).sum(axis=1) <= len(bank) // 40).all()
    full = np.zeros((len(METHODS), len(dates), 2), dtype=int)
    full[:, evaluated] = fixed
    artifacts["bike_fixed"] = fixed
    artifacts["bike_finite"] = finite
    artifacts["bike_evaluated"] = evaluated
    result = {"finite_counts": dict(zip(METHODS, (finite > 0).sum(axis=1).tolist(), strict=True)), "quarters": {}}
    for quarter in (3, 4):
        keep = evaluated[coverage[evaluated] & (dates[evaluated].quarter == quarter)]
        healthy = keep[roles[keep] == "workday"]
        changed = keep[roles[keep] == "weekend"]
        result["quarters"][quarter] = {
            "healthy": len(healthy),
            "available": int(((dates[evaluated].quarter == quarter) & (roles[evaluated] == "workday")).sum()),
            "methods": {
                name: {
                    "false": (row[healthy] > 0).sum(axis=0).tolist(),
                    "interval": old["interval"](healthy, row, dates),
                    "effects": [outcome(row[changed, address], targets[address, changed]) for address in range(2)],
                }
                for name, row in zip(METHODS, full, strict=True)
            },
        }
    return result


def zema_slots():
    report = {}
    for tag in ("E69", "E70"):
        (archive,) = EXPERIMENTS.glob(f"{tag}-*/results/paths.npz")
        with np.load(archive, allow_pickle=False) as data:
            sizes = {seed: len(data[seed]) for seed in data.files if seed.startswith("targets_")}
            assert set(sizes.values()) == {40}
            report[tag] = {
                "roles": sizes,
                "slots_two_models": {seed: n // 40 for seed, n in sizes.items()},
                "slots_three_models": {seed: n // 60 for seed, n in sizes.items()},
            }
    return report


def chart(result, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    labels = ("С переносом", "Без переноса", "Закрытие", "Нижняя граница")
    for position, name in enumerate(METHODS):
        counts = [case["late"][10][name] for case in result["gas"].values()]
        color = f"C{position}"
        axes[0].plot(
            [1, 2, 3, 4],
            [x["early"] / x["targets"] for x in counts],
            "--" if name == "split" else "o-",
            color=color,
            label=labels[position],
        )
        for quarter, case in result["bike"]["quarters"].items():
            method = case["methods"][name]
            axes[1].scatter(
                quarter + (position - 1.5) * 0.06,
                sum(method["false"]) / case["healthy"],
                color=color,
                label=labels[position] if quarter == 3 else None,
            )
    axes[0].set(xlabel="Разбиение и адрес", ylabel="Доля целей к 4-му измерению", title="Измеренные газы")
    axes[1].set(xlabel="Квартал", ylabel="Ложных адресов на сутки", title="Спрос на велопрокат")
    axes[0].axhline(0.6, color="0.5", linestyle="--")
    axes[1].axhline(0.05, color="0.5", linestyle="--")
    gas_ticks = ["77601\nнечётные", "77601\nчётные", "77602\nнечётные", "77602\nчётные"]
    axes[0].set_xticks([1, 2, 3, 4], gas_ticks)
    axes[1].set_xticks([3, 4])
    for ax in axes:
        ax.legend(fontsize="small")
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        invariants()
    arrays = {}
    result = {"gas": gas(args.smoke, arrays), "bike": bike(args.smoke, arrays), "zema": zema_slots()}
    if args.smoke:
        print("Passed finite ranks, permutation, causality, knots, and archival smoke checks.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(result, out / "comparison.png")


if __name__ == "__main__":
    main()
