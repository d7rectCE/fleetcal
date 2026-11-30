"""Validate fixed local scores in correlated and partially changed fleets."""

import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from evaluation import bounded_upper, summarize_park

ROOT = Path(__file__).resolve().parent
LIBRARY = ROOT.parent / "E04H-scenario-envelope"
sys.path.insert(0, str(LIBRARY))

from envelope import DESIGN, SAFETY, TAU, TYPICAL, H, N, observed_paths, read_bank
from scenarios import garch_innovations

from fleetcal.fleet import bh

PUBLIC = LIBRARY / "results" / "envelope"
FLEETS = ((2, 0.025, "rank_shewhart"), (5, 0.01, "rank"), (10, 0.005, "rank"))
SEED = 202611212901
TAIL = 0.05 / 11


@nb.njit(cache=True)
def ar_garch(t_draws, phi, alpha, beta, center, scale):
    signed = np.empty_like(t_draws)
    for model in range(t_draws.shape[0]):
        innovations = garch_innovations(t_draws[model].copy(), alpha[model], beta[model])
        previous = 0.0
        weight = np.sqrt(1 - phi[model] ** 2)
        for tick in range(t_draws.shape[1]):
            previous = phi[model] * previous + weight * innovations[tick]
            signed[model, tick] = scale[model] * (center[model] + previous)
    return signed


def role(case):
    return case["phi"], case["garch_alpha"], case["garch_beta"], case["location"], case["unit_sd"]


def geometry(k, split):
    mask = np.zeros(k, dtype=bool)
    if split == "one":
        mask[0] = True
    if split == "many":
        mask[: round(0.6 * k)] = True
    if split == "all":
        mask[:] = True
    return mask


def generate(rng, k, banks, settings, shared, mixed, stress):
    burn = 350
    phase = int(rng.integers(24))
    t_paths = rng.standard_t(4, size=(k, burn + N + H)) / np.sqrt(2)
    if shared:
        together = rng.random(burn + N + H) < shared
        t_paths[:, together] = rng.standard_t(4, size=int(together.sum())) / np.sqrt(2)
    continuous = ar_garch(t_paths, *settings)[:, burn:]
    changed = rng.permutation(mixed)
    center = settings[-2] * settings[-1]
    if changed.any():
        continuous[changed, N + TAU :] = center[changed, None] + 1.5 * (
            continuous[changed, N + TAU :] - center[changed, None]
        )
    if stress:
        event = slice(N + 240, N + 312)
        continuous[:, event] = center[:, None] + 2 * (continuous[:, event] - center[:, None])
    days = (phase + N + H + 23) // 24
    coupled_mask = rng.random(days) < shared
    common = rng.random(days)
    for model, bank in enumerate(banks):
        indexes = (np.where(coupled_mask, common, rng.random(days)) * len(bank)).astype(int)
        observed = bank[indexes].ravel()[phase : phase + N + H]
        continuous[model, ~observed] = np.nan
    return continuous, changed


def library_scores(folder):
    thresholds = pd.read_csv(folder / "thresholds.csv")
    arrays = []
    for label in TYPICAL:
        parts = sorted((folder / "parts").glob(f"{label}-train-*.npy"))
        maxima = np.concatenate([np.load(file, allow_pickle=False) for file in parts])
        if maxima.shape != (160000, 2):
            raise ValueError("Only the frozen complete calibration library can be used")
        arrays.append(np.sort(maxima, axis=0).T.copy())
    return thresholds, np.stack(arrays)


def local_p(maxima, arrays, pair):
    ranks = np.array(
        [[np.searchsorted(samples[column], maxima[column], side="left") for column in range(2)] for samples in arrays]
    )
    p = ((arrays.shape[-1] - ranks + 1) / (arrays.shape[-1] + 1)).max(axis=0)
    if pair:
        return min(1.0, p[0] / (0.8 * SAFETY), p[1] / (0.2 * SAFETY))
    return min(1.0, p[0] / SAFETY)


def run_part(task):
    k, q, policy, scene, shared, start, stop, limits, arrays = task
    cfg = {part["name"]: part for part in json.loads(DESIGN.read_text(encoding="utf-8"))["scenarios"]}
    cases = [cfg[TYPICAL[model % 2]] for model in range(k)]
    banks = [read_bank(case["mask_bank"]) for case in cases]
    settings = np.array([role(case) for case in cases]).T.copy()
    shapes = (stop - start, k)
    s = ("null", "one", "many", "all", "stress").index(scene)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, k, int(10 * shared), s, start]))
    earliest = np.full(shapes, H, dtype=np.int16)
    final_bh = np.full(shapes, H, dtype=np.int16)
    changed = np.zeros(shapes, dtype=bool)
    pair = policy == "rank_shewhart"
    mask = geometry(k, scene)
    for rep in range(stop - start):
        residual, changed[rep] = generate(rng, k, banks, settings, shared, mask, scene == "stress")
        p = np.ones(k)
        for model, track in enumerate(residual):
            ref = np.sort(np.abs(track[:N][np.isfinite(track[:N])]))
            path = observed_paths(ref, track[N:])[:, (0, 2)]
            scores = path.max(axis=0)
            p[model] = local_p(scores, arrays, pair)
            crossed = (path > limits).any(axis=1) if pair else path[:, 0] > limits[0]
            if crossed.any():
                earliest[rep, model] = crossed.argmax()
            if (p[model] <= q) != crossed.any():
                raise AssertionError(f"p and direct threshold disagree in {k}, {q}, {policy}")
        final_bh[rep, bh(p, 0.05)] = H - 1
    return earliest, final_bh, changed


def design():
    for k, q, policy in FLEETS:
        yield k, q, policy, "null", 0.0
        yield k, q, policy, "null", 0.6
        yield k, q, policy, "one", 0.6
        if k > 2:
            yield k, q, policy, "many", 0.6
        yield k, q, policy, "all", 0.6
        yield k, q, policy, "stress", 0.6


def row_result(first, changed, k, chosen, shared, q, policy, procedure):
    limit = int((~changed).sum(axis=1).max())
    stats = summarize_park(first, changed, H, TAU, limit, TAIL)
    if limit < k:
        timely = (first >= TAU) & (first < H) & changed
        misses = 1 - timely.sum(axis=1) / changed.sum(axis=1)
        stats["detection_lower"] = 1 - bounded_upper(misses, 1, TAIL)
    if procedure == "BH":
        stats["detected_delay_median"] = None
    return {"k": k, "q": q, "policy": policy, "case": chosen, "common": shared, "procedure": procedure, **stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    thresholds, arrays = library_scores(PUBLIC)
    totals = []
    output = ROOT / "results"
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for k, q, policy, name, factor in design():
            f = thresholds.loc[np.isclose(thresholds["q"], q, rtol=0, atol=1e-15)].iloc[0]
            limits = (
                np.array([f["rank_for_pair"], f["shewhart_for_pair"]])
                if policy == "rank_shewhart"
                else np.array([f["rank"]])
            )
            repeats = 100 if args.smoke else 3000 if name == "stress" else 16000
            batch = 2000
            jobs = [
                (k, q, policy, name, factor, index, min(index + batch, repeats), limits, arrays)
                for index in range(0, repeats, batch)
            ]
            parts = list(pool.map(run_part, jobs))
            first, batch_bh, changed = (np.concatenate(group) for group in zip(*parts, strict=True))
            totals.append(row_result(first, changed, k, name, factor, q, policy, "pointwise"))
            totals.append(row_result(batch_bh, changed, k, name, factor, q, policy, "BH"))
            print(k, name, factor, "complete", flush=True)
    target = output / ("envelope-fleet-smoke.csv" if args.smoke else "envelope-fleet.csv")
    pd.DataFrame(totals).to_csv(target, index=False)
    manifest = {
        "seed": SEED,
        "calibration_hash": hashlib.sha256((PUBLIC / "thresholds.csv").read_bytes()).hexdigest(),
        "smoke": args.smoke,
    }
    target.with_suffix(".json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
