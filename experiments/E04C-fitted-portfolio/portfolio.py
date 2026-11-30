"""Joint finite-horizon screening of bounded and magnitude-sensitive loss scores."""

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
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
E04 = ROOT.parent / "E04-dependent-calibration"
sys.path.insert(0, str(E04))

from calibrate import daily_mask_blocks, first_alerts
from model import fit_null
from run import read_bank
from scenarios import sample_mask, synthetic_series

N, H, TAU = 2000, 720, 72
B = 8191
SEEDS = (202611211121, 202611211122)
REPEATS = {"null": 1800, "scale": 400, "ramp": 400, "rare": 400, "cyclic": 400}
CASES = ("kel_garch", "pen_garch", "pen_daily_regime_stress")
LEVELS = (0.005, 0.01, 0.025)
MARGINS = (1, 1.5, 2)
NAMES = ("rank", "raw", "shewhart", "rank_raw", "rank_shewhart")
WEIGHTS = (1.0, 0.8, 0.2)
SETTINGS = tuple((q, margin, weight) for q in LEVELS for margin in MARGINS for weight in WEIGHTS)
Q = np.array([q * weight for q, _, weight in SETTINGS])
M = np.array([margin for _, margin, _ in SETTINGS])
SOURCES = (Path(__file__), *(E04 / part for part in ("model.py", "scenarios.py", "calibrate.py", "run.py")))


@nb.njit(cache=True)
def loss_scales(ordered):
    mean = ordered.mean()
    spread = max(ordered.std(), 1e-12)
    total = 0.0
    squares = 0.0
    right = 0
    for i in range(len(ordered)):
        if i == right:
            right += 1
            while right < len(ordered) and ordered[right] == ordered[i]:
                right += 1
        rank = right / len(ordered)
        total += rank
        squares += rank * rank
    rank_mean = total / len(ordered)
    rank_spread = np.sqrt(max(squares / len(ordered) - rank_mean**2, 1e-24))
    return mean, spread, rank_mean, rank_spread


@nb.njit(cache=True)
def observed_paths(ordered, monitoring):
    mean, spread, rank_mean, rank_spread = loss_scales(ordered)
    rank_cusum, raw_cusum = 0.0, 0.0
    out = np.empty((len(monitoring), 3))
    for hour, observation in enumerate(monitoring):
        peak = -np.inf
        if np.isfinite(observation):
            loss = abs(observation)
            peak = (loss - mean) / spread
            percentile = np.searchsorted(ordered, loss, side="right") / len(ordered)
            rank_cusum = max(0.0, rank_cusum + (percentile - rank_mean) / rank_spread - 0.1)
            raw_cusum = max(0.0, raw_cusum + peak - 0.1)
        out[hour, 0] = rank_cusum
        out[hour, 1] = raw_cusum
        out[hour, 2] = peak
    return out


@nb.njit(cache=True)
def fitted_maxima(model, reference_mask, blocks, phase, monitor_phase, horizon, batch, seed):
    location, scale, ar, df, innovation_scale, volatility = model
    omega, alpha, beta = volatility
    initial = omega / (1 - alpha - beta)
    history = np.zeros(len(ar))
    n = len(reference_mask)
    reference_loss = np.empty(reference_mask.sum())
    future = np.empty(horizon)
    result = np.empty((batch, 3))
    np.random.seed(seed)
    for rep in range(batch):
        count = 0
        history[:] = 0.0
        variance = initial
        source = 0
        for tick in range(-200, n + horizon):
            shock = np.sqrt(variance) * innovation_scale * np.random.standard_t(df)
            variance = omega + alpha * shock**2 + beta * variance
            value = shock
            for lag in range(len(ar)):
                value += ar[lag] * history[lag]
            for lag in range(len(ar) - 1, 0, -1):
                history[lag] = history[lag - 1]
            if len(ar):
                history[0] = value
            if tick < 0:
                continue
            hour = (phase + tick) % 24
            observation = location[hour] + scale[hour] * value
            if tick < n:
                if reference_mask[tick]:
                    reference_loss[count] = abs(observation)
                    count += 1
                continue
            point = tick - n
            mask_hour = (monitor_phase + point) % 24
            if point == 0 or mask_hour == 0:
                source = np.random.randint(len(blocks))
            future[point] = observation if blocks[source, mask_hour] else np.nan
        paths = observed_paths(np.sort(reference_loss), future)
        for detector in range(3):
            result[rep, detector] = paths[:, detector].max()
    return result


def bootstrap_batches(reference, phase, rng, b):
    available = np.isfinite(reference)
    model = fit_null(reference, phase, garch=True)
    parameters = (model.location, model.scale, model.ar, model.innovation_df, model.innovation_scale, model.volatility)
    blocks = daily_mask_blocks(available, phase)
    for start in range(0, b, 32):
        yield fitted_maxima(
            parameters,
            available,
            blocks,
            phase,
            (phase + len(reference)) % 24,
            H,
            min(b - start, 32),
            rng.integers(2**32),
        )


def generate_outer(case, bank, mode, rng):
    phase = int(rng.integers(24))
    change = {"kind": "scale", "tau": TAU, "magnitude": 1.5} if mode == "scale" else {"kind": "null"}
    reference, future = synthetic_series(rng, case, N, H, phase, change)
    active = np.arange(1, H - TAU + 1)
    clock = (phase + N + TAU + active - 1) * np.pi / 12
    center = case["unit_sd"] * (case["location"] + case.get("daily_location", 0.0) * np.sin(clock))
    if mode == "ramp":
        future[TAU:] = center + (future[TAU:] - center) * (1 + 0.5 * np.minimum(1, active / 168))
    elif mode == "cyclic":
        multiplier = 1 + 0.375 * (1 - np.cos(2 * np.pi * active / 168))
        future[TAU:] = center + (future[TAU:] - center) * multiplier
    mask = sample_mask(rng, bank, N + H, phase)
    reference = np.where(mask[:N], reference, np.nan)
    if mode == "rare":
        # Draw positions separately from availability on the original hourly grid.
        positions = rng.choice(np.arange(TAU, H), size=5, replace=False)
        mass = 0.5 * np.nanmean(np.abs(reference)) * (H - TAU)
        future[positions] += np.where(future[positions] >= 0, 1, -1) * (mass / 5)
    return reference, np.where(mask[N:], future, np.nan), phase


def policies(hits):
    standalone = hits[0::3]
    rank = hits[1::3, 0]
    tail = hits[2::3, 1:]
    return np.column_stack((standalone, np.minimum(rank[:, None], tail)))


def run_part(task):
    case, mode, seed, start, stop, b, directory = task
    bank = read_bank(case["mask_bank"])
    case_index = CASES.index(case["name"])
    mode_index = tuple(REPEATS).index(mode)
    counts = np.zeros((stop - start, 2), dtype=np.int16)
    alarm = np.full((stop - start, len(SETTINGS) // 3, len(NAMES)), H, dtype=np.int16)
    simulations = np.zeros(stop - start, dtype=np.int32)
    for offset, rep in enumerate(range(start, stop)):
        rng = np.random.default_rng(np.random.SeedSequence([seed, case_index, mode_index, rep, 81857]))
        inner = np.random.default_rng(np.random.SeedSequence([seed, case_index, mode_index, rep, 96233]))
        reference, future, phase = generate_outer(case, bank, mode, rng)
        observed = np.sort(np.abs(reference[np.isfinite(reference)]))
        if len(observed) < 256 or observed[0] == observed[-1]:
            raise ValueError("Inadequate Phase I reference")
        counts[offset] = len(observed), np.isfinite(future).sum()
        scores = observed_paths(observed, future)
        hits, simulations[offset], _ = first_alerts(scores, bootstrap_batches(reference, phase, inner, b), b, Q, M)
        alarm[offset] = policies(hits)
    target = directory / part_name(task)
    temporary = target.with_suffix(".tmp.npz")
    np.savez_compressed(temporary, alarm=alarm, simulations=simulations, counts=counts)
    temporary.replace(target)
    return target


def part_name(task):
    case, mode, seed, start, _, _, _ = task
    return f"{case['name']}-{mode}-{seed}-{start:05}.npz"


def interval(hits, total):
    return (
        beta.ppf(0.025, hits, total - hits + 1) if hits else 0.0,
        beta.ppf(0.975, hits + 1, total - hits) if hits < total else 1.0,
    )


def summarize(tasks):
    groups = {}
    for task in tasks:
        case, mode, seed, _, _, _, directory = task
        with np.load(directory / part_name(task), allow_pickle=False) as data:
            groups.setdefault((case["name"], mode, seed), []).append((data["alarm"], data["simulations"]))
            groups.setdefault((case["name"], mode, "pooled"), []).append((data["alarm"], data["simulations"]))
    lines = []
    for (case, mode, seed), arrays in groups.items():
        alarms, simulations = (np.concatenate(items) for items in zip(*arrays, strict=True))
        tau = 0 if mode == "null" else TAU
        total = len(alarms)
        for row, (q, margin, _) in enumerate(SETTINGS[0::3]):
            for channel, name in enumerate(NAMES):
                first = alarms[:, row, channel]
                timely = (tau <= first) & (first < H)
                found = int(timely.sum())
                lower, upper = interval(found, total)
                lines.append(
                    {
                        "case": case,
                        "mode": mode,
                        "cohort": seed,
                        "policy": name,
                        "q": q,
                        "margin": margin,
                        "repeats": total,
                        "found": found,
                        "fraction": found / total,
                        "lower": lower,
                        "upper": upper,
                        "premature": int((first < tau).sum()),
                        "median_delay": np.median(first[timely] - tau) if found and tau else None,
                        "mean_simulations": simulations.mean(),
                    }
                )
    return pd.DataFrame(lines)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    b = 999 if args.smoke else B
    output = ROOT / "results" / ("smoke-verified" if args.smoke else "development")
    directory = output / "parts"
    directory.mkdir(parents=True, exist_ok=True)
    design = E04 / "design-development.json"
    scenarios = [case for case in json.loads(design.read_text(encoding="utf-8"))["scenarios"] if case["name"] in CASES]
    manifest = {
        "sources": {path.name: sha256(path) for path in (*SOURCES, design)},
        "inputs": {case["name"]: sha256(E04 / case["mask_bank"]) for case in scenarios},
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "numba": nb.__version__,
            "pandas": pd.__version__,
            "scipy": scipy_version,
        },
        "bootstrap": b,
        "seeds": SEEDS,
        "reference": N,
        "horizon": H,
    }
    metadata = output / "manifest.json"
    frozen = json.dumps(manifest, indent=2) + "\n"
    if metadata.exists() and metadata.read_text(encoding="utf-8") != frozen:
        raise RuntimeError(f"Frozen run cannot resume with changed sources or inputs: {metadata}")
    metadata.write_text(frozen, encoding="utf-8")
    tasks = []
    for case in scenarios:
        for mode, repeats in REPEATS.items():
            for seed in SEEDS:
                count = 2 if args.smoke else repeats // len(SEEDS)
                tasks.extend(
                    (case, mode, seed, start, min(start + 20, count), b, directory) for start in range(0, count, 20)
                )
    pending = []
    for task in tasks:
        path = directory / part_name(task)
        if not path.exists():
            pending.append(task)
            continue
        count = task[4] - task[3]
        with np.load(path, allow_pickle=False) as data:
            if (
                data["alarm"].shape != (count, len(SETTINGS) // 3, len(NAMES))
                or data["simulations"].shape != (count,)
                or data["counts"].shape != (count, 2)
            ):
                raise ValueError(f"Unexpected part dimensions: {path}")
    done = len(tasks) - len(pending)
    print(f"Start: {done}/{len(tasks)} parts already present", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(run_part, task) for task in pending]
        for future in as_completed(futures):
            path = future.result()
            done += 1
            if done % 10 == 0 or done == len(tasks):
                print(f"{done}/{len(tasks)} {path.stem}", flush=True)
    summarize(tasks).to_csv(output / "metrics.csv", index=False)
    print("Completed", flush=True)


if __name__ == "__main__":
    main()
