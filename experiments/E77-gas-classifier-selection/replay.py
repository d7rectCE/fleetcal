"""Select frozen classifiers only on the earliest measured gas sensor batch."""

import argparse
import json
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import softmax

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "E76-gas-classification-drift"
SOURCE = runpy.run_path(str(PREVIOUS / "replay.py"))
CLASSES = SOURCE["CLASSES"]
NAMES = ("lda", "knn5", "knn15")
SEED = 77701
FOLDS = 5


def features(data, model):
    return data[:, model::2].reshape(len(data), -1)


def probability(method, training, labels, future):
    if method == "lda":
        center, scale, weights, intercept = SOURCE["fit"](training, labels)
        transform = np.arcsinh((future - center) / scale)
        return softmax(transform @ weights + intercept, axis=1)
    low, center, high = np.quantile(training, (0.25, 0.5, 0.75), axis=0)
    scale = np.maximum(high - low, 1e-12)
    reference = np.arcsinh((training - center) / scale)
    transform = np.arcsinh((future - center) / scale)
    distances = cdist(transform, reference, metric="sqeuclidean")
    neighbors = int(method[3:])
    subset = np.argsort(distances, axis=1, kind="stable")[:, :neighbors]
    counts = (labels[subset, None] == CLASSES).sum(axis=1)
    return (counts + 0.5) / (neighbors + 0.5 * len(CLASSES))


def losses(prob, labels):
    indicated = labels[:, None] == CLASSES
    brier = np.sum((prob - indicated) ** 2, axis=1) / 2
    errors = CLASSES[prob.argmax(axis=1)] != labels
    return np.stack([brier, errors])


def roles(labels):
    random = np.random.default_rng(SEED)
    fold_id = np.full(len(labels), -1)
    for gas in CLASSES:
        selected = random.permutation(np.flatnonzero(labels == gas))
        fold_id[selected] = np.arange(len(selected)) % FOLDS
    return fold_id


def select(training):
    labels, _, data = training
    assignment = roles(labels)
    result = {}
    for method in NAMES:
        by_model = []
        for model in range(2):
            scores = np.full(len(labels), np.nan)
            matrix = features(data, model)
            for i in range(FOLDS):
                train, check = (assignment >= 0) & (assignment != i), assignment == i
                prob = probability(method, matrix[train], labels[train], matrix[check])
                np.testing.assert_allclose(prob.sum(axis=1), 1.0, rtol=1e-12)
                scores[check] = losses(prob, labels[check])[0]
            by_model.append([float(scores[labels == gas].mean()) for gas in CLASSES])
        result[method] = {"by_model_class": by_model, "mean": float(np.mean(by_model))}
    winner = min(NAMES, key=lambda name: result[name]["mean"])
    return winner, result, assignment


def panel(method, batches):
    labels, _, train = batches[1]
    used = np.isin(labels, CLASSES)
    return {
        batch: np.stack(
            [
                losses(probability(method, features(train, model)[used], labels[used], features(data, model)), actual)
                for model in range(2)
            ]
        )
        for batch, (actual, _, data) in batches.items()
    }


def compare(records, arrays):
    distilled = []
    reference_filename = PREVIOUS / "results" / "paths.npz"
    reference_summary = json.loads((PREVIOUS / "results" / "summary.json").read_text(encoding="utf-8"))
    with np.load(reference_filename, allow_pickle=False) as original:
        for old, new in zip(reference_summary, records, strict=True):
            seed = new["seed"]
            assert np.array_equal(original[f"rows_{seed}_10"], arrays[f"rows_{seed}_10"])
            record = {"seed": seed, "addresses": {}}
            for name in SOURCE["MODEL_NAMES"]:
                old_model = old["predictions"]["brier"][name]
                new_model = new["predictions"]["brier"][name]
                key = f"{seed}_brier_{name}_10"
                old_target = original[f"losses_{key}"].mean(axis=1) >= old_model["magnitude"]
                new_target = arrays[f"losses_{key}"].mean(axis=1) >= new_model["magnitude"]
                common = old_target & new_target
                info = {
                    "common_targets": int(common.sum()),
                    "old_only_targets": int((old_target & ~new_target).sum()),
                    "new_only_targets": int((new_target & ~old_target).sum()),
                }
                for mode in SOURCE["SETTINGS"]:
                    decision_key = f"fixed_releases_{seed}_brier_{name}_{mode}_10"
                    times_old, times_new = original[decision_key], arrays[decision_key]
                    both = common & (times_old > 0) & (times_new > 0)
                    info[mode] = {
                        "old_hits": int((common & (times_old > 0)).sum()),
                        "new_hits": int((common & (times_new > 0)).sum()),
                        "paired_hits": int(both.sum()),
                        "median_old_minus_new": float(np.median(times_old[both] - times_new[both]))
                        if both.any()
                        else None,
                    }
                record["addresses"][name] = info
            distilled.append(record)
    return distilled


def plot(result, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 3.5), layout="constrained")
    colors = ("#277a64", "#426890", "#925634")
    for i, name in enumerate(NAMES):
        axes[0].bar(i, result["development"][name]["mean"], color=colors[i])
    axes[0].set_xticks(range(len(NAMES)), NAMES)
    axes[0].set_ylabel("Потеря Брайера, перекрёстная проверка")
    for i, record in enumerate(result["evaluation"]):
        for j, name in enumerate(SOURCE["MODEL_NAMES"]):
            model = record["predictions"]["brier"][name]["modes"]
            for k, mode in enumerate(("live", "end")):
                value = model[mode]["late"]["10"]
                if value["target"]:
                    label = ("Поточно", "На закрытии")[k] if i == 0 and j == 0 else None
                    axes[1].scatter(i * 2 + j + 0.13 * k, value["hits"] / value["target"], color=colors[k], label=label)
    axes[1].axhline(0.60, color="0.4", linestyle="--")
    axes[1].set_xticks([0, 1, 2, 3], ["Неч.", "Чёт.", "Неч.", "Чёт."])
    axes[1].set(ylabel="Доля своевременных выпусков", ylim=(-0.03, 1.05), xlabel="Два разбиения поздней партии")
    handles, _ = axes[1].get_legend_handles_labels()
    if handles:
        axes[1].legend()
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    batches = SOURCE["load"]()
    winner, development, folds = select(batches[1])
    outputs = panel(winner, batches)
    brier_units = 2 * (2 * int(winner[3:]) + len(CLASSES)) ** 2 if winner != "lda" else None
    evaluation, arrays = [], {"fit_folds": folds}
    for seed in SOURCE["SEEDS"][:1] if args.smoke else SOURCE["SEEDS"]:
        record, evaluated = SOURCE["run"](batches, outputs, seed, args.smoke, brier_units=brier_units)
        evaluation.append(record)
        arrays.update(evaluated)
    result = {"winner": winner, "development": development, "evaluation": evaluation}
    if not args.smoke:
        result["paired_vs_e76"] = compare(evaluation, arrays)
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **arrays)
        plot(result, output / "comparison.png")
    print(json.dumps({"winner": winner, "scores": {name: v["mean"] for name, v in development.items()}}))


if __name__ == "__main__":
    main()
