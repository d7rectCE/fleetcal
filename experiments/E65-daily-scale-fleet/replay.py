"""Evaluate a sequential likelihood-ratio scan in a synthetic fleet of two."""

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
plt = E63["plt"]
WARM, HOURS = 168, 24
DURATION = 12
PHI = 0.45
SCALES = np.array([6.0, 8.0])
SEEDS = ((76501, 76502, 76503), (76511, 76512, 76513))
NAMES = ("likelihood", "mean12")


def fleet_paths(seed, days):
    rng = np.random.default_rng(seed)
    length = WARM + HOURS
    individual = rng.standard_t(4, size=(days, 2, length))
    common = rng.standard_t(4, size=(days, 1, length))
    shared = rng.random(size=(days, 1, length)) < 0.5
    innovations = np.where(shared, common, individual) * SCALES[None, :, None]
    return lfilter([1], [1, -PHI], innovations, axis=2)


def log_density(x, scale):
    return -2.5 * np.log1p((x / (2 * scale)) ** 2)


def likelihood(paths, scale):
    current = paths[:, -HOURS:]
    previous = paths[:, -HOURS - 1 : -1]
    norm_innovation = current - PHI * previous
    null_density = log_density(norm_innovation, scale)
    begin = log_density(current / 2 - PHI * previous, scale) - null_density - np.log(2)
    ongoing = log_density(norm_innovation / 2, scale) - null_density - np.log(2)
    sums = np.pad(np.cumsum(ongoing, axis=1), ((0, 0), (1, 0)))
    answer = begin.copy()
    for length in range(2, DURATION + 1):
        last_start = HOURS - length + 1
        values = begin[:, :last_start] + sums[:, length:] - sums[:, 1 : last_start + 1]
        np.maximum(answer[:, length - 1 :], values, out=answer[:, length - 1 :])
    return answer


def mean12(paths):
    head = np.abs(paths[:, -(HOURS + DURATION - 1) :])
    return np.lib.stride_tricks.sliding_window_view(head, DURATION, axis=1).mean(axis=2)


def first_and_banks(bank, null, changed, name):
    def measure(paths, scale):
        return likelihood(paths, scale) if name == "likelihood" else mean12(paths)

    bank_max = []
    first_null = []
    first_changed = []
    cutoffs = []
    for index, scale in enumerate(SCALES):
        maxima = measure(bank[:, index], scale).max(axis=1)
        cutoff = strict_threshold(np.sort(maxima), 0.018)
        bank_max.append(maxima)
        cutoffs.append(float(cutoff))
        first_null.append(first_crossing(measure(null[:, index], scale), cutoff))
        first_changed.append(first_crossing(measure(changed[:, index], scale), cutoff))
    return np.column_stack(first_null), np.column_stack(first_changed), np.column_stack(bank_max), cutoffs


def confidence_upper(indicators, confidence):
    result = binomtest(int(indicators.sum()), len(indicators), alternative="less").proportion_ci(
        confidence_level=confidence
    )
    return float(result.high)


def detection(first, starts):
    timely = (first >= starts) & (first < starts + DURATION)
    delay = first[timely] - starts[timely] + 1
    return {
        "timely": rate(int(timely.sum()), len(first), "greater"),
        "early": int(((first >= 0) & (first < starts)).sum()),
        "late": int((first >= starts + DURATION).sum()),
        "none": int((first < 0).sum()),
        "median_delay": float(np.median(delay)) if delay.size else None,
    }


def summarize(null, alternative, starts, cutoffs):
    null_indicators = null >= 0
    local_upper = [confidence_upper(null_indicators[:, k], 0.95) for k in range(2)]
    joint_upper = sum(confidence_upper(null_indicators[:, k], 0.975) for k in range(2))
    affected = [detection(alternative[:, k], starts) for k in range(2)]
    risk_mixed = [rate(int(null_indicators[: len(starts), k].sum()), len(starts), "less") for k in (1, 0)]
    return {
        "thresholds": cutoffs,
        "global_null": {
            "false_addresses": null_indicators.sum(axis=0).tolist(),
            "fleet_days": len(null),
            "ev": float(null_indicators.sum() / len(null)),
            "upper95": joint_upper,
            "local_upper95": local_upper,
        },
        "mixed": [{"healthy_risk": risk_mixed[k], "changed_detection": affected[k]} for k in range(2)],
        "both_changed": affected,
        "level_passed": joint_upper <= 0.05
        and max(local_upper) <= 0.025
        and max(r["ci95"][1] for r in risk_mixed) <= 0.05,
        "timely_passed": min(r["timely"]["ci95"][0] for r in affected) >= 0.60,
    }


def cohort(seeds, bank_n, null_n, alt_n):
    bank = fleet_paths(seeds[0], bank_n)
    null = fleet_paths(seeds[1], null_n)
    changed = null[:alt_n].copy()
    starts = np.random.default_rng(seeds[2]).integers(0, HOURS - DURATION + 1, size=alt_n)
    times = WARM + starts[:, None] + np.arange(DURATION)
    rows = np.arange(alt_n)[:, None, None]
    changed[rows, np.arange(2)[None, :, None], times[:, None, :]] *= 2

    results = {"seeds": seeds, "methods": {}}
    evidence = {"start": starts}
    for name in NAMES:
        first_null, first_changed, bank_max, cutoffs = first_and_banks(bank, null, changed, name)
        results["methods"][name] = summarize(first_null, first_changed, starts, cutoffs)
        evidence[f"{name}_bank"] = bank_max
        evidence[f"{name}_null"] = first_null
        evidence[f"{name}_alt"] = first_changed
    return results, evidence


def check_method():
    paths = fleet_paths(76500, 3)[:, 0]
    observed = likelihood(paths, SCALES[0])
    for endpoint in (0, 3, 11, 23):
        candidates = []
        for begin in range(max(0, endpoint - DURATION + 1), endpoint + 1):
            past = paths[:, WARM + begin - 1 : WARM + endpoint + 1]
            shifted = past.copy()
            shifted[:, 1:] /= 2
            a = log_density(shifted[:, 1:] - PHI * shifted[:, :-1], SCALES[0])
            b = log_density(past[:, 1:] - PHI * past[:, :-1], SCALES[0])
            candidates.append((a - b - np.log(2)).sum(axis=1))
        np.testing.assert_allclose(observed[:, endpoint], np.max(candidates, axis=0))
    modified = paths.copy()
    modified[:, WARM + 5 :] *= 3
    np.testing.assert_array_equal(likelihood(modified, SCALES[0])[:, :5], observed[:, :5])


def plot_summary(cohorts, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.4), layout="constrained")
    for offset, key, label, color in (
        (-0.13, "likelihood", "Отношение плотностей", "#174868"),
        (0.13, "mean12", "Среднее за 12 ч", "#9a512d"),
    ):
        rows = [row["methods"][key] for row in cohorts]
        x = np.arange(1, 3) + offset
        axes[0].scatter(x, [row["global_null"]["upper95"] for row in rows], label=label, color=color)
        axes[1].scatter(
            x, [100 * min(m["timely"]["ci95"][0] for m in row["both_changed"]) for row in rows], color=color
        )
    axes[0].axhline(0.05, linestyle="--", color="#75848d")
    axes[1].axhline(60, linestyle="--", color="#75848d")
    axes[0].set(title="Верхняя граница E[V]", ylabel="Ложные адреса за сутки")
    axes[1].set(title="Нижняя граница обнаружения", ylabel="Доля в срок, %")
    for axis in axes:
        axis.set(xticks=[1, 2], xlabel="Когорта", xlim=(0.55, 2.45), ylim=(0, None))
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_method()
    if args.smoke:
        for bank in (59, 119, 199):
            row, _ = cohort(SEEDS[0], bank, 50, 20)
            json.dumps(row, allow_nan=False)
        print("Smoke passed.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    rows, combined = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        row, arrays = cohort(seeds, 5999, 16000, 4000)
        rows.append(row)
        combined.update({f"cohort_{index}_{k}": v for k, v in arrays.items()})
    plot_summary(rows, out / "comparison.png")
    np.savez_compressed(out / "paths.npz", **combined)
    (out / "summary.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(rows, allow_nan=False))


if __name__ == "__main__":
    main()
