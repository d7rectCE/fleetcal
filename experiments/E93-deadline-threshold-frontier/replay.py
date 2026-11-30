"""Compute exact observed feasibility for deterministic score thresholds."""

import argparse
import json
import platform
import runpy
from itertools import combinations, product
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E92 = runpy.run_path(str(EXPERIMENTS / "E92-full-path-centering" / "replay.py"))
FAMILIES = ("common", "two_blocks", "per_tick")
SCORES = ("raw", "centered", "closing_bound")


def allowed_sets(sizes):
    starts = np.cumsum((0, *sizes))
    options = [
        tuple(
            subset for count in range(size // 40 + 1) for subset in combinations(range(starts[i], starts[i + 1]), count)
        )
        for i, size in enumerate(sizes)
    ]
    allowed = np.zeros((int(np.prod([len(group) for group in options])), starts[-1]), dtype=bool)
    for i, partition in enumerate(product(*options)):
        for choices in partition:
            allowed[i, list(choices)] = True
    return allowed


def lowest_thresholds(normal, allowed):
    # At most r excluded rows can precede the largest protected score.
    depth = int(allowed.sum(axis=1).max()) + 1
    order = np.argsort(normal, axis=0)[-depth:][::-1]
    first_protected = (~allowed[:, order]).argmax(axis=1)
    columns = np.arange(normal.shape[1])
    return np.unique(normal[order[first_protected, columns], columns], axis=0)


def blocks_for(family, ticks, deadline):
    if family == "common":
        return np.zeros(len(ticks), dtype=int)
    if family == "two_blocks":
        return (ticks > deadline).astype(int)
    return np.arange(len(ticks))


def frontier(healthy, alternatives, ticks, deadline, minimum, final_requirement, family, allowed):
    masks = ticks <= deadline
    blocks = blocks_for(family, ticks, deadline)
    normal = np.concatenate(healthy)
    combined = np.column_stack([normal[:, blocks == j].max(axis=1) for j in np.unique(blocks)])
    unique = lowest_thresholds(combined, allowed)
    full = unique[:, blocks]

    false = np.column_stack([np.any(row > full[:, None, :], axis=-1).sum(axis=1) for row in healthy])
    assert np.all(false <= np.asarray([len(h) // 40 for h in healthy]))
    early, final = [], []
    for row in alternatives:
        current = row > full[:, None, :]
        early.append(current[..., masks].any(axis=-1).sum(axis=1))
        final.append(current.any(axis=-1).sum(axis=1))
    early, final = np.column_stack(early), np.column_stack(final)
    target = np.array([len(row) for row in alternatives])
    denom = np.maximum(target, 1)
    worst_early = (early / denom).min(axis=1)
    worst_final = (final / denom).min(axis=1)
    sufficient_final = np.all(final_requirement[1] * final >= final_requirement[0] * target, axis=1)
    passes = sufficient_final & np.all(5 * early >= 3 * target, axis=1) & np.all(target >= minimum)

    def summary(indices, quality, tiebreaker):
        if not len(indices):
            return None
        index = indices[np.lexsort((-false[indices].sum(axis=1), tiebreaker[indices], quality[indices]))[-1]]
        return {
            "thresholds": [float(x) if np.isfinite(x) else "-inf" for x in full[index]],
            "false": false[index].tolist(),
            "early": early[index].tolist(),
            "final": final[index].tolist(),
        }

    indices = np.arange(len(full))
    return {
        "healthy": [len(h) for h in healthy],
        "target": target.tolist(),
        "support": bool(np.all(target >= minimum)),
        "allowed_sets": len(allowed),
        "distinct_thresholds": len(full),
        "early_best": summary(indices, worst_early, worst_final),
        "final_best": summary(indices, worst_final, worst_early),
        "early_with_final": summary(np.flatnonzero(sufficient_final), worst_early, worst_final),
        "passes": bool(passes.any()),
    }


def centered(bank, trace):
    ranked = np.sort(np.maximum(bank, 0), axis=0)
    middle = len(bank) // 2
    lower = ranked[middle - 1] if middle else 0.0
    upper = ranked[middle]
    return trace - np.clip(np.maximum(trace, 0), lower, upper)


def center_held(bank, trace):
    return np.stack([centered(np.delete(bank, i, axis=0), row) for i, row in enumerate(trace)])


def evaluated(healthy, changed, ticks, deadline, minimum, final_requirement):
    counts = tuple(len(row) for row in healthy[0])
    allowed = allowed_sets(counts)
    return {
        score: {
            family: frontier(null, effect, ticks, deadline, minimum, final_requirement, family, allowed)
            for family in FAMILIES
        }
        for score, null, effect in zip(SCORES, healthy, changed, strict=True)
    }


def smoke_frontier():
    # Two collections with one permitted alarm each, separated by score levels.
    critical = np.array(((1.0, 0.0, 2.0), (0.0, 2.0, 0.0), (2.0, -np.inf, 0.0)))
    null = [np.vstack((np.zeros((38, 3)), critical[1:])), np.vstack((np.zeros((39, 3)), critical[:1]))]
    targets = [critical[:2], critical[1:]]
    ticks = np.array([1, 2, 3])
    options = (-np.inf, 0, 1, 2, np.inf)
    for family in FAMILIES:
        grouping = blocks_for(family, ticks, 2)
        good = []
        for choice in product(options, repeat=len(np.unique(grouping))):
            cutoff = np.array(choice)[grouping]
            if any((row > cutoff).any(axis=1).sum() > len(row) // 40 for row in null):
                continue
            hit_early = [(row[:, :2] > cutoff[:2]).any(axis=1).sum() for row in targets]
            hit_final = [(row > cutoff).any(axis=1).sum() for row in targets]
            good.append((min(hit_early), min(hit_final)))
        actual = frontier(null, targets, ticks, 2, 2, (1, 2), family, allowed_sets((40, 40)))
        assert actual["passes"] == any(e >= 2 and f >= 1 for e, f in good)
        assert min(actual["early_best"]["early"]) == max(x[0] for x in good)
        assert min(actual["final_best"]["final"]) == max(x[1] for x in good)
        expected = max((e for e, f in good if f >= 1), default=None)
        observed = actual["early_with_final"]
        assert (min(observed["early"]) if observed else None) == expected
    assert not (centered(np.zeros((39, 2)), np.array([-np.inf, 0])) > 0).any()


def hydraulic(tag, smoke, artifacts):
    (root,) = EXPERIMENTS.glob(tag + "-*")
    recipe = runpy.run_path(str(root / "replay.py"))
    levels = recipe["LEVELS"]
    main = levels.index(E92["PRIMARY_LEVELS"][tag])
    measures = recipe["load"]()[-1][:2]
    results = {}
    with np.load(root / "results/paths.npz", allow_pickle=False) as archive:
        for seed in recipe["SEEDS"]:
            roles = archive[f"targets_{seed}"]
            phase = archive[f"forecasts_{seed}" if tag == "E69" else f"phase_{seed}"][:2]
            loss = np.abs(measures[:, :, :, roles] - phase[:, None, None, None, :])
            terminal, _ = E92["features"](loss, np.array([60]), 10)
            terminal = terminal[..., 0]
            np.testing.assert_array_equal(terminal, archive[f"mae_{seed}"][:2])
            normal = terminal[:, :, 0]
            absolute = np.ones(2) if tag == "E69" else recipe["DELTA"][:2]
            targets = terminal >= np.maximum(1.5 * normal, normal + absolute[:, None, None])[:, :, None]
            schedules = {}
            for schedule, ticks in (("dense", np.arange(10, 61)), ("sparse", np.arange(10, 61, 10))):
                raw, bound = E92["features"](loss, ticks, 10)
                addresses = {}
                for address, label in enumerate(recipe["SENSORS"][:2]):
                    values = raw[address]
                    base = values[0, 0]
                    phase_centered = np.stack(
                        [center_held(base, row) for row in values.reshape(-1, len(roles), len(ticks))]
                    ).reshape(values.shape)
                    bank = np.stack((values, phase_centered, bound[address]))
                    healthy = bank[:, :, 0]
                    limit = 3 if smoke else len(roles)
                    effects = [[b[r, main, :limit][targets[address, r, main, :limit]] for r in range(2)] for b in bank]
                    summaries = evaluated(healthy, effects, ticks, 30, 20, (3, 5))
                    if not smoke:
                        key = f"{tag}_{seed}_{schedule}_{label}"
                        weak = 3 - main
                        for i, score in enumerate(SCORES):
                            weak_target = [bank[i, r, weak, targets[address, r, weak]] for r in range(2)]
                            for summary in summaries[score].values():
                                witness = summary["early_with_final"] or summary["final_best"]
                                cutoff = np.asarray(witness["thresholds"], dtype=float)
                                witness["other_level"] = {
                                    "code": int(levels[weak]),
                                    "target": [len(row) for row in weak_target],
                                    "early": [
                                        int((row[:, ticks <= 30] > cutoff[ticks <= 30]).any(axis=1).sum())
                                        for row in weak_target
                                    ],
                                    "final": [int((row > cutoff).any(axis=1).sum()) for row in weak_target],
                                }
                        artifacts[f"{key}_healthy"] = healthy
                        artifacts[f"{key}_effects_0"] = np.stack([x[0] for x in effects])
                        artifacts[f"{key}_effects_1"] = np.stack([x[1] for x in effects])
                    addresses[label] = summaries
                schedules[schedule] = addresses
            results[seed] = schedules
    return results


def gas(smoke, artifacts):
    folder = EXPERIMENTS / "E77-gas-classifier-selection" / "results"
    source = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    results = {}
    with np.load(folder / "paths.npz", allow_pickle=False) as data:
        for case in source["evaluation"]:
            for address in ("odd", "even"):
                key = f"{case['seed']}_brier_{address}"
                normal, changed = (data[f"losses_{key}_{batch}"] for batch in (2, 10))
                target_threshold = case["predictions"]["brier"][address]["magnitude"]
                targets = changed.mean(axis=1) >= target_threshold
                schedules = {}
                for schedule, ticks in (("dense", np.arange(2, 6)), ("sparse", np.array([3, 5]))):
                    base, base_bound = E92["brier_features"](normal, ticks)
                    late, late_bound = E92["brier_features"](changed[targets], ticks)
                    if smoke:
                        late, late_bound = late[:3], late_bound[:3]
                    healthy = np.stack((base, center_held(base, base), base_bound))
                    effects = np.stack((late, centered(base, late), late_bound))
                    schedules[schedule] = evaluated(healthy[:, None], effects[:, None], ticks, 4, 40, (19, 20))
                    if not smoke:
                        artifacts[f"gas_{key}_{schedule}_healthy"] = healthy[:, None]
                        artifacts[f"gas_{key}_{schedule}_effects_0"] = effects
                results[key] = schedules
    return results


def bicycle(smoke, artifacts):
    folder = EXPERIMENTS / "E78-bike-sharing-chronological"
    source = json.loads((folder / "results/summary.json").read_text(encoding="utf-8"))
    with np.load(folder / "results/paths.npz", allow_pickle=False) as data:
        dates = pd.DatetimeIndex(data["dates"])
        bank, test, roles = (data[key] for key in ("bank", "test", "roles"))
        loss = data["losses"].transpose(2, 0, 1)
        terminal = E92["features"](loss, np.array([24]), 18)[0][..., 0]
        cover = np.isfinite(terminal).all(axis=0)
        targets = terminal >= np.asarray(source["target"])[:, None]
    results = {}
    for schedule, ticks in (("dense", np.arange(18, 25)), ("sparse", np.array([18, 24]))):
        raw, bound = E92["features"](loss, ticks, 18)
        addresses = {}
        for address, name in enumerate(("casual", "registered")):
            scores = np.stack((raw[address], centered(raw[address, bank], raw[address]), bound[address]))
            healthy, effects = [], []
            for quarter in (3, 4):
                dates_tested = test[cover[test] & (dates[test].quarter == quarter)]
                normal = dates_tested[roles[dates_tested] == "workday"]
                changed = dates_tested[(roles[dates_tested] == "weekend") & targets[address, dates_tested]]
                healthy.append(scores[:, normal])
                effects.append(scores[:, changed[:3] if smoke else changed])
            healthy = list(zip(*healthy, strict=True))
            effects = list(zip(*effects, strict=True))
            addresses[name] = {
                "joint": evaluated(healthy, effects, ticks, 18, 12, (3, 5)),
                "late_only": evaluated([r[1:] for r in healthy], [r[1:] for r in effects], ticks, 18, 12, (3, 5)),
            }
            if not smoke:
                for i in (0, 1):
                    key = f"bike_{schedule}_{name}"
                    artifacts[f"{key}_healthy_{i}"] = np.stack([x[i] for x in healthy])
                    artifacts[f"{key}_effects_{i}"] = np.stack([x[i] for x in effects])
        results[schedule] = addresses
    return results


def min_hit(item, stat):
    witness = item["early_with_final"]
    return min(n / t for n, t in zip(witness[stat], item["target"], strict=True) if t) if witness else np.nan


def chart(d, path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), layout="constrained")
    panels = [
        ("Расход FS1", ["77001", "77002"], [v["dense"]["FS1"] for v in d["E70"].values()]),
        (
            "Газовые сенсоры",
            ["77601\nнеч.", "77601\nчёт.", "77602\nнеч.", "77602\nчёт."],
            [x["dense"] for x in d["gas"].values()],
        ),
        ("Велопрокат", ["casual", "registered"], [x["joint"] for x in d["bike"]["dense"].values()]),
    ]
    for ax, (title, labels, cases) in zip(axes, panels, strict=True):
        x = np.arange(len(labels))
        for i, family in enumerate(FAMILIES):
            values = np.array([min_hit(case["raw"][family], "early") for case in cases])
            offset = x + (i - 1) * 0.25
            color = f"C{i}"
            ax.bar(offset, values, width=0.25, color=color, label=("Общий", "Два", "На каждом такте")[i])
            missing = np.isnan(values)
            ax.scatter(offset[missing], np.full(missing.sum(), 0.025), marker="x", color=color)
        ax.set_xticks(x, labels)
        ax.set_title(title)
        ax.set_ylim(0, 1.07)
        ax.axhline(0.6, color="0.4", linestyle="--")
    axes[0].set_ylabel("Наибольшая доля к раннему сроку")
    axes[0].legend(fontsize="small")
    fig.supxlabel("× — требуемая доля к закрытию недостижима", fontsize="small")
    fig.savefig(path, dpi=145)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        smoke_frontier()
    arrays = {}
    data = {
        "version": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "E69": hydraulic("E69", args.smoke, arrays),
        "E70": hydraulic("E70", args.smoke, arrays),
        "gas": gas(args.smoke, arrays),
        "bike": bicycle(args.smoke, arrays),
    }
    if args.smoke:
        print("Passed exhaustive thresholds, ties, missing scores, and measured archive smoke checks.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "scores.npz", **arrays)
    chart(data, out / "frontier.png")


if __name__ == "__main__":
    main()
