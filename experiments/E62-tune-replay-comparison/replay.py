"""Compare all-position calibration with exact replay of a fixed selector."""

import argparse
import json
import runpy
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
DEPENDENT = runpy.run_path(str(HERE.parent / "E61-tune-dependent-null" / "replay.py"))
GAUSSIAN = DEPENDENT["GAUSSIAN"]
noise_paths = DEPENDENT["dependent_noise"]
scores_for_paths = DEPENDENT["scores"]
prefix_sum = GAUSSIAN["prefix_sum"]
segment = GAUSSIAN["binary_segmentation"]
binomial = GAUSSIAN["binomial_summary"]
mean_summary = GAUSSIAN["mean_summary"]
plt = GAUSSIAN["plt"]
N, H = DEPENDENT["N"], DEPENDENT["H"]
CHANGES, MEANS = DEPENDENT["CHANGES"], DEPENDENT["MEANS"]
POSITIONS = np.arange(H, N - H + 1)
TRUTH = np.abs(POSITIONS[:, None] - CHANGES) < H
SEEDS = ((76201, 76202), (76211, 76212))
BS_THRESHOLD = np.sqrt(2 * np.log(N))


def candidate_mask(paths):
    chosen = np.zeros((len(paths), len(POSITIONS)), dtype=bool)
    for index, prefix in enumerate(prefix_sum(paths)):
        cuts = segment(prefix, BS_THRESHOLD)
        valid = cuts[(cuts >= H) & (cuts <= N - H)]
        chosen[index, valid - H] = True
    return chosen


def scan_and_replay(paths):
    scores = np.concatenate([scores_for_paths(block, H) for block in np.array_split(paths, min(20, len(paths)))])
    assert np.isfinite(scores).all()
    candidates = candidate_mask(paths)
    maxima = scores.max(axis=1)
    selected_maxima = np.max(scores, axis=1, where=candidates, initial=-np.inf)
    return scores, candidates, maxima, selected_maxima


def cutoff(maxima):
    count = int(0.05 * (len(maxima) + 1))
    return float(np.sort(maxima)[-count])


def metrics(null_issued, mixed_issued, baseline_hits):
    false = (mixed_issued & ~TRUTH.any(axis=1)).any(axis=1)
    hits = (mixed_issued.astype(int) @ TRUTH > 0).sum(axis=1)
    return {
        "global_null": binomial(int(null_issued.sum()), len(null_issued)),
        "mixed_local_fwer": binomial(int(false.sum()), len(false)),
        "detected_changes": int(hits.sum()),
        "possible_changes": len(hits) * len(CHANGES),
        "retained_baseline_hits": int(hits.sum()) / baseline_hits,
    }, hits


def calibrated_cohort(seeds, bank_size, test_size):
    start = perf_counter()
    _, _, bank_grid, bank_replay = scan_and_replay(noise_paths(seeds[0], bank_size) + 1)
    grid_cut, replay_cut = cutoff(bank_grid), cutoff(bank_replay)
    assert np.isfinite(replay_cut) and grid_cut >= replay_cut

    noise = noise_paths(seeds[1], test_size)
    _, null_candidates, null_grid, null_replay = scan_and_replay(noise + 1)
    mixed_scores, mixed_candidates, _, _ = scan_and_replay(noise + MEANS)
    grid = mixed_candidates & (mixed_scores > grid_cut)
    replay = mixed_candidates & (mixed_scores > replay_cut)
    assert np.all(~grid | replay)
    assert np.all(~replay | mixed_candidates)

    baseline_hits = int(np.count_nonzero(mixed_candidates.astype(int) @ TRUTH))
    base, _ = metrics(null_candidates.any(axis=1), mixed_candidates, baseline_hits)
    grid_summary, grid_hits = metrics(null_replay > grid_cut, grid, baseline_hits)
    replay_summary, replay_hits = metrics(null_replay > replay_cut, replay, baseline_hits)
    assert np.all(~(null_replay > grid_cut) | (null_grid > grid_cut))
    assert int(grid_hits.sum()) <= int(replay_hits.sum()) <= baseline_hits

    report = {
        "seeds": seeds,
        "bank_paths": bank_size,
        "bank_paths_without_candidates": int(np.isneginf(bank_replay).sum()),
        "threshold_grid": grid_cut,
        "threshold_replay": replay_cut,
        "baseline": base,
        "all_positions": grid_summary,
        "detector_replay": replay_summary,
        "paired_detection_gain_replay": mean_summary((replay_hits - grid_hits) / len(CHANGES)),
        "max_selector_with_grid_threshold": binomial(int((null_grid > grid_cut).sum()), test_size),
        "max_selector_with_replay_threshold": binomial(int((null_grid > replay_cut).sum()), test_size),
        "elapsed_s": perf_counter() - start,
    }
    records = {
        "bank_grid": bank_grid,
        "bank_replay": bank_replay,
        "test_null_grid": null_grid,
        "test_null_replay": null_replay,
        "test_mixed_grid_hits": grid_hits,
        "test_mixed_replay_hits": replay_hits,
        "test_mixed_candidates": mixed_candidates,
        "test_mixed_scores": mixed_scores,
    }
    return report, records


def check_rank():
    values = np.r_[[-np.inf] * 9, np.arange(10, dtype=float)]
    threshold = cutoff(values)
    assert threshold == 9
    assert (1 + np.count_nonzero(values >= threshold)) / (len(values) + 1) > 0.05
    assert (1 + np.count_nonzero(values >= threshold + 1)) / (len(values) + 1) == 0.05
    paths = noise_paths(76200, 8) + MEANS
    scores, chosen, maxima, selected = scan_and_replay(paths)
    for row, mask, maximum, selected_maximum in zip(scores, chosen, maxima, selected):
        assert maximum == float(max(row))
        expected = max(row[mask], default=-np.inf)
        assert selected_maximum == expected


def plot_comparison(rows, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.3), layout="constrained")
    for label, name, color, offset in (
        ("Вся сетка", "all_positions", "#174868", -0.11),
        ("Replay отбора", "detector_replay", "#9a512d", 0.11),
    ):
        entries = [row[name] for row in rows]
        x = np.arange(1, 3) + offset
        y = 100 * np.array([entry["global_null"]["rate"] for entry in entries])
        lo, hi = 100 * np.array([entry["global_null"]["ci95"] for entry in entries]).T
        axes[0].errorbar(x, y, yerr=[y - lo, hi - y], fmt="o", capsize=4, color=color, label=label)
        y = [100 * entry["detected_changes"] / entry["possible_changes"] for entry in entries]
        axes[1].scatter(x, y, color=color, label=label)
    axes[0].axhline(5, color="#75828a", linestyle="--", label="Номинал")
    axes[0].set(title="Выпуски под нулём", ylabel="Доля рядов, %", ylim=(0, None))
    axes[1].set(title="Подтверждённые сдвиги", ylabel="Доля сдвигов, %", ylim=(0, None))
    for ax in axes:
        ax.set(xlabel="Когорта", xticks=[1, 2], xlim=(0.55, 2.45))
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_rank()
    if args.smoke:
        for bank, pairs in ((39, 4), (59, 8), (99, 12)):
            summary, _ = calibrated_cohort(SEEDS[0], bank, pairs)
            json.dumps(summary, allow_nan=False)
        print("Smoke: ranks, empty paths, and three paired checks passed.")
        return

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    cohorts, arrays = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        summary, records = calibrated_cohort(seeds, 2499, 500)
        cohorts.append(summary)
        arrays.update({f"cohort_{index}_{key}": value for key, value in records.items()})
    np.savez_compressed(out / "paths.npz", **arrays)
    plot_comparison(cohorts, out / "comparison.png")
    result = {"cohorts": cohorts}
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
