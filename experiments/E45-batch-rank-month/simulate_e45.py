"""Audit the false-alarm budget under known laws of whole and short windows."""

import numpy as np
import pandas as pd
from batch_rank import PARTS, batch_table, month_table, peak_median, vector_rank
from scipy.stats import beta

LEVELS = (0.0005, 0.05, 0.10, 0.20)
SEEDS = (74500, 74501)
LAWS = {"iid": 0.0, "rho_030": 0.3, "rho_080": 0.8, "same_test": 1.0}
SHIFTS = {
    "single_2": np.array([0.0, 0.0, 0.0, 0.0, 2.0]),
    "three_2": np.array([0.0, 0.0, 2.0, 2.0, 2.0]),
    "all_2": np.full(PARTS, 2.0),
    "all_1": np.ones(PARTS),
}


def draw(rng, count, m, month_m, law):
    rho = LAWS[law]
    block_count = (m + PARTS - 1) // PARTS
    gaussian = rng.normal(size=(count, 1 + month_m + block_count, PARTS))
    common = rng.normal(size=(count, 1 + month_m + block_count, 1))
    calendar = np.sqrt(1 - rho) * gaussian + np.sqrt(rho) * common
    bank = calendar[:, month_m + 1 :].reshape(count, -1)[:, :m]
    if law == "same_test":
        bank = gaussian[:, month_m + 1 :].reshape(count, -1)[:, :m]
    whole = calendar[:, 1 : month_m + 1, :]
    return bank, peak_median(whole), whole.max(axis=2), calendar[:, 0, :]


def p_values(bank, median_bank, max_bank, test):
    size = bank.shape[1]
    median = peak_median(test)
    by_rank = 1 + (bank[:, :, None] >= test[:, None, :]).sum(axis=1)
    sorted_ranks = np.sort(by_rank, axis=1)
    weights = np.arange(1, size + 2) ** (-1.5)
    evidence = (size + 1) * weights / weights.sum()
    output = {
        "batch_median": batch_table(size)[vector_rank(bank, median)],
        "month_median": month_table(median_bank.shape[1])[vector_rank(median_bank, median)],
        "power_1_5": PARTS / np.maximum(PARTS, evidence[by_rank - 1].sum(axis=1)),
        "direct": month_table(max_bank.shape[1])[vector_rank(max_bank, test.max(axis=1))],
    }
    for order in (1, 2, 3):
        output[f"order_{order}"] = np.minimum(1.0, PARTS * sorted_ranks[:, order - 1] / (order * (size + 1)))
    return output


def calibrate(values, target):
    """Choose a cutoff plus an independent tie probability from development nulls."""
    grid, counts = np.unique(values, return_counts=True)
    cumulative = counts.cumsum()
    needed = target * len(values)
    idx = np.searchsorted(cumulative, needed, side="right")
    below = cumulative[idx - 1] if idx else 0
    return float(grid[idx]), float((needed - below) / counts[idx])


def emit(rows, seed, m, month_m, law, scenario, evidence, rules, random):
    for method, p in evidence.items():
        cutoff, tie_prob = rules[method]
        conditions = [("nominal", q, q, 1.0) for q in LEVELS]
        conditions.append(("learned_level", 0.05, cutoff, tie_prob))
        for rule, q, level, mixing in conditions:
            count = int(((p < level) | ((p == level) & (random < mixing))).sum())
            n = len(p)
            upper = beta.ppf(0.95, count + 1, n - count) if count < n else 1.0
            rows.append(
                {
                    "seed": seed,
                    "m": m,
                    "month_m": month_m,
                    "law": law,
                    "scenario": scenario,
                    "method": method,
                    "rule": rule,
                    "q": q,
                    "cutoff": level,
                    "tie_prob": mixing,
                    "runs": n,
                    "flags": count,
                    "rate": count / n,
                    "upper95": upper,
                }
            )


def simulate(quick):
    n_null = 1200 if quick else 40_000
    n_alt = 300 if quick else 4000
    n_fit = 800 if quick else 20_000
    rows = []
    for seed in SEEDS:
        rng, development = np.random.default_rng(seed), np.random.default_rng(seed + 900)
        for m, month_m in ((150, 20), (132, 14)):
            for law in LAWS:
                reference = p_values(*draw(development, n_fit, m, month_m, law))
                rules = {name: calibrate(values, 0.05) for name, values in reference.items()}
                base = draw(rng, n_null, m, month_m, law)
                emit(rows, seed, m, month_m, law, "null", p_values(*base), rules, rng.random(n_null))
                bank, median_bank, max_bank, test = draw(rng, n_alt, m, month_m, law)
                random = rng.random(n_alt)
                for scenario, shift in SHIFTS.items():
                    evidence = p_values(bank, median_bank, max_bank, test + shift)
                    emit(rows, seed, m, month_m, law, scenario, evidence, rules, random)
    return pd.DataFrame(rows)
