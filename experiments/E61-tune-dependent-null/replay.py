"""Check a finite TUNE scan under one known dependent null law."""

import argparse
import json
import runpy
from itertools import groupby
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GAUSSIAN = runpy.run_path(str(HERE.parent / "E60-tune-replication" / "replay.py"))
prefix_sum = GAUSSIAN["prefix_sum"]
binomial_summary = GAUSSIAN["binomial_summary"]
plot = GAUSSIAN["plt"]
N = GAUSSIAN["N"]
CHANGES = GAUSSIAN["CHANGES"]
MEANS = GAUSSIAN["MEANS"]
H = 20
BURN = 200
SEEDS = ((76101, 76102), (76111, 76112))


def dependent_noise(seed, count):
    draws = np.random.default_rng(seed).normal(scale=np.sqrt(0.5), size=(N + BURN, count))
    noise = np.empty_like(draws)
    state = np.zeros(count)
    for j, innovation in enumerate(draws):
        state = 0.5 * (1 + innovation) * state + innovation
        noise[j] = state
    return noise[BURN:].T


def scores(paths, h):
    prefix = prefix_sum(paths)
    window = np.lib.stride_tricks.sliding_window_view(prefix, h + 1, axis=-1)
    totals = window[..., -1] - window[..., 0]
    partials = window[..., 1:] - window[..., :1]
    bridges = partials - totals[..., None] * (np.arange(1, h + 1) / h)
    energy = np.sum(bridges**2, axis=-1) / h**2
    numerator = (totals[..., :-h] - totals[..., h:]) ** 2 / (8 * h)
    denominator = energy[..., :-h] + energy[..., h:]
    return np.divide(numerator, denominator, out=np.full_like(numerator, np.nan), where=denominator > 0)


def check_formula():
    values = np.array([0.0, 2.0, 4.0, 1.0, 5.0, 2.0, 1.0, 3.0])

    def contrast(x, split):
        left, right = x[:split], x[split:]
        return (len(left) * len(right) / len(x) ** 1.5) * (left.mean() - right.mean())

    for h in (2, 3, 4):
        expected = []
        for cut in range(h, len(values) - h + 1):
            left = values[cut - h : cut]
            right = values[cut : cut + h]
            denominator = sum(contrast(x, split) ** 2 for x in (left, right) for split in range(1, h)) / h
            expected.append(contrast(np.r_[left, right], h) ** 2 / denominator)
        np.testing.assert_allclose(scores(values, h), expected)
        np.testing.assert_allclose(scores(values + 15.0, h), expected)
        assert np.isnan(scores(np.ones_like(values), h)).all()


def evaluate(seeds, bank_size, test_size):
    start = perf_counter()
    bank = dependent_noise(seeds[0], bank_size) + 1.0
    maxima = np.concatenate([scores(part, H).max(axis=1) for part in np.array_split(bank, 20)])
    assert np.isfinite(maxima).all()
    tail_count = int(0.05 * (bank_size + 1))
    cutoff = float(np.sort(maxima)[-tail_count])
    truth = np.abs(np.arange(H, N - H + 1)[:, None] - CHANGES) < H
    locally_null = ~truth.any(axis=1)
    noise = dependent_noise(seeds[1], test_size)
    null_scores = scores(noise + 1.0, H)
    mixed_scores = scores(noise + MEANS, H)
    assert np.isfinite(null_scores).all() and np.isfinite(mixed_scores).all()
    np.testing.assert_allclose(mixed_scores[:, locally_null], null_scores[:, locally_null], rtol=1e-10, atol=1e-12)

    full_exceedance = null_scores.max(axis=1) > cutoff
    false_in_mixed = mixed_scores[:, locally_null].max(axis=1) > cutoff
    mixed_violations = int(np.count_nonzero(false_in_mixed & ~full_exceedance))
    full = binomial_summary(int(full_exceedance.sum()), test_size)
    low, high = full["ci95"]
    summary = {
        "seeds": seeds,
        "bank_size": bank_size,
        "threshold": cutoff,
        "max_absolute_null_difference": float(
            np.max(np.abs(mixed_scores[:, locally_null] - null_scores[:, locally_null]))
        ),
        "full_scan": full,
        "locally_false_in_mixed": binomial_summary(int(false_in_mixed.sum()), test_size),
        "mixed_subset_violations": mixed_violations,
        "true_changes_crossing": int(np.count_nonzero((mixed_scores > cutoff).astype(int) @ truth)),
        "true_changes_total": test_size * len(CHANGES),
        "diagnostic_passed": low <= 0.07 and high >= 0.03 and mixed_violations == 0,
        "elapsed_s": perf_counter() - start,
    }
    records = {
        "bank_maxima": maxima,
        "null_maxima": null_scores.max(axis=1),
        "mixed_locally_null_maxima": mixed_scores[:, locally_null].max(axis=1),
    }
    return summary, records


def field_support():
    source = HERE.parent / "E03-scada-residuals" / "results" / "Kelmarsh_01.csv.gz"
    prediction = "prediction_healthy_soft_ridge_spline"
    columns = ["utc_hour", "power_pu", "soft_event", prediction]
    frame = pd.read_csv(source, usecols=columns, index_col="utc_hour", parse_dates=["utc_hour"])
    frame.index += pd.Timedelta(hours=1)
    frame["measured"] = frame.power_pu.notna() & frame[prediction].notna()
    days = frame.loc["2022"].resample("D").agg({"measured": "sum", "soft_event": "max"})
    proxy = days.index[(days.measured >= 20) & ~days.soft_event].tolist()
    runs = [
        len(list(run)) for _, run in groupby(enumerate(proxy), key=lambda item: item[1] - pd.Timedelta(days=item[0]))
    ]
    return {
        "source": "E03-scada-residuals/results/Kelmarsh_01.csv.gz",
        "year": 2022,
        "proxy_days": len(proxy),
        "full_proxy_days": int(((days.measured == 24) & ~days.soft_event).sum()),
        "longest_proxy_run_days": max(runs, default=0),
        "upper_bound_on_disjoint_proxy_720h": sum(length // 30 for length in runs),
        "minimum_for_rank_at_0_05": 19,
    }


def plot_checks(cohorts, filename):
    fig, ax = plot.subplots(figsize=(6.4, 3.5), layout="constrained")
    ax.axhline(5, color="#75828a", linestyle="--", label="Номинал 5%")
    for offset, key, text, color in (
        (-0.12, "full_scan", "Глобальный нуль", "#174868"),
        (0.12, "locally_false_in_mixed", "Локальный нуль среди сдвигов", "#9a512d"),
    ):
        data = [row[key] for row in cohorts]
        rates = 100 * np.array([item["rate"] for item in data])
        lo, hi = 100 * np.array([item["ci95"] for item in data]).T
        ax.errorbar(
            np.arange(1, 3) + offset, rates, yerr=[rates - lo, hi - rates], fmt="o", capsize=4, color=color, label=text
        )
    ax.set(xlabel="Когорта", ylabel="Ряды с ложным превышением, %", xticks=[1, 2], xlim=(0.6, 2.4))
    ax.legend(loc="best", fontsize=9)
    fig.savefig(filename, dpi=160)
    plot.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_formula()
    if args.smoke:
        row, _ = evaluate(SEEDS[0], 39, 8)
        assert row["mixed_subset_violations"] == 0
        json.dumps(row)
        print("Smoke: three direct formula checks and a paired diagnostic passed.")
        return

    output = HERE / "results"
    output.mkdir(exist_ok=True)
    cohorts, arrays = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        row, records = evaluate(seeds, 2499, 500)
        cohorts.append(row)
        arrays.update({f"cohort_{index}_{key}": value for key, value in records.items()})
    np.savez_compressed(output / "scan_maxima.npz", **arrays)
    plot_checks(cohorts, output / "comparison.png")
    report = {"cohorts": cohorts, "field_support": field_support()}
    (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
