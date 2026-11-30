"""Known conditional caps and a constant-marginal counterexample."""

import numpy as np
import pandas as pd
from evidence import group_paths, log_paths, release
from scipy.stats import beta

HORIZON = 720
K = 3
SEEDS = (381071, 381072)
ONSET = 240
SCENARIOS = {"null": 0, "persistent": HORIZON - ONSET, "shock": 24}


def batch(rng, n, length):
    previous = rng.random((n, K)) < 0.10
    hits = np.empty((n, HORIZON, K), dtype=np.bool_)
    limits = np.empty((n, HORIZON, K))
    for t in range(HORIZON):
        cap = np.where(previous, 0.73, 0.03)
        limits[:, t] = cap
        if ONSET <= t < ONSET + length:
            cap[:, 0] += 0.15
        u = np.where(rng.random((n, 1)) < 0.60, rng.random((n, 1)), rng.random((n, K)))
        previous = u < cap
        hits[:, t] = previous
    return hits, limits


def trials(seed, scenario, total, output):
    rng = np.random.default_rng(seed)
    arms = {name: {} for name in ("correct", "marginal")}
    for start in range(0, total, 256):
        n = min(total - start, 256)
        hits, limits = batch(rng, n, SCENARIOS[scenario])
        for policy, cap in (("correct", limits), ("marginal", np.full(hits.shape, 0.10))):
            local = log_paths(hits, cap)
            group = group_paths(local)
            for level in (0.05, 0.0005):
                result = arms[policy].setdefault(level, [])
                result.append(np.column_stack((release(group, level)[0], release(local, level)[0])))
            addressing = release(local, 0.05 / K)[0]
            arms[policy].setdefault("addressed", []).append(addressing)
    arrays = {
        f"{policy}_{level}": np.concatenate(items) for policy, arm in arms.items() for level, items in arm.items()
    }
    np.savez_compressed(output / f"synthetic-{seed}-{scenario}.npz", **arrays)
    print(f"simulation {seed} {scenario}: {total} panels", flush=True)


def summarize_trials(arrays, seed, scenario):
    rows = []
    for policy in ("correct", "marginal"):
        addressed = arrays[f"{policy}_addressed"] > 0
        null_members = addressed if scenario == "null" else addressed[:, 1:]
        total = len(addressed)
        for unit, rates in (("mean_V", null_members), ("mean_total_addressed", addressed)):
            rows.append(
                {
                    "seed": seed,
                    "scenario": scenario,
                    "policy": policy,
                    "level": 0.05 / K,
                    "unit": unit,
                    "n": total,
                    "rate": rates.sum(axis=1).mean(),
                }
            )
        for level in (0.05, 0.0005):
            first = arrays[f"{policy}_{level}"]
            for col, scope in ((0, "group"), (1, "local1")):
                times = first[:, col]
                flags = int((times > 0).sum())
                before = int(((times > 0) & (times <= ONSET)).sum())
                timely = (times > ONSET) & (times <= ONSET + SCENARIOS[scenario])
                interval = beta.ppf([0.025, 0.975], [flags, flags + 1], [total - flags + 1, total - flags])
                rows.append(
                    {
                        "seed": seed,
                        "scenario": scenario,
                        "policy": policy,
                        "level": level,
                        "unit": scope,
                        "n": total,
                        "flags": flags,
                        "rate": flags / total,
                        "lower": interval[0] if flags else 0.0,
                        "upper": interval[1] if flags < total else 1.0,
                        "premature": before if scenario != "null" else None,
                        "timely": timely.sum() if scenario != "null" else None,
                        "late": flags - before - int(timely.sum()) if scenario != "null" else None,
                        "median_delay_h": float(np.median(times[timely] - ONSET)) if timely.any() else None,
                    }
                )
    return rows


def simulate(output, smoke):
    for seed in SEEDS[:1] if smoke else SEEDS:
        for scenario in SCENARIOS:
            n = (1000 if scenario == "null" else 300) if smoke else (40000 if scenario == "null" else 4000)
            trials(seed, scenario, n, output)
    publish_summary(output, smoke)


def publish_summary(output, smoke):
    rows = []
    for seed in SEEDS[:1] if smoke else SEEDS:
        for scenario in SCENARIOS:
            with np.load(output / f"synthetic-{seed}-{scenario}.npz") as arrays:
                rows.extend(summarize_trials(arrays, seed, scenario))
    pd.DataFrame(rows).to_csv(output / "synthetic.csv", index=False)
