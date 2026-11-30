"""Screen persistent-loss scores and bound power for a scale alternative."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
from scipy.signal import lfilter
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
E63 = runpy.run_path(str(HERE.parent / "E63-daily-loss-deadline" / "replay.py"))
first_crossing = E63["first_crossing"]
strict_threshold = E63["strict_threshold"]
rate = E63["rate"]
outcome = E63["outcome"]
plt = E63["plt"]
HOURS, WINDOW, WARM, SHIFT = (E63[key] for key in ("HOURS", "WINDOW", "WARM", "SHIFT"))
RANK = 0.018
BUDGET = 0.025
SEEDS = ((76401, 76402, 76403, 76404), (76411, 76412, 76413, 76414))
NAMES = ("mean6", "min6", "second6")


def signed_paths(seed, count):
    innovation = np.random.default_rng(seed).standard_t(4, (count, WARM + HOURS)) * 6
    return lfilter([1], [1, -0.45], innovation, axis=1)


def scores(loss):
    windows = np.lib.stride_tricks.sliding_window_view(loss[:, -(HOURS + WINDOW - 1) :], WINDOW, axis=1)
    bottom = np.partition(windows, 1, axis=2)
    return {"mean6": windows.mean(axis=2), "min6": bottom[:, :, 0], "second6": bottom[:, :, 1]}


def extract(signed, starts):
    indices = WARM + starts[:, None] + np.arange(-1, WINDOW)
    return signed[np.arange(len(starts))[:, None], indices]


def log_lr(observed):
    """LR for scaling the six post-change signed values by two."""
    under_null = observed[:, 1:] - 0.45 * observed[:, :-1]
    recovered = observed.copy()
    recovered[:, 1:] /= 2
    under_alt = recovered[:, 1:] - 0.45 * recovered[:, :-1]

    def log_kernel(x):
        return -2.5 * np.log1p((x / 12) ** 2)

    return (log_kernel(under_alt) - log_kernel(under_null)).sum(axis=1) - WINDOW * np.log(2)


def scale_ceiling(bank, null, alternative):
    critical = strict_threshold(np.sort(log_lr(bank)), BUDGET)
    null_count = int((log_lr(null) > critical).sum())
    alt_count = int((log_lr(alternative) > critical).sum())
    p0 = binomtest(null_count, len(null), alternative="greater").proportion_ci(confidence_level=0.975)
    p1 = binomtest(alt_count, len(alternative), alternative="less").proportion_ci(confidence_level=0.975)
    upper = min(1.0, float(p1.high + np.exp(critical) * (BUDGET - p0.low)))
    return {
        "log_threshold": critical,
        "null_count": null_count,
        "null_total": len(null),
        "alt_count": alt_count,
        "alt_total": len(alternative),
        "null_lower97_5": float(p0.low),
        "alt_upper97_5": float(p1.high),
        "power_upper95": upper,
    }


def evaluate(seeds, bank_count, null_count, alt_count):
    bank = signed_paths(seeds[0], bank_count)
    test = signed_paths(seeds[1], null_count)
    start_rng = np.random.default_rng(seeds[2])
    starts_all = start_rng.integers(6, HOURS - WINDOW + 1, size=null_count)
    starts = starts_all[:alt_count]
    bank_starts = start_rng.integers(6, HOURS - WINDOW + 1, size=bank_count)
    injury = WARM + starts[:, None] + np.arange(WINDOW)
    rows = np.arange(alt_count)[:, None]
    omitted = np.random.default_rng(seeds[3]).integers(0, WINDOW, size=alt_count)
    changes = {}
    for label, value in (("add6", np.full((alt_count, WINDOW), SHIFT)), ("add5", np.full((alt_count, WINDOW), SHIFT))):
        if label == "add5":
            value[np.arange(alt_count), omitted] = 0
        changed = np.abs(test[:alt_count])
        changed[rows, injury] += value
        changes[label] = scores(changed)
    scaled = test[:alt_count].copy()
    scaled[rows, injury] *= 2
    changes["scale2"] = scores(np.abs(scaled))

    bank_scores = scores(np.abs(bank))
    null_scores = scores(np.abs(test))
    report = {"seeds": seeds, "methods": {}}
    arrays = {"starts": starts, "omitted": omitted}
    for name in NAMES:
        maxima = bank_scores[name].max(axis=1)
        cut = strict_threshold(np.sort(maxima), RANK)
        null_first = first_crossing(null_scores[name], cut)
        summary = {"threshold": float(cut), "null": rate((null_first >= 0).sum(), null_count, "less")}
        arrays[f"{name}_bank"] = maxima
        arrays[f"{name}_null"] = null_first
        for label, sample in changes.items():
            first = first_crossing(sample[name], cut)
            summary[label] = outcome(first, starts)
            arrays[f"{name}_{label}"] = first
        summary["primary_passed"] = (
            summary["null"]["ci95"][1] <= BUDGET and summary["add6"]["timely"]["ci95"][0] >= 0.60
        )
        report["methods"][name] = summary
    bank_path = extract(bank, bank_starts)
    null_path = extract(test, starts_all)
    alt_path = extract(scaled, starts)
    report["scale_oracle"] = scale_ceiling(bank_path, null_path, alt_path)
    arrays["oracle_bank_log_lr"] = log_lr(bank_path)
    arrays["oracle_null_log_lr"] = log_lr(null_path)
    arrays["oracle_alt_log_lr"] = log_lr(alt_path)
    return report, arrays


def check():
    simple = np.arange(WARM + HOURS)[None, :]
    observed = scores(simple)
    expected = simple[:, WARM - WINDOW + 1 : -WINDOW + 1]
    np.testing.assert_array_equal(observed["min6"], expected)
    np.testing.assert_array_equal(observed["second6"], expected + 1)
    np.testing.assert_allclose(log_lr(np.zeros((2, WINDOW + 1))), -WINDOW * np.log(2))


def plot_summary(cohorts, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.1, 3.35), layout="constrained")
    labels = ("Среднее", "Минимум", "Второй снизу")
    for axis, subgroup, title, target in zip(
        axes, ("add6", "add5"), ("Рост во всех 6 часах", "Один час без роста"), (60, 60)
    ):
        for index, row in enumerate(cohorts, start=1):
            values = [row["methods"][key][subgroup]["timely"]["estimate"] * 100 for key in NAMES]
            axis.plot(labels, values, "o", label=f"Когорта {index}")
        axis.axhline(target, linestyle="--", color="#75848d")
        axis.set(title=title, ylabel="В срок, %", ylim=(0, 102))
    axes[1].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check()
    if args.smoke:
        for size in (59, 119, 199):
            row, _ = evaluate(SEEDS[0], size, 50, 20)
            json.dumps(row, allow_nan=False)
        print("Smoke passed.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    all_rows, combined = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        row, arrays = evaluate(seeds, 4999, 12000, 4000)
        all_rows.append(row)
        combined.update({f"cohort_{index}_{key}": value for key, value in arrays.items()})
    plot_summary(all_rows, out / "comparison.png")
    np.savez_compressed(out / "paths.npz", **combined)
    (out / "summary.json").write_text(json.dumps(all_rows, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(all_rows, allow_nan=False))


if __name__ == "__main__":
    main()
