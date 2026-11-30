"""Compare weighted ranks across prescribed physical operating mixes."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT.parent / "E07C-joint-score"), str(ROOT.parent / "E05J-real-score-transfer")]
from hydraulic_cycles import ARCHIVE
from run import COOLING, SPECS, load, standardize, trajectories

SEEDS = (202611221701, 202611221702)
REPEATS = 128
LEVELS = (0.025, 0.05, 0.10)
SCORES = ("joint_max", "PS1_ewma", "TS1_cusum")
REGIMES = ("slow_valve", "high_leakage", "low_accumulator")
POLICIES = ("uniform", "weight_2", "weight_4", "envelope_2_4")
ROLES = 40


def regimes():
    with ZipFile(ARCHIVE) as data:
        lines = np.loadtxt(data.open("profile.txt"), dtype=np.int64)
    rows = np.unique(lines[lines[:, 4] == 0, 1:4], axis=0)
    if rows.shape != (48, 3):
        raise ValueError("Expected the factorial set of 48 matched physical conditions")
    return np.array((rows[:, 0] == 73, rows[:, 1] == 2, rows[:, 2] <= 100))


def score_paths(data, train, scale, roles):
    paths = np.stack(
        [
            np.maximum.accumulate(trajectories(data[sensor], train)[:, :, index, :], axis=-1)
            for sensor, index in SPECS.items()
        ],
        axis=1,
    )
    joint = standardize(paths, scale).max(axis=1)
    return np.array([joint, paths[:, 0], paths[:, 2]])[:, :, roles]


def evaluate(paths, high):
    peaks = paths[:, 0, :, -1][:, None, None, None, :]
    comparison = (peaks >= paths[..., None]) & ~np.eye(ROLES, dtype=bool)[None, None, :, None, :]
    total_ge = comparison.sum(axis=-1) + 1
    high_ge = (comparison & high).sum(axis=-1) + high[:, None]
    tail2 = (total_ge + high_ge) / (ROLES + high.sum())
    tail4 = (total_ge + 3 * high_ge) / (ROLES + 3 * high.sum())
    tails = np.array([total_ge / ROLES, tail2, tail4, np.maximum(tail2, tail4)])
    minimum2 = (1 + high) / (ROLES + high.sum())
    minimum4 = (1 + 3 * high) / (ROLES + 3 * high.sum())
    floors = np.array([np.full(ROLES, 1 / ROLES), minimum2, minimum4, np.maximum(minimum2, minimum4)])
    crossing = tails[..., None, :] <= np.array(LEVELS)[:, None]
    first = np.where(crossing.any(axis=-1), 1 + crossing.argmax(axis=-1), 0).astype(np.uint8)
    return first, floors[:, :, None] <= np.array(LEVELS)


def bounds(rates, range_width):
    width = range_width * np.sqrt(np.log(40) / (2 * rates.size))
    return [max(0.0, float(rates.mean() - width)), min(range_width, float(rates.mean() + width))]


def summary(high, decisions, reachable, n_seeds):
    out, fleet = [], []
    for r, regime in enumerate(REGIMES):
        for odds in (2, 4):
            mass = np.where(high[:, r], odds, 1).astype(float)
            mass /= mass.sum(axis=1, keepdims=True)
            for m, method in enumerate(POLICIES):
                times = decisions[:, r, m]
                flags = times > 0
                rates = (flags * mass[:, None, None, :, None]).sum(axis=3)
                ready = (reachable[:, r, m] * mass[:, :, None]).sum(axis=1)
                correct = m == 3 or method == f"weight_{odds}"
                if correct and np.any(rates[:, :, 0] > np.array(LEVELS) + 1e-14):
                    raise AssertionError("Exact weighted null exceeded its nominal level")
                fleet_rates = rates[:, 1:, 0, 0].sum(axis=1)
                fleet.append(
                    {
                        "regime": regime,
                        "true_weight": odds,
                        "method": method,
                        "expected_false": float(fleet_rates.mean()),
                        "worst_candidate_set": float(fleet_rates.max()),
                        "null_95": bounds(fleet_rates, (2 if correct else 8) * LEVELS[0]),
                    }
                )
                for s, score in enumerate(SCORES):
                    for l, level in enumerate(LEVELS):
                        matched = rates[:, s, :, l]
                        timing = (times[:, s, :, :, l] * mass[:, None, :]).sum(axis=2)
                        conditional = np.divide(
                            timing.sum(axis=0),
                            matched.sum(axis=0),
                            out=np.full(len(COOLING), np.nan),
                            where=matched.sum(axis=0) > 0,
                        )
                        out.append(
                            {
                                "regime": regime,
                                "true_weight": odds,
                                "method": method,
                                "score": score,
                                "q": level,
                                "average_reachable": float(ready[:, l].mean()),
                                "rates": matched.mean(axis=0).tolist(),
                                "seed_rates": matched.reshape(n_seeds, -1, len(COOLING)).mean(axis=1).tolist(),
                                "delay_mean_seconds": [float(x) if np.isfinite(x) else None for x in conditional],
                                "worst_candidate_set": float(matched[:, 0].max()),
                                "null_95": bounds(matched[:, 0], level if correct else min(1.0, 4 * level)),
                            }
                        )
    return out, fleet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    repeats = 3 if args.smoke else REPEATS
    seeds = SEEDS[:1] if args.smoke else SEEDS
    start = perf_counter()
    data = load()
    regime = regimes()
    orders, conditions, decisions, available = [], [], [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        for _ in range(repeats):
            order = rng.permutation(48)
            paths = score_paths(data, order[:4], order[4:8], order[8:])
            high = regime[:, order[8:]]
            results = [evaluate(paths, membership) for membership in high]
            decisions.append([first for first, _ in results])
            available.append([reach for _, reach in results])
            orders.append(order)
            conditions.append(high)
    first = np.array(decisions)
    reach = np.array(available)
    high = np.array(conditions)
    rows, fleet = summary(high, first, reach, len(seeds))
    seconds = perf_counter() - start
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        np.savez_compressed(
            out / "roles.npz", orders=np.array(orders), memberships=high, first_second=first, reachable=reach
        )
        result = {
            "seeds": seeds,
            "repeats": repeats,
            "levels": LEVELS,
            "regimes": REGIMES,
            "policies": POLICIES,
            "scores": SCORES,
            "cooling": COOLING,
            "seconds": seconds,
            "rows": rows,
            "fleet": fleet,
        }
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{len(first)} independent permutations, {len(rows)} summary rows, {seconds:.2f} s")


if __name__ == "__main__":
    main()
