"""Compare fitted and oracle monthly boundaries with genuine training randomness."""

import numpy as np
import pandas as pd
from confidence_caps import mixture_upper
from evidence import group_paths, log_paths, release
from scipy.stats import beta

SEEDS = (391071, 391072)
H = 720
K = 3
TRAIN = (720, 2880)
THETA = np.array([0.03, 0.73])
CHANGED_PERSISTENCE = np.array([0.01, 0.91])
GROUP_BUDGET = 0.01
RARE_BUDGET = 0.0001
SCENARIOS = ("clean", "rise", "persistence")
LEVEL = 0.05
RARE = 0.0005


def common_uniform(rng, n):
    return np.where(rng.random((n, 1)) < 0.60, rng.random((n, 1)), rng.random((n, K)))


def training(rng, n):
    state = rng.random((n, K)) < 0.10
    visits = np.zeros((n, 2, K), dtype=int)
    hits = visits.copy()
    snapshots = []
    for hour in range(1, max(TRAIN) + 1):
        prior = state
        state = common_uniform(rng, n) < np.where(prior, THETA[1], THETA[0])
        visits[:, 0] += ~prior
        visits[:, 1] += prior
        hits[:, 0] += ~prior & state
        hits[:, 1] += prior & state
        if hour in TRAIN:
            snapshots.append((hour, visits.copy(), hits.copy(), state.copy()))
    return snapshots


def monitoring(rng, state, scenario):
    n = len(state)
    hits = np.empty((n, H, K), dtype=bool)
    prior = np.empty_like(hits)
    actual = CHANGED_PERSISTENCE if scenario == "persistence" else THETA
    for t in range(H):
        prior[:, t] = state
        cap = np.where(state, actual[1], actual[0])
        if scenario == "rise" and t >= 240:
            cap[:, 0] += 0.08
        state = common_uniform(rng, n) < cap
        hits[:, t] = state
    return hits, prior


def first_times(hits, prior, table, delta, levels):
    limits = np.where(prior, table[:, 1, None, :], table[:, 0, None, :])
    wealth = log_paths(hits, limits)
    group = group_paths(wealth)
    first = {}
    for q in levels:
        first[q] = np.column_stack((release(group, q - delta)[0], release(wealth, q - delta / K)[0]))
    if LEVEL in levels:
        first["addressed"] = release(wealth, (LEVEL - delta) / K)[0]
    return first


def trials(seed, scenario, total, output):
    rng = np.random.default_rng(seed)
    records = {}
    for start in range(0, total, 512):
        n = min(total - start, 512)
        for span, n_visit, n_hit, state in training(rng, n):
            hits, prior = monitoring(rng, state, scenario)
            oracle = np.broadcast_to(THETA[None, :, None], (n, 2, K))
            rates = np.divide(n_hit, n_visit, out=np.ones(n_hit.shape), where=n_visit != 0)
            plug = np.clip(rates + 0.05, 0.01, 1)
            capped = mixture_upper(n_hit, n_visit, GROUP_BUDGET / (2 * K))
            schemes = [
                ("oracle", oracle, 0.0, (LEVEL, RARE) if span == max(TRAIN) else (LEVEL,)),
                ("plugin", plug, 0.0, (LEVEL,)),
                ("confidence", capped, GROUP_BUDGET, (LEVEL,)),
            ]
            if span == max(TRAIN):
                rare = mixture_upper(n_hit, n_visit, RARE_BUDGET / (2 * K))
                schemes.append(("confidence_rare", rare, RARE_BUDGET, (RARE,)))
            for name, table, delta, levels in schemes:
                missed = (table < oracle).any(axis=(1, 2))
                records.setdefault(f"{span}|{name}|missed", []).append(missed)
                for key, first in first_times(hits, prior, table, delta, levels).items():
                    records.setdefault(f"{span}|{name}|{key}", []).append(first)

    arrays = {key: np.concatenate(parts) for key, parts in records.items()}
    np.savez_compressed(output / f"simulation-{seed}-{scenario}.npz", **arrays)
    print(f"{seed} {scenario}: {total} independent settings", flush=True)
    return summaries(arrays, seed, scenario)


def interval(k, n):
    return (beta.ppf(0.025, k, n - k + 1) if k else 0.0, beta.ppf(0.975, k + 1, n - k) if k < n else 1.0)


def summaries(arrays, seed, scenario):
    rows = []
    onset = 0 if scenario == "persistence" else 240
    for label, data in arrays.items():
        span, method, level = label.split("|")
        meta = {"seed": seed, "scenario": scenario, "training": int(span), "method": method, "n": len(data)}
        if level == "missed":
            k = int(data.sum())
            lower, upper = interval(k, len(data))
            rows.append({**meta, "unit": "missed", "flags": k, "rate": data.mean(), "lower": lower, "upper": upper})
        elif level == "addressed":
            healthy = data if scenario == "clean" else data[:, 1:] if scenario == "rise" else data[:, :0]
            rows.append({**meta, "unit": "mean_V", "level": LEVEL / K, "rate": (healthy > 0).sum(axis=1).mean()})
        else:
            for col, unit in ((0, "park"), (1, "model1")):
                first = data[:, col]
                k = int((first > 0).sum())
                timely = first > onset
                lower, upper = interval(k, len(first))
                rows.append(
                    {
                        **meta,
                        "unit": unit,
                        "level": float(level),
                        "flags": k,
                        "rate": k / len(first),
                        "lower": lower,
                        "upper": upper,
                        "premature": int(((first > 0) & (first <= onset)).sum()) if scenario != "clean" else None,
                        "timely": int(timely.sum()) if scenario != "clean" else None,
                        "delay": float(np.median(first[timely] - onset))
                        if scenario != "clean" and timely.any()
                        else None,
                    }
                )
    return rows


def simulate(output, smoke):
    rows = []
    for seed in SEEDS[:1] if smoke else SEEDS:
        for case in SCENARIOS:
            n = (1000 if case == "clean" else 300) if smoke else (40000 if case == "clean" else 4000)
            rows.extend(trials(seed, case, n, output))
    pd.DataFrame(rows).to_csv(output / "simulation.csv", index=False)
