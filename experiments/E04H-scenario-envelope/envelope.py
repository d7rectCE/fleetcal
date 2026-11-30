"""Precompute common thresholds for a finite calibrated family of loss processes."""

import argparse
import hashlib
import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from scipy import __version__ as scipy_version
from scipy.stats import beta, binom

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
E04C = ROOT.parent / "E04C-fitted-portfolio"
sys.path[:0] = [str(E04C), str(E04)]

from portfolio import TAU, H, observed_paths
from run import read_bank
from scenarios import sample_mask, synthetic_series

N, TRAINING, POWER, STRESS = 2160, 160000, 2000, 16000
SEED = 202611212701
LEVELS = np.array([0.0005, 0.005, 0.01, 0.025])
TYPICAL = ("kel_garch", "pen_garch")
STRESS_NAME = "pen_daily_regime_stress"
POLICY = ("rank", "rank_shewhart")
MODES = ("train", "null", "scale", "ramp", "rare", "cyclic")
TAIL = 0.05 / (2 * len(TYPICAL) * len(LEVELS))
SAFETY = 0.60
DESIGN = E04 / "design-development.json"


def required_null_count(q):
    repeats = 40000
    while True:
        maximum = int(binom.ppf(TAIL, repeats, q))
        if binom.cdf(maximum, repeats, q) > TAIL:
            maximum -= 1
        if maximum >= 0 and binom.cdf(maximum, repeats, 0.65 * q) >= 0.90:
            return repeats
        repeats += 2000


def sample(case, rng, mode, mask_bank=None, fixed_reference=None):
    phase = int(rng.integers(24))
    n = N if fixed_reference is None else 0
    change = {"kind": "scale", "tau": TAU, "magnitude": 1.5} if mode == "scale" else {"kind": "null"}
    reference, future = synthetic_series(rng, case, n, H, phase, change)
    mask = sample_mask(rng, mask_bank, n + H, phase)
    ordered = np.sort(np.abs(reference[mask[:n]])) if fixed_reference is None else fixed_reference
    if len(ordered) < 256:
        raise ValueError("Insufficient support for the fixed-reference rank")
    since = np.arange(1, H - TAU + 1)
    clock = (phase + n + TAU + since - 1) * np.pi / 12
    center = case["unit_sd"] * (case["location"] + case.get("daily_location", 0.0) * np.sin(clock))
    if mode == "ramp":
        future[TAU:] = center + (1 + 0.5 * np.minimum(1, since / 168)) * (future[TAU:] - center)
    elif mode == "cyclic":
        multiplier = 1 + 0.375 * (1 - np.cos(2 * np.pi * since / 168))
        future[TAU:] = center + multiplier * (future[TAU:] - center)
    elif mode == "rare":
        positions = rng.choice(np.arange(TAU, H), size=5, replace=False)
        mass = 0.5 * ordered.mean() * (H - TAU)
        future[positions] += np.where(future[positions] >= 0, 1, -1) * (mass / 5)
    paths = observed_paths(ordered, np.where(mask[n:], future, np.nan))
    return paths[:, (0, 2)]


def run_part(job):
    case, mode, start, stop, calibration, directory = job
    geometry = (*TYPICAL, STRESS_NAME).index(case["name"])
    family = MODES.index(mode)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, geometry, family, start]))
    bank = read_bank(case["mask_bank"])
    if mode == "train":
        output = np.empty((stop - start, 2))
        for i in range(len(output)):
            output[i] = sample(case, rng, "null", bank).max(axis=0)
    else:
        output = np.full((stop - start, len(LEVELS), len(POLICY)), H, dtype=np.int16)
        for i in range(len(output)):
            scores = sample(case, rng, mode, bank)
            raw = scores[:, :1] > calibration[None, :, 0]
            combo = (scores[:, None, :] > calibration[None, :, 1:]).any(axis=-1)
            found = np.stack((raw, combo), axis=-1)
            output[i] = np.where(found.any(axis=0), found.argmax(axis=0), H)
    target = directory / f"{case['name']}-{mode}-{start:06}.npy"
    temporary = target.with_suffix(".tmp.npy")
    np.save(temporary, output)
    temporary.replace(target)
    return target


def collect(pool, cases, mode, repeats, calibration, directory, batch=400):
    jobs, ready = {}, {case["name"]: [] for case in cases}
    for case in cases:
        for start in range(0, repeats, batch):
            stop = min(start + batch, repeats)
            path = directory / f"{case['name']}-{mode}-{start:06}.npy"
            shape = (stop - start, 2) if mode == "train" else (stop - start, len(LEVELS), len(POLICY))
            if path.exists() and np.load(path, mmap_mode="r").shape == shape:
                ready[case["name"]].append(path)
            else:
                future = pool.submit(run_part, (case, mode, start, stop, calibration, directory))
                jobs[future] = case["name"]
    for future in as_completed(jobs):
        ready[jobs[future]].append(future.result())
    return {
        name: np.concatenate([np.load(p, allow_pickle=False) for p in sorted(paths)]) for name, paths in ready.items()
    }


def make_thresholds(training):
    budgets = LEVELS[:, None] * SAFETY * np.array([1.0, 0.8, 0.2])
    candidates = []
    for maxima in training.values():
        ordered = np.sort(maxima, axis=0)
        rank = np.floor(budgets * (len(maxima) + 1)).astype(int)
        ranks_available = rank >= 1
        limits = ordered[-np.maximum(rank, 1), np.array([0, 0, 1])]
        candidates.append(np.where(ranks_available, limits, np.inf))
    return np.stack(candidates).max(axis=0)


def result_rows(case, mode, hits):
    tau = 0 if mode == "null" else TAU
    n = len(hits)
    for idx, level in enumerate(LEVELS):
        for policy, name in enumerate(POLICY):
            times = hits[:, idx, policy]
            correct = (tau <= times) & (times < H)
            count = int(correct.sum())
            yield {
                "case": case,
                "mode": mode,
                "q": level,
                "policy": name,
                "n": n,
                "count": count,
                "actual": count / n,
                "lower": beta.ppf(TAIL, count, n - count + 1) if count else 0.0,
                "upper": beta.ppf(1 - TAIL, count + 1, n - count) if count < n else 1.0,
                "median_delay": np.median(times[correct] - tau) if count and tau else None,
                "premature": int((times < tau).sum()),
            }


def conditional_run(job):
    case, cal, op, repeats = job
    geometry = TYPICAL.index(case["name"])
    rng = np.random.default_rng(np.random.SeedSequence([SEED, geometry, 97, op]))
    bank = read_bank(case["mask_bank"])
    phase = int(rng.integers(24))
    _, reference = synthetic_series(rng, case, 0, N, phase, {"kind": "null"})
    ordered = np.sort(np.abs(reference[sample_mask(rng, bank, N, phase)]))
    q_index = int(np.flatnonzero(LEVELS == 0.01)[0])
    individual = 0
    joined = 0
    for _ in range(repeats):
        maximum = sample(case, rng, "null", bank, ordered).max(axis=0)
        individual += int(maximum[0] > cal[q_index, 0])
        joined += int((maximum > cal[q_index, 1:]).any())
    return [
        {"case": case["name"], "reference": op, "rule": name, "runs": repeats, "count": count}
        for name, count in zip(POLICY, (individual, joined), strict=True)
    ]


def digest(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    settings = (
        (1000, 150, 50, 50, 100) if args.smoke else (TRAINING, required_null_count(LEVELS.min()), POWER, STRESS, 8000)
    )
    train, null, power, stress, conditional = settings
    cases = json.loads(DESIGN.read_text(encoding="utf-8"))["scenarios"]
    typical = [case for case in cases if case["name"] in TYPICAL]
    outlier = [case for case in cases if case["name"] == STRESS_NAME]
    output = ROOT / "results" / ("smoke-verified" if args.smoke else "envelope")
    directory = output / "parts"
    directory.mkdir(exist_ok=True, parents=True)
    report = {
        "design": digest(DESIGN),
        "seed": SEED,
        "n": N,
        "h": H,
        "repeats": settings,
        "bootstrap_margin": SAFETY,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "numba": nb.__version__,
        "scipy": scipy_version,
        "source": {
            file.name: digest(file)
            for file in (Path(__file__), E04C / "portfolio.py", E04 / "scenarios.py", E04 / "run.py")
        },
        "inputs": {c["name"]: digest(E04 / c["mask_bank"]) for c in typical + outlier},
    }
    frozen = json.dumps(report, indent=2) + "\n"
    manifest = output / "manifest.json"
    if manifest.exists() and manifest.read_text(encoding="utf-8") != frozen:
        raise ValueError("Refusing to mix data from different library simulations")
    manifest.write_text(frozen, encoding="utf-8")
    records = []
    print("Training/null/power/stress/conditional", settings, flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        limits = make_thresholds(collect(pool, typical, "train", train, None, directory))
        df = pd.DataFrame(limits, columns=["rank", "rank_for_pair", "shewhart_for_pair"])
        df.insert(0, "q", LEVELS)
        df.to_csv(output / "thresholds.csv", index=False)
        print("Fixed thresholds written", flush=True)
        for mode in MODES[1:]:
            repeats = null if mode == "null" else power
            for case, rows in collect(pool, typical, mode, repeats, limits, directory).items():
                records.extend(result_rows(case, mode, rows))
            for case, rows in collect(
                pool, outlier, mode, stress if mode == "null" else power, limits, directory
            ).items():
                records.extend(result_rows(case, mode, rows))
            print(mode, "complete", flush=True)
        cond_tasks = [(case, limits, op, conditional) for case in typical for op in range(1 if args.smoke else 6)]
        rates = [row for rows in pool.map(conditional_run, cond_tasks) for row in rows]
    pd.DataFrame(records).to_csv(output / "metrics.csv", index=False)
    pd.DataFrame(rates).to_csv(output / "fixed-reference.csv", index=False)


if __name__ == "__main__":
    main()
