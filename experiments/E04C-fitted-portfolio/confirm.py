"""Choose a single working fleetcal portfolio, then validate it on independent series."""

import argparse
import json
import platform
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
import portfolio
from run import read_bank
from scipy import __version__ as scipy_version
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
SELECT = ROOT / "results" / "development" / "metrics.csv"
TYPICAL = ("kel_garch", "pen_garch")
REPETITIONS = {0.005: 17400, 0.01: 8700, 0.025: 3600, 0.0005: 174000}
SEEDS = (202611211601, 202611211602)
RARE_SEEDS = (202611211603, 202611211604)
POWER = 1200
TAIL = 0.0125
CHANNELS = {
    "rank": ((0,), (1.0,)),
    "raw": ((1,), (1.0,)),
    "shewhart": ((2,), (1.0,)),
    "rank_raw": ((0, 1), (0.8, 0.2)),
    "rank_shewhart": ((0, 2), (0.8, 0.2)),
}


def select_candidate(metrics):
    data = pd.read_csv(metrics, keep_default_na=False, na_values=[""])
    data = data.loc[data["cohort"].eq("pooled") & data["case"].isin(TYPICAL)]
    expected = len(TYPICAL) * len(portfolio.REPEATS) * len(portfolio.LEVELS) * len(portfolio.MARGINS) * len(CHANNELS)
    if (
        len(data) != expected
        or not data.apply(lambda row: row["repeats"] == portfolio.REPEATS[row["mode"]], axis=1).all()
    ):
        raise ValueError("Development table has not completed the frozen design")
    candidates = []
    for (q, margin, method), rows in data.groupby(["q", "margin", "policy"]):
        estimates = rows.pivot(index="case", columns="mode", values="fraction").reindex(TYPICAL)
        scale = float(estimates["scale"].min(skipna=False))
        rare = float(estimates["rare"].min(skipna=False))
        level = float(estimates["null"].max(skipna=False))
        channels, _ = CHANNELS[method]
        combined = len(channels) == 2
        if level <= 0.8 * q and scale >= 0.50 and (not combined or rare >= 0.20):
            value = min(scale, rare) if combined else scale
            candidates.append(
                (
                    q,
                    not combined,
                    -value,
                    margin,
                    method,
                    {
                        "q": q,
                        "margin": margin,
                        "policy": method,
                        "max_null": level,
                        "min_scale": scale,
                        "min_rare": rare,
                    },
                )
            )
    return min(candidates)[-1] if candidates else None


def budget_ranks(q, margin, weights, b):
    maximum = np.asarray(weights) * q
    ranks = (maximum * (b + 1) / margin).astype(int)
    ranks -= margin * (ranks / (b + 1)) > maximum
    ranks += margin * ((ranks + 1) / (b + 1)) <= maximum
    return ranks


def first_crossing(path, batches, b, ranks, channels, *, strict_full=False):
    selected = path[:, channels]
    endpoint = selected.max(axis=0)
    retained = []
    counts = np.zeros(len(ranks), dtype=int)
    draws = 0
    if not ranks.any():
        return len(path), 0
    for maxima in batches:
        local = maxima[:, channels]
        counts += (local >= endpoint).sum(axis=0)
        draws += len(local)
        if not strict_full and (counts >= ranks).all():
            return len(path), draws
        retained.append(local)
    if draws != b:
        raise ValueError(f"Expected {b} bootstrap maxima, got {draws}")
    ordered = np.sort(np.vstack(retained), axis=0)
    thresholds = np.full(len(ranks), np.inf)
    active = ranks > 0
    thresholds[active] = ordered[-ranks[active], np.flatnonzero(active)]
    crossed = (selected > thresholds).any(axis=1)
    found = int(crossed.argmax()) if crossed.any() else len(path)
    assert (found < len(path)) == (counts < ranks).any()
    return found, draws


def task_key(task):
    case, mode, seed, start, _, _, _, _ = task
    return f"{case['name']}-{mode}-{seed}-{start:06}.npz"


def run_part(task):
    case, mode, seed, start, end, accepted, b, directory = task
    mask_bank = read_bank(case["mask_bank"])
    channels, weights = CHANNELS[accepted["policy"]]
    ranks = budget_ranks(accepted["q"], accepted["margin"], weights, b)
    mode_index = tuple(portfolio.REPEATS).index(mode)
    case_index = portfolio.CASES.index(case["name"])
    alarm = np.full(end - start, portfolio.H, dtype=np.int16)
    draws = np.zeros(end - start, dtype=np.int32)
    for row, trial in enumerate(range(start, end)):
        rng = np.random.default_rng(np.random.SeedSequence([seed, case_index, mode_index, trial, 345131]))
        inner = np.random.default_rng(np.random.SeedSequence([seed, case_index, mode_index, trial, 875351]))
        reference, future, phase = portfolio.generate_outer(case, mask_bank, mode, rng)
        ordered = np.sort(np.abs(reference[np.isfinite(reference)]))
        if len(ordered) < 256 or ordered[0] == ordered[-1]:
            raise ValueError("Invalid Phase I reference")
        monitor = portfolio.observed_paths(ordered, future)
        batches = portfolio.bootstrap_batches(reference, phase, inner, b)
        alarm[row], draws[row] = first_crossing(monitor, batches, b, ranks, channels)
    path = directory / task_key(task)
    temporary = path.with_suffix(".tmp.npz")
    np.savez_compressed(temporary, alarm=alarm, draws=draws)
    temporary.replace(path)
    return task_key(task)


def summary(tasks, q):
    groups = {}
    for task in tasks:
        case, mode, _, _, _, _, _, directory = task
        with np.load(directory / task_key(task), allow_pickle=False) as data:
            groups.setdefault((case["name"], mode), []).append((data["alarm"], data["draws"]))
    result = []
    for (case, mode), group in groups.items():
        indices, draws = (np.concatenate(values) for values in zip(*group, strict=True))
        tau = 0 if mode == "null" else portfolio.TAU
        detected = (tau <= indices) & (indices < portfolio.H)
        hits, n = int(detected.sum()), len(indices)
        lower = beta.ppf(TAIL, hits, n - hits + 1) if hits else 0.0
        upper = beta.ppf(1 - TAIL, hits + 1, n - hits) if hits < n else 1.0
        result.append(
            {
                "case": case,
                "mode": mode,
                "q": q,
                "n": n,
                "hits": hits,
                "fraction": hits / n,
                "lower": lower,
                "upper": upper,
                "premature": int((indices < tau).sum()),
                "delay": np.median(indices[detected] - tau) if hits and tau else None,
                "level": ("pass" if upper <= q else "fail" if lower > q else "unresolved") if mode == "null" else "",
                "mean_inner_simulations": draws.mean(),
            }
        )
    return pd.DataFrame(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("select", "smoke", "working", "rare"), default="select")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    mode = args.mode
    if mode == "smoke":
        candidate = {"q": 0.025, "margin": 1.0, "policy": "rank_raw"}
    else:
        candidate = select_candidate(SELECT)
        print(json.dumps(candidate), flush=True)
        if candidate is None or mode == "select":
            return
    source = portfolio.E04 / "design-development.json"
    cases = [c for c in json.loads(source.read_text(encoding="utf-8"))["scenarios"] if c["name"] in portfolio.CASES]
    if mode == "rare":
        candidate |= {"q": 0.0005}
    b = 999 if mode == "smoke" else (32767 if mode == "rare" else portfolio.B)
    seeds = RARE_SEEDS if mode == "rare" else SEEDS
    output = ROOT / "results" / f"confirmation-{mode}"
    directory = output / "parts"
    directory.mkdir(parents=True, exist_ok=True)
    manifest = {
        "candidate": candidate,
        "seeds": seeds,
        "bootstrap": b,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "numba": nb.__version__,
        "pandas": pd.__version__,
        "scipy": scipy_version,
        "sources": {item.name: portfolio.sha256(item) for item in (*portfolio.SOURCES, source, Path(__file__))},
        "inputs": {case["name"]: portfolio.sha256(portfolio.E04 / case["mask_bank"]) for case in cases},
        "development": portfolio.sha256(SELECT) if mode != "smoke" else None,
    }
    metadata = output / "manifest.json"
    frozen = json.dumps(manifest, indent=2) + "\n"
    if metadata.exists() and metadata.read_text(encoding="utf-8") != frozen:
        raise ValueError("Frozen confirmation manifest does not match")
    metadata.write_text(frozen, encoding="utf-8")
    tasks = []
    q = candidate["q"]
    for case in cases:
        for kind in portfolio.REPEATS:
            repeats = REPETITIONS[q] if kind == "null" and case["name"] in TYPICAL else POWER
            for seed in seeds:
                count = 3 if mode == "smoke" else repeats // len(seeds)
                tasks.extend(
                    (case, kind, seed, i, min(i + 50, count), candidate, b, directory) for i in range(0, count, 50)
                )
    waiting = []
    for task in tasks:
        file = directory / task_key(task)
        if not file.exists():
            waiting.append(task)
            continue
        with np.load(file, allow_pickle=False) as data:
            shape = (task[4] - task[3],)
            if data["alarm"].shape != shape or data["draws"].shape != shape:
                raise ValueError(f"Unexpected part dimensions in {file.name}")
    finished = len(tasks) - len(waiting)
    print(f"{finished}/{len(tasks)} parts already finished", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_part, task) for task in waiting]
        for job in as_completed(jobs):
            name = job.result()
            finished += 1
            if finished % 10 == 0 or finished == len(tasks):
                print(f"{finished}/{len(tasks)} {name}", flush=True)
    summary(tasks, q).to_csv(output / "metrics.csv", index=False)


if __name__ == "__main__":
    main()
