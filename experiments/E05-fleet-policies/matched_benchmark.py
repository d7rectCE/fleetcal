"""Compare finite-horizon alarm scores with oracle training and held-out size."""

import argparse
import json
import sys
import time
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
E04C = ROOT.parent / "E04C-fitted-portfolio"
sys.path[:0] = [str(E04C), str(E04)]

from portfolio import TAU, H, N, generate_outer, observed_paths
from run import read_bank

LEVELS = np.array([0.005, 0.01])
NAMES = ("rank", "raw10", "shewhart", "raw25", "ewma", "page_hinkley", "mae", "wasserstein")
POLICIES = (*NAMES, "rank_raw", "rank_shewhart")


@nb.njit(cache=True)
def wasserstein(ordered, window, spread):
    """Integrate the absolute empirical CDF difference by merging support points."""
    sample = np.sort(window)
    left = min(ordered[0], sample[0])
    a, b, distance = 0, 0, 0.0
    while a < len(ordered) or b < len(sample):
        x = ordered[a] if a < len(ordered) else np.inf
        y = sample[b] if b < len(sample) else np.inf
        right = min(x, y)
        distance += (right - left) * abs(a / len(ordered) - b / len(sample))
        a += x == right
        b += y == right
        left = right
    return distance / spread


@nb.njit(cache=True)
def paths(ordered, series):
    primary = observed_paths(ordered, series)
    center, scale = ordered.mean(), ordered.std()
    result = np.full((len(series), 8), -np.inf)
    result[:, :3] = primary
    state, ewma = 0.0, 0.0
    running_mean, deviation, minimum = 0.0, 0.0, 0.0
    count = 0
    window = np.empty(168)
    eligible = 0
    for hour, value in enumerate(series):
        if np.isfinite(value):
            loss = abs(value)
            z = (loss - center) / scale
            state = max(0.0, state + z - 0.25)
            ewma += 0.05 * (z - ewma)
            count += 1
            running_mean += (z - running_mean) / count
            deviation += z - running_mean - 0.005
            minimum = min(minimum, deviation)
            result[hour, 3] = state
            result[hour, 4] = ewma
            if count >= 30:
                result[hour, 5] = deviation - minimum
            window[eligible] = loss
            eligible += 1
        if (hour + 1) % 168 == 0:
            if eligible >= 135:
                result[hour, 6] = window[:eligible].mean()
                result[hour, 7] = wasserstein(ordered, window[:eligible], max(scale, 0.001))
            eligible = 0
    return result


def cuts(sorted_maxima, levels):
    positions = np.floor(np.asarray(levels) * (len(sorted_maxima) + 1)).astype(int)
    return sorted_maxima[-positions]


def alarm(score, cutoff):
    hit = score[:, None, :] > cutoff[None, :, :]
    return np.where(hit.any(axis=0), hit.argmax(axis=0), H)


def sample_score(rng, fixed_reference, case, bank, mode):
    # Reuse the same future law, mask and stress mechanisms as E04C. The scored
    # transform is fitted once on a fixed 2020 support; only the injected rare
    # loss mass is based on the auxiliary simulated Phase I in generate_outer.
    _, future, _ = generate_outer(case, bank, mode, rng)
    return paths(fixed_reference, future)


def evaluate(case, fixed_reference, bank, training, testing, power):
    scenario = ("kel_garch", "pen_garch").index(case["name"])
    rng = np.random.default_rng(np.random.SeedSequence([202611211401, scenario]))
    training_maxima = np.array(
        [sample_score(rng, fixed_reference, case, bank, "null").max(axis=0) for _ in range(training)]
    )
    ordered = np.sort(training_maxima, axis=0)
    thresholds = np.column_stack([cuts(ordered[:, i], LEVELS) for i in range(ordered.shape[1])])
    rank_threshold = cuts(ordered[:, 0], 0.8 * LEVELS)
    tail_threshold = np.column_stack([cuts(ordered[:, i], 0.2 * LEVELS) for i in (1, 2)])
    combined_thresholds = np.column_stack((rank_threshold, tail_threshold))
    records = []
    for i, mode in enumerate(("null", "scale", "ramp", "rare", "cyclic")):
        rng = np.random.default_rng(np.random.SeedSequence([202611211402 + i, scenario]))
        trials = testing if mode == "null" else power
        results = np.empty((trials, len(LEVELS), len(POLICIES)), dtype=np.int16)
        start = time.perf_counter()
        for trial in range(trials):
            values = sample_score(rng, fixed_reference, case, bank, mode)
            results[trial, :, : len(NAMES)] = alarm(values, thresholds)
            components = alarm(values[:, :3], combined_thresholds)
            results[trial, :, len(NAMES) :] = np.minimum(components[:, :1], components[:, 1:])
        for j, q in enumerate(LEVELS):
            for k, name in enumerate(POLICIES):
                tau = 0 if mode == "null" else TAU
                crossing = results[:, j, k]
                timely = (tau <= crossing) & (crossing < H)
                n = int(timely.sum())
                records.append(
                    {
                        "case": case["name"],
                        "mode": mode,
                        "q": q,
                        "policy": name,
                        "n": trials,
                        "found": n,
                        "level_or_power": n / trials,
                        "lower": beta.ppf(0.025, n, trials - n + 1) if n else 0,
                        "upper": beta.ppf(0.975, n + 1, trials - n) if n < trials else 1,
                        "premature": int((crossing < tau).sum()),
                        "delay": np.median(crossing[timely] - tau) if tau and n else None,
                    }
                )
        print(case["name"], mode, trials, f"{time.perf_counter() - start:.2f}s", flush=True)
    return records


def verify_native_rows(csv_path):
    native = pd.read_csv(csv_path)
    if len(native) != 12:
        raise ValueError("Expected 12 native API comparisons")
    largest_error = np.zeros(2)
    for turbine, group in native.groupby("turbine"):
        source = ROOT.parent / "E03-scada-residuals" / "results" / f"{turbine}.csv.gz"
        data = pd.read_csv(source, usecols=["target_year", "healthy_soft", "power_pu", "prediction_healthy_soft_curve"])
        signed = (data["power_pu"] - data["prediction_healthy_soft_curve"]).where(data["healthy_soft"])
        reference = np.sort(signed.loc[data["target_year"].eq(2020)].iloc[:N].abs().dropna().to_numpy())
        future = signed.loc[data["target_year"].eq(2021)].to_numpy()
        for row in group.itertuples():
            evaluated = paths(reference, future[row.start_2021 : row.start_2021 + 168])[-1, 6:]
            largest_error = np.maximum(largest_error, np.abs(evaluated - np.array([row.mae, row.wasserstein])))
    if not np.all(largest_error < 1e-12):
        raise AssertionError(f"Benchmark and native scores differ: {largest_error}")
    print(f"Native API compared to the benchmark kernel: max errors {largest_error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--verify-native", action="store_true")
    args = parser.parse_args()
    if args.verify_native:
        verify_native_rows(ROOT / "results" / "matched-baseline-api.csv")
        return
    repeats = (1000, 100, 20) if args.smoke else (60000, 60000, 2000)
    configuration = json.loads((E04 / "design-development.json").read_text(encoding="utf-8"))
    records = []
    for case in configuration["scenarios"]:
        if case["name"] not in {"kel_garch", "pen_garch"}:
            continue
        file = E04 / case["mask_bank"]
        ref = pd.read_csv(file, usecols=["target_year", "healthy_soft", "loss_healthy_soft"])
        ref = ref.loc[ref["target_year"].eq(2020)].iloc[:N]
        available = np.sort(ref.loc[ref["healthy_soft"], "loss_healthy_soft"].dropna().to_numpy())
        records.extend(evaluate(case, available, read_bank(case["mask_bank"]), *repeats))
    results = pd.DataFrame(records)
    output = ROOT / "results"
    results.to_csv(output / ("matched-smoke.csv" if args.smoke else "matched-benchmark.csv"), index=False)
    if args.smoke:
        return
    pivot = results.pivot(index=["case", "q", "policy"], columns="mode", values="level_or_power")
    lines = [
        "# E05E. Detectors at empirically matched local sizes",
        "",
        "Oracle-trained fixed-reference comparison. Intervals, delays and premature alarms are in the output CSV.",
        "",
        "| Case | q | Policy | Null | Scale | Ramp | Rare | Cyclic |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for (case, q, policy), row in pivot.iterrows():
        lines.append(
            f"| {case} | {q} | {policy} | {row['null']:.4f} | {row['scale']:.1%} | "
            f"{row['ramp']:.1%} | {row['rare']:.1%} | {row['cyclic']:.1%} |"
        )
    lines.append("")
    (ROOT / "report" / "MATCHED-BENCHMARK.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
