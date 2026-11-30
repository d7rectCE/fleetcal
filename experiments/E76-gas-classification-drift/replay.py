"""Replay loss monitoring on measured gas sensor classification batches."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import softmax

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
INPUT = HERE / "input" / "uci-270.zip"
EXPECTED = "98fe3a30981a222dd4518fbcc3dddd45d5c0ce9b03ef6dc6fe5cf7a04cfbff5e"
CLASSES = np.arange(1, 6)
SEEDS = (77601, 77602)
SETTINGS = {"live": (2, 3, 4, 5), "end": (5,)}
MODEL_NAMES = ("odd", "even")
METRICS = ("brier", "zero_one")
EXPECTED_COUNTS = [
    (90, 98, 83, 30, 70, 74),
    (164, 334, 100, 109, 532, 5),
    (365, 490, 216, 240, 275, 0),
    (64, 43, 12, 30, 12, 0),
    (28, 40, 20, 46, 63, 0),
    (514, 574, 110, 29, 606, 467),
    (649, 662, 360, 744, 630, 568),
    (30, 30, 40, 33, 143, 18),
    (61, 55, 100, 75, 78, 101),
    (600, 600, 600, 600, 600, 600),
]


def load():
    with INPUT.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != EXPECTED:
            raise ValueError("The input archive SHA-256 differs")
    batches = {}
    with ZipFile(INPUT) as data:
        for batch, expected in enumerate(EXPECTED_COUNTS, 1):
            with data.open(f"batch{batch}.dat") as file:
                decoded = np.loadtxt(line.decode("ascii").replace(";", " ", 1).replace(":", " ") for line in file)
            if decoded.shape[1] != 258 or not np.isfinite(decoded).all():
                raise ValueError(f"Unexpected sensor measurements in batch {batch}")
            classes = decoded[:, 0].astype(int)
            if (decoded[:, 0] != classes).any() or tuple(np.bincount(classes, minlength=7)[1:]) != expected:
                raise ValueError(f"Unexpected class distribution in batch {batch}")
            if not (decoded[:, 2::2] == np.arange(1, 129)).all():
                raise ValueError(f"Unexpected feature indexes in batch {batch}")
            batches[batch] = (classes, decoded[:, 1], decoded[:, 3::2].reshape(-1, 16, 8))
    return batches


def fit(values, labels):
    selected = np.isin(labels, CLASSES)
    matrix, truth = values[selected], labels[selected]
    low, center, high = np.quantile(matrix, (0.25, 0.5, 0.75), axis=0)
    scale = np.maximum(high - low, 1e-12)
    transformed = np.arcsinh((matrix - center) / scale)
    means = np.stack([transformed[truth == gas].mean(axis=0) for gas in CLASSES])
    residuals = transformed - means[truth - 1]
    covariance = residuals.T @ residuals / (len(matrix) - len(CLASSES))
    covariance = 0.75 * covariance + 0.25 * np.eye(covariance.shape[0])
    slopes = np.linalg.solve(covariance, means.T)
    intercept = -0.5 * np.sum(means * slopes.T, axis=1)
    return center, scale, slopes, intercept


def panel(batches):
    label, _, values = batches[1]
    losses = {batch: [] for batch in batches}
    for offset in range(2):
        features = values[:, offset::2].reshape(len(values), -1)
        center, scale, weights, intercept = fit(features, label)
        for batch, (actual, _, data) in batches.items():
            rows = data[:, offset::2].reshape(len(actual), -1)
            transformed = np.arcsinh((rows - center) / scale)
            probability = softmax(transformed @ weights + intercept, axis=1)
            one_hot = actual[:, None] == CLASSES
            brier = np.sum((probability - one_hot) ** 2, axis=1) / 2
            errors = 1 + probability.argmax(axis=1) != actual
            losses[batch].append(np.stack([brier, errors]))
    return {batch: np.stack(values) for batch, values in losses.items()}


def cards(classes, random):
    buckets = [random.permutation(np.flatnonzero(classes == gas)) for gas in CLASSES]
    count = min(map(len, buckets))
    indexed = np.column_stack([bucket[:count] for bucket in buckets])
    order = np.argsort(random.random(indexed.shape), axis=1)
    return np.take_along_axis(indexed, order, axis=1)


def replay(ticks, upper, reference, later, mixed, smoke):
    policy = LossPathPolicy(5, ticks, minimum_targets=ticks[0], loss_upper_bound=upper)
    n = len(reference)
    base = policy.calibrate(reference, level=0.025)
    cutoff = np.empty(n)
    early = np.zeros(n, dtype=int)
    altered = np.zeros(n, dtype=int)
    for i in range(3 if smoke else n):
        local = policy.calibrate(reference[np.arange(n) != i], level=0.025, null_basis="exchangeable_maxima")
        cutoff[i] = local.period.threshold
        early[i] = first(local, reference[i])
        altered[i] = first(local, mixed[i])
    if smoke:
        return early[:3], altered[:3], cutoff[:3], base.period.threshold, {}
    return (
        early,
        altered,
        cutoff,
        base.period.threshold,
        {key: np.array([first(base, path) for path in paths]) for key, paths in later.items()},
    )


def first(calibration, losses):
    monitor = calibration.start_period()
    for loss in losses:
        monitor.observe(loss)
    return monitor.result().alarm_at or 0


def summarize(later, releases, baseline, threshold):
    output = {}
    for batch, paths in later.items():
        means = paths.mean(axis=1)
        eligible = means >= threshold
        raised = releases[batch] > 0
        hits = releases[batch][raised & eligible]
        output[str(batch)] = {
            "cards": len(paths),
            "mean": float(means.mean()),
            "median": float(np.median(means)),
            "change_vs_reference": float(means.mean() - baseline),
            "target": int(eligible.sum()),
            "hits": len(hits),
            "all_alerts": int(raised.sum()),
            "median_measurement": float(np.median(hits)) if hits.size else None,
        }
    return output


def run(batches, losses, seed, smoke, *, brier_units=None):
    random = np.random.default_rng(seed)
    decks = {batch: cards(batches[batch][0], random) for batch in ((2, 3, 10) if smoke else range(2, 11))}
    all_rows = {f"rows_{seed}_{batch}": rows for batch, rows in decks.items()}
    record = {"seed": seed, "predictions": {}, "concentration": {}}
    for batch, rows in decks.items():
        labels, concentration, _ = batches[batch]
        assert np.all(np.sort(labels[rows], axis=1) == CLASSES) and np.unique(rows).size == rows.size
        record["concentration"][batch] = [
            {
                "available": int((labels == gas).sum()),
                "median": float(np.median(concentration[rows[labels[rows] == gas]])),
            }
            for gas in CLASSES
        ]
    for metric, name in enumerate(METRICS):
        models = {}
        for model, model_name in enumerate(MODEL_NAMES):
            deck_paths = {batch: losses[batch][model, metric, rows] for batch, rows in decks.items()}
            units = brier_units if name == "brier" and brier_units is not None else 1
            rank_paths = (
                {batch: np.rint(path * units) for batch, path in deck_paths.items()} if units > 1 else deck_paths
            )
            reference = deck_paths[2]
            if len(reference) != 100:
                raise ValueError("Unexpected number of balanced reference series")
            baseline = float(np.median(reference.mean(axis=1)))
            effect = max(1.5 * baseline, baseline + 0.15)
            if name == "zero_one":
                # With five targets the median of integer totals is a half-integer.
                median_twice_errors = int(2 * np.median(reference.sum(axis=1)))
                effect = max(3 * median_twice_errors, 2 * median_twice_errors + 3) / 20
            modes = {}
            for mode, schedule in SETTINGS.items():
                null, mixed, cutoffs, final, decision = replay(
                    schedule, float(units), rank_paths[2], rank_paths, rank_paths[10][: len(reference)], smoke
                )
                late_eligible = deck_paths[10][: len(reference)].mean(axis=1) >= effect
                modes[mode] = {
                    "null_releases": int(np.count_nonzero(null)),
                    "nonnull_mixed_target": int(late_eligible[: len(null)].sum()),
                    "nonnull_mixed_hits": int(np.count_nonzero((mixed > 0) & late_eligible[: len(null)])),
                    "threshold": final / units,
                    "bounded_threshold_reachable": bool(final < units),
                    "late": summarize(deck_paths, decision, baseline, effect) if not smoke else {},
                }
                key = f"{seed}_{name}_{model_name}_{mode}"
                all_rows[f"reference_releases_{key}"] = null
                all_rows[f"reference_thresholds_{key}"] = cutoffs / units
                all_rows[f"mixed_releases_{key}"] = mixed
                for batch, times in decision.items():
                    all_rows[f"fixed_releases_{key}_{batch}"] = times
            models[model_name] = {"baseline": baseline, "magnitude": effect, "modes": modes}
            for batch, path in deck_paths.items():
                all_rows[f"losses_{seed}_{name}_{model_name}_{batch}"] = path
        record["predictions"][name] = models
    return record, all_rows


def chart(summary, target):
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 3.4), layout="constrained")
    for split, record in enumerate(summary):
        for model, name in enumerate(MODEL_NAMES):
            source = record["predictions"]["brier"][name]["modes"]["live"]
            groups = source["late"]
            order = tuple(map(int, groups))
            score = [entry["mean"] for entry in groups.values()]
            shade = 1.0 if split == 0 else 0.45
            axes[0].plot(order, score, ".-", color=f"C{model}", alpha=shade, label=name if split == 0 else None)
            active = [batch for batch in order if groups[str(batch)]["target"] >= 40]
            fractions = [groups[str(batch)]["hits"] / groups[str(batch)]["target"] for batch in active]
            axes[1].scatter(active, fractions, color=f"C{model}", alpha=shade)
    axes[0].legend()
    axes[0].set(ylabel="Средняя нормированная потеря Брайера")
    axes[1].axhline(0.60, linestyle="--", color="0.5")
    axes[1].set(ylabel="Своевременная доля при ≥40 целях", ylim=(-0.04, 1.07))
    for axis in axes:
        axis.set_xlabel("Архивная партия")
        axis.set_xticks(range(2, 11))
        axis.grid(axis="y", alpha=0.2)
    fig.savefig(target, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    batches = load()
    losses = panel(batches)
    records, arrays = [], {}
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        record, selected = run(batches, losses, seed, args.smoke)
        records.append(record)
        arrays.update(selected)
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(records, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **arrays)
        chart(records, output / "comparison.png")
    for record in records:
        model = record["predictions"]["brier"]
        print(json.dumps({name: row["modes"]["live"] for name, row in model.items()}, allow_nan=False))


if __name__ == "__main__":
    main()
