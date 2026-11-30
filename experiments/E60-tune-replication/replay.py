"""Reproduce the Gaussian TUNE panel with fixed-threshold binary segmentation."""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binomtest, t

N = 500
H = 10
ALPHA = 0.05
CHANGES = np.array([100, 200, 300, 400])
MEANS = np.repeat([1.0, 3.0, 1.0, 3.0, 1.0], 100)
COHORTS = ((76001, 76002, 76003), (76011, 76012, 76013))
FIGURE_TARGET = (0.0, 0.74)
FIGURE_BOUNDS = ((0.0, 0.025), (0.66, 0.82))


def prefix_sum(paths):
    paths = np.asarray(paths)
    return np.concatenate((np.zeros_like(paths[..., :1]), np.cumsum(paths, axis=-1)), axis=-1)


def local_scores(prefix, h):
    left = prefix[..., h:-h] - prefix[..., : -2 * h]
    right = prefix[..., 2 * h :] - prefix[..., h:-h]
    return np.abs(left - right) / np.sqrt(2 * h)


def binary_segmentation(prefix, threshold):
    pending = [(0, len(prefix) - 1)]
    detected = []
    while pending:
        start, end = pending.pop()
        cuts = np.arange(start + 1, end)
        if cuts.size == 0:
            continue
        left = cuts - start
        right = end - cuts
        contrast = (prefix[cuts] - prefix[start]) / left - (prefix[end] - prefix[cuts]) / right
        score = np.abs(contrast) * np.sqrt(left * right / (end - start))
        best = int(np.argmax(score))
        if score[best] > threshold:
            cut = int(cuts[best])
            detected.append(cut)
            pending.extend(((start, cut), (cut, end)))
    return np.array(sorted(detected), dtype=int)


def hits(cuts, changes, h):
    return np.abs(cuts[:, None] - changes) < h


def path_result(prefix, changes, cutoff):
    scores = local_scores(prefix, H)
    candidates = binary_segmentation(prefix, np.sqrt(2 * np.log(N)))
    eligible = candidates[(candidates >= H) & (candidates <= N - H)]
    confirmed = eligible[scores[eligible - H] > cutoff]

    candidate_hits = hits(candidates, changes, H)
    confirmed_hits = hits(confirmed, changes, H)
    return {
        "maximum": float(scores.max()),
        "candidates": candidates.tolist(),
        "eligible": eligible.tolist(),
        "confirmed": confirmed.tolist(),
        "false_candidates": int((~candidate_hits.any(axis=1)).sum()),
        "false_confirmations": int((~confirmed_hits.any(axis=1)).sum()),
        "true_candidates": int(candidate_hits.any(axis=1).sum()),
        "true_confirmations": int(confirmed_hits.any(axis=1).sum()),
        "detected_changes": int(candidate_hits.any(axis=0).sum()),
        "confirmed_changes": int(confirmed_hits.any(axis=0).sum()),
    }


def binomial_summary(count, total):
    interval = binomtest(count, total).proportion_ci()
    return {"count": count, "total": total, "rate": count / total, "ci95": [float(interval.low), float(interval.high)]}


def mean_summary(values):
    values = np.asarray(values, dtype=float)
    estimate = float(values.mean())
    deviation = float(values.std(ddof=1))
    if deviation > 0:
        width = float(t.ppf(0.975, values.size - 1) * deviation / np.sqrt(values.size))
        interval = [max(0.0, estimate - width), min(1.0, estimate + width)]
        method = "path_t"
    elif estimate in (0.0, 1.0):
        # A path fraction lies between its indicators of being one and being positive.
        interval = binomial_summary(int(estimate) * values.size, values.size)["ci95"]
        method = "endpoint_binomial_bound"
    else:
        width = float(np.sqrt(np.log(40) / (2 * values.size)))
        interval = [max(0.0, estimate - width), min(1.0, estimate + width)]
        method = "hoeffding"
    return {"total_paths": int(values.size), "mean": estimate, "ci95": interval, "interval_method": method}


def summarize(rows, changes_count, cutoff):
    result = {
        "paths": len(rows),
        "tune_fwer": binomial_summary(sum(row["false_confirmations"] > 0 for row in rows), len(rows)),
        "bs_fwer": binomial_summary(sum(row["false_candidates"] > 0 for row in rows), len(rows)),
        "out_of_grid": sum(len(row["candidates"]) - len(row["eligible"]) for row in rows),
    }
    if changes_count:
        result["author_power"] = mean_summary(
            [r["true_confirmations"] / r["true_candidates"] for r in rows if r["true_candidates"]]
        )
        for metric in ("detected_changes", "confirmed_changes"):
            counts = [r[metric] for r in rows]
            result[metric] = mean_summary(np.asarray(counts) / changes_count) | {
                "count": sum(counts),
                "total_changes": len(rows) * changes_count,
            }
    else:
        result["full_scan"] = binomial_summary(sum(row["maximum"] > cutoff for row in rows), len(rows))
        result["subset_violations"] = sum(row["false_confirmations"] > 0 and row["maximum"] <= cutoff for row in rows)
    return result


def check_replication(summary):
    mixed = summary["mixed"]
    null = summary["null"]
    low, high = null["full_scan"]["ci95"]
    return {
        "figure_fwer": FIGURE_BOUNDS[0][0] <= mixed["tune_fwer"]["rate"] <= FIGURE_BOUNDS[0][1],
        "figure_author_power": FIGURE_BOUNDS[1][0] <= mixed["author_power"]["mean"] <= FIGURE_BOUNDS[1][1],
        "full_scan_nominal": low <= 0.06 and high >= 0.04,
        "global_null_subset": null["subset_violations"] == 0,
    }


def simulate(seeds, bank_size, mixed_count, null_count):
    started = perf_counter()
    bank_seed, mixed_seed, null_seed = seeds
    null_bank = np.random.default_rng(bank_seed).normal(size=(bank_size, N))
    maxima = np.sort(local_scores(prefix_sum(null_bank), H).max(axis=1))
    tail_count = int(ALPHA * (bank_size + 1))
    cutoff = float(maxima[-tail_count])
    rows_by_role = {}
    summary = {"seeds": seeds, "bank_size": bank_size, "threshold": cutoff}
    for role, seed, count, mean, truth in (
        ("mixed", mixed_seed, mixed_count, MEANS, CHANGES),
        ("null", null_seed, null_count, 1.0, np.array([], dtype=int)),
    ):
        paths = np.random.default_rng(seed).normal(size=(count, N)) + mean
        rows = [path_result(prefix, truth, cutoff) for prefix in prefix_sum(paths)]
        rows_by_role[role] = rows
        summary[role] = summarize(rows, len(truth), cutoff)
    summary["checks"] = check_replication(summary)
    summary["elapsed_s"] = perf_counter() - started
    return summary, rows_by_role, maxima


def check_formula():
    path = np.array([0.0, 2.0, 4.0, 1.0, 5.0, 2.0, 1.0])
    for h in (1, 2, 3):
        expected = [
            np.sqrt(h / 2) * abs(path[cut - h : cut].mean() - path[cut : cut + h].mean())
            for cut in range(h, len(path) - h + 1)
        ]
        np.testing.assert_allclose(local_scores(prefix_sum(path), h), expected)
    np.testing.assert_array_equal(binary_segmentation(prefix_sum([0.0, 0.0, 5.0, 5.0]), 1.0), [2])
    np.testing.assert_array_equal(binary_segmentation(prefix_sum([2.0, 2.0]), 1.0), [])
    np.testing.assert_array_equal(binary_segmentation(prefix_sum([0.0, 10.0, 10.0]), 1.0), [1])
    np.testing.assert_array_equal(
        hits(np.array([H, H + 1, 3 * H - 1, 3 * H]), np.array([2 * H]), H), [[0], [1], [1], [0]]
    )


def check_selection():
    prefix = prefix_sum(np.random.default_rng(76000).normal(size=N))
    scores = local_scores(prefix, H)
    cutoff = float(scores.max())
    assert not np.any(scores > cutoff)
    assert np.count_nonzero(scores > np.nextafter(cutoff, -np.inf)) >= 1
    result = path_result(prefix_sum(MEANS), CHANGES, 1.0)
    assert result["candidates"] == result["eligible"] == result["confirmed"] == CHANGES.tolist()


def plot_summary(summaries, filename):
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2), layout="constrained")
    metrics = ("tune_fwer", "author_power")
    for axis, metric, title, target, bounds in zip(
        axes,
        metrics,
        ("Ложные подтверждения (FWER)", "Подтверждение кандидатов"),
        FIGURE_TARGET,
        FIGURE_BOUNDS,
    ):
        axis.axhspan(*(100 * np.asarray(bounds)), color="#dfe8f2", label="Критерий репликации")
        axis.axhline(100 * target, linestyle="--", color="#52616b", label="Figure 1 (прибл.)")
        for index, summary in enumerate(summaries, start=1):
            entry = summary["mixed"][metric]
            estimate = entry["rate"] if metric == "tune_fwer" else entry["mean"]
            low, high = entry["ci95"]
            axis.errorbar(
                index,
                100 * estimate,
                yerr=[[100 * (estimate - low)], [100 * (high - estimate)]],
                fmt="o",
                color="#174868",
                capsize=4,
            )
        axis.set(xticks=[1, 2], xlabel="Когорта", ylabel="%", title=title, xlim=(0.6, 2.4))
    axes[1].legend(fontsize=8, loc="best")
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--smoke", action="store_true", help="Check formulas and run small simulations without writing files."
    )
    args = parser.parse_args()
    check_formula()
    check_selection()
    if args.smoke:
        for bank_size, count in ((19, 3), (39, 5), (99, 8)):
            summary, _, _ = simulate(COHORTS[0], bank_size, count, count)
            assert summary["null"]["subset_violations"] == 0
            json.dumps(summary)
        print("Smoke: 3 configurations, formula and selection checks passed.")
        return

    output = Path(__file__).with_name("results")
    output.mkdir(exist_ok=True)
    summaries = []
    bank_maxima = {}
    with (output / "paths.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = None
        for cohort, seeds in enumerate(COHORTS, start=1):
            summary, by_role, maxima = simulate(seeds, 4999, 200, 1000)
            summaries.append(summary)
            bank_maxima[f"cohort_{cohort}"] = maxima
            for role, rows in by_role.items():
                for index, row in enumerate(rows, start=1):
                    record = {"cohort": cohort, "role": role, "path": index} | row
                    if writer is None:
                        writer = csv.DictWriter(handle, fieldnames=list(record))
                        writer.writeheader()
                    writer.writerow(record)
    np.savez_compressed(output / "bank_maxima.npz", **bank_maxima)
    plot_summary(summaries, output / "comparison.png")
    report = {"cohorts": summaries, "replication_passed": all(all(s["checks"].values()) for s in summaries)}
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
