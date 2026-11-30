"""Evaluate conservative rank adjustment on matched hydraulic cycles."""

import argparse
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E07C-joint-score"))
from run import COOLING, SPECS, H, load, standardize, trajectories

SEEDS = (202611211201, 202611211202)
REPEATS = 128
LEVELS = (0.025, 0.05, 0.10)
ALLOWANCES = (0, 1, 2)
SCORES = ("joint_max", "PS1_ewma", "TS1_cusum")
CASES = {"clean": 0, "low1": 1, "low2": 2, "physical1": 1, "physical2": 2}
TEST_ROLES = 40


def score_paths(data, fit, scale_fit, evaluation):
    scores = np.stack(
        [
            np.maximum.accumulate(trajectories(data[sensor], fit)[:, :, index, :], axis=-1)
            for sensor, index in SPECS.items()
        ],
        axis=1,
    )
    group = standardize(scores, scale_fit).max(axis=1)
    return np.array([group, scores[:, 0], scores[:, 2]])[:, :, evaluation]


def reference_banks(clean, intervened):
    ordered = np.sort(clean)
    below = np.nextafter(ordered[0], -np.inf)
    return (
        ordered,
        np.r_[below, ordered[:-1]],
        np.r_[below, below, ordered[:-2]],
        np.sort(np.r_[intervened[:1], clean[1:]]),
        np.sort(np.r_[intervened[:2], clean[2:]]),
    )


def evaluate_split(paths):
    endpoint = np.empty((len(SCORES), len(CASES), len(COOLING), TEST_ROLES), dtype=np.uint8)
    alarm_time = np.empty((*endpoint.shape, len(LEVELS), len(ALLOWANCES)), dtype=np.uint8)
    permitted_ranks = np.floor(TEST_ROLES * np.array(LEVELS))[:, None] - np.array(ALLOWANCES)
    for score, series in enumerate(paths):
        for test in range(TEST_ROLES):
            bank = np.arange(TEST_ROLES) != test
            clean = series[0, bank, -1]
            physical = series[1, bank, -1]
            current = series[:, test]
            for case, reference in enumerate(reference_banks(clean, physical)):
                ranks = TEST_ROLES - np.searchsorted(reference, current, side="left")
                if case == 0:
                    ideal = ranks
                else:
                    replacements = tuple(CASES.values())[case]
                    if np.any(ideal > ranks + replacements):
                        raise AssertionError("Replacement bound failed")
                endpoint[score, case, :, test] = ranks[:, -1]
                crossings = ranks[:, :, None, None] <= permitted_ranks
                times = np.where(crossings.any(axis=1), crossings.argmax(axis=1) + 1, 0)
                alarm_time[score, case, :, test] = times
    return endpoint, alarm_time


def interval(unit_rates, upper):
    average = float(np.mean(unit_rates))
    width = upper * np.sqrt(np.log(40) / (2 * len(unit_rates)))
    return [max(0.0, average - width), min(upper, average + width)]


def summarize(alarm_time):
    summary = []
    for s, score in enumerate(SCORES):
        for c, (case, replacements) in enumerate(CASES.items()):
            for i, q in enumerate(LEVELS):
                clean = alarm_time[:, :, s, 0, :, :, i, 0]
                for j, k in enumerate(ALLOWANCES):
                    times = alarm_time[:, :, s, c, :, :, i, j]
                    flags = times > 0
                    reachable = (k + 1) / TEST_ROLES <= q
                    upper = (int(TEST_ROLES * q) + max(replacements - k, 0)) / TEST_ROLES
                    upper = upper if reachable else 0.0
                    rates = flags[:, :, 0].mean(axis=-1)
                    if np.any(rates > upper):
                        raise AssertionError("A fixed-fit null frequency exceeded its rank bound")
                    pooled = rates.ravel()
                    summary.append(
                        {
                            "score": score,
                            "case": case,
                            "level": q,
                            "allowance": k,
                            "reachable": reachable,
                            "flags": flags.sum(axis=(1, 3)).tolist(),
                            "median_seconds": [
                                float(np.median(t)) if t.size else None
                                for t in (times[:, :, e][flags[:, :, e]] for e in range(len(COOLING)))
                            ],
                            "paired_median_change_seconds": [
                                float(np.median(t)) if t.size else None
                                for t in (
                                    (times[:, :, e].astype(int) - clean[:, :, e])[flags[:, :, e] & (clean[:, :, e] > 0)]
                                    for e in range(len(COOLING))
                                )
                            ],
                            "null_interval_95": interval(pooled, upper),
                        }
                    )
    local_fleet = []
    for c, (case, replacements) in enumerate(CASES.items()):
        for j, k in enumerate(ALLOWANCES):
            flags = alarm_time[:, :, 1:, c, 0, :, 0, j] > 0
            unit_rates = flags.sum(axis=2).mean(axis=-1)
            upper = 2 * (1 + max(replacements - k, 0)) / TEST_ROLES if k == 0 else 0.0
            local_fleet.append(
                {
                    "case": case,
                    "allowance": k,
                    "false_count": flags.sum(axis=(1, 2, 3)).tolist(),
                    "interval_95": interval(unit_rates.ravel(), upper),
                }
            )
    return summary, local_fleet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    seeds, repeats = (SEEDS[:1], 3) if args.smoke else (SEEDS, REPEATS)
    start = perf_counter()
    data = load()
    read_seconds = perf_counter() - start
    fit_seconds = rank_seconds = 0.0
    orders, ranks, alarms = [], [], []
    for seed in seeds:
        generator = np.random.default_rng(seed)
        for _ in range(repeats):
            order = generator.permutation(48)
            start = perf_counter()
            paths = score_paths(data, order[:4], order[4:8], order[8:])
            fit_seconds += perf_counter() - start
            start = perf_counter()
            endpoint, alarm_times = evaluate_split(paths)
            rank_seconds += perf_counter() - start
            orders.append(order)
            ranks.append(endpoint)
            alarms.append(alarm_times)
    shape = len(seeds), repeats
    orders = np.array(orders).reshape(*shape, 48)
    ranks = np.array(ranks).reshape(*shape, *endpoint.shape)
    alarms = np.array(alarms).reshape(*shape, *alarm_times.shape)
    summary, local_fleet = summarize(alarms)
    results = {
        "seeds": seeds,
        "repeats": repeats,
        "horizon": H,
        "efficiencies": COOLING,
        "cases": CASES,
        "scores": SCORES,
        "levels": LEVELS,
        "allowances": ALLOWANCES,
        "test_roles": TEST_ROLES,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "summary": summary,
        "local_fleet": local_fleet,
        "seconds": {"read": read_seconds, "scores": fit_seconds, "rank": rank_seconds},
    }
    if not args.smoke:
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        np.savez_compressed(out / "roles-and-decisions.npz", orders=orders, ranks=ranks, alarm_times=alarms)
        (out / "summary.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({name: results[name] for name in ("seeds", "repeats", "python", "numpy", "seconds")}))


if __name__ == "__main__":
    main()
