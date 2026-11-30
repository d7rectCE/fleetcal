"""Frozen-design computations for E01B/C/D; original E01/E02 code stays unchanged."""

import hashlib
import json
import math

import numba as nb
import numpy as np

from fleetcal.calib import calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import (
    CUSUM,
    EWMA,
    SLIDEMEAN,
    WINMEAN,
    DetectorSpec,
    _path_max_row,
    first_cross,
    path_max,
    spec_arrays,
)
from fleetcal.sim import ar1

SEED = 2026111301
N, H = 2000, 720
LEVELS = (0.05, 0.005, 0.0005)
SPECS = (
    DetectorSpec(CUSUM, 0.25),
    DetectorSpec(CUSUM, 0.5),
    DetectorSpec(EWMA, 0.2),
    DetectorSpec(WINMEAN, 168),
    DetectorSpec(SLIDEMEAN, 168),
)
FLEET_SPECS = (SPECS[0], SPECS[3])
FOLDERS = {"B": "E01B-level-confirmation", "C": "E01C-fleet-correction", "D": "E01D-slow-null-diagnostic"}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def tasks():
    out = []

    def add(group, cfg, total, chunk):
        config = dict(n=N, h=H, seed=SEED, **cfg)
        cid = hashlib.sha256(canonical(config).encode()).hexdigest()[:16]
        for i in range((total + chunk - 1) // chunk):
            out.append({"group": group, "cfg": config, "cid": cid, "chunk": i, "reps": min(chunk, total - i * chunk)})

    for noise in ("gauss", "t3"):
        add("B", {"kind": "null", "noise": noise, "phi": 0.6, "b": 10000}, 40000, 100)
        for delta in (0.5, 1.0):
            add("B", {"kind": "power", "noise": noise, "phi": 0.6, "b": 10000, "delta": delta}, 1000, 25)
        for delta in (0.0, 0.25, 0.5):
            add(
                "B",
                {"kind": "tolerance", "noise": noise, "phi": 0.6, "b": 10000, "delta": delta, "tol": 0.25},
                1000,
                25,
            )
    for k in (10, 100):
        for rho in (0.0, 0.6):
            add("C", {"kind": "fleet", "k": k, "rho": rho, "b": 4000, "normalization": "population"}, 1000, 2)
    # Paired causal control: same B and same innovations; only normalization differs.
    for rho in (0.0, 0.6):
        add("C", {"kind": "paired", "k": 100, "rho": rho, "b": 3000, "normalization": "paired"}, 100, 2)
    add("D", {"kind": "slow", "phi": 0.6, "phi_slow": 0.99, "amplitude": 0.5, "b": 4000}, 5000, 50)
    # First a small slice of every configuration, then interleaved chunks.
    return sorted(out, key=lambda t: (t["chunk"], t["group"], t["cid"]))


def rng_for(task):
    token = hashlib.sha256((task["group"] + canonical(task["cfg"])).encode()).digest()
    return np.random.default_rng(np.random.SeedSequence([SEED, int.from_bytes(token[:4], "little"), task["chunk"]]))


def standardize(ref, mon):
    return (mon - ref.mean()) / ref.std()


def population_abs(z):
    return (np.abs(z) - np.sqrt(2 / np.pi)) / np.sqrt(1 - 2 / np.pi)


def run_b(task, rng):
    c, r = task["cfg"], task["reps"]
    p = np.empty((r, len(SPECS)))
    hits = np.full((r, len(LEVELS), len(SPECS)), H, dtype=np.int16)
    tau = np.zeros(r, np.int16)
    tol_p = np.empty_like(p)
    for i in range(r):
        x = ar1(rng, 1, N + H, c["phi"], c["noise"])[0]
        ref, mon = x[:N], x[N:].copy()
        if c["kind"] == "power":
            tau[i] = int(rng.integers(72, 361))
            mon[tau[i] :] += c["delta"]
        elif c["kind"] == "tolerance":
            # Match the tolerance's units: estimated reference sd, not population sd.
            mon += c["delta"] * ref.std()
        seed = int(rng.integers(1 << 31))
        boot = calibrate(ref, "sieve_t", H, c["b"], seed, specs=SPECS)
        z = standardize(ref, mon)
        p[i] = pvalues_from_max(boot, path_max(z, SPECS))
        if c["kind"] == "tolerance":
            boot_tol = calibrate(ref, "sieve_t", H, c["b"], seed, tol=c["tol"], specs=SPECS)
            tol_p[i] = pvalues_from_max(boot_tol, path_max(z, SPECS))
        if c["kind"] == "power":
            thr = thresholds(boot, LEVELS)
            for j in range(len(LEVELS)):
                hits[i, j] = first_cross(z, thr[j], SPECS)
    result = {"p": p, "det_names": np.array([s.name for s in SPECS])}
    if c["kind"] == "power":
        result.update(hits=hits, tau=tau)
    if c["kind"] == "tolerance":
        result["p_tolerance"] = tol_p
    return result


def run_c(task, rng):
    c, r = task["cfg"], task["reps"]
    variants = ("population", "sample_full") if c["kind"] == "paired" else ("population",)
    p = np.empty((r, len(variants), 2, c["k"], len(FLEET_SPECS)))
    for i in range(r):
        factor = ar1(rng, 1, N + H, 0.9)[0]
        # Match E02's extra burn/crop while using identical raw innovations in paired arms.
        raw = np.abs(ar1(rng, c["k"], N + H + 300, 0.6)[:, 300:])
        pop = (raw - np.sqrt(2 / np.pi)) / np.sqrt(1 - 2 / np.pi)
        seeds = rng.integers(1 << 31, size=(2, c["k"]))
        for a, variant in enumerate(variants):
            e = (
                pop
                if variant == "population"
                else (raw - raw.mean(axis=1, keepdims=True)) / raw.std(axis=1, keepdims=True)
            )
            x = np.sqrt(c["rho"]) * factor + np.sqrt(1 - c["rho"]) * e
            for v, xv in enumerate((x, x - np.median(x, axis=0, keepdims=True))):
                for j in range(c["k"]):
                    ref, mon = xv[j, :N], xv[j, N:]
                    boot = calibrate(ref, "sieve", H, c["b"], int(seeds[v, j]), specs=FLEET_SPECS)
                    p[i, a, v, j] = pvalues_from_max(boot, path_max(standardize(ref, mon), FLEET_SPECS))
    return {"p": p, "variants": np.array(variants), "det_names": np.array([s.name for s in FLEET_SPECS])}


@nb.njit(cache=True)
def oracle_slow(b, n, h, seed, kinds, params):
    """Independent stationary reference+monitor paths, including estimated ref mean/sd."""
    np.random.seed(seed)
    out = np.empty((b, len(kinds)))
    z = np.empty(h)
    for j in range(b):
        fast, slow = np.random.normal(), np.random.normal()
        total, squares = 0.0, 0.0
        for t in range(n + h):
            fast = 0.6 * fast + 0.8 * np.random.normal()
            slow = 0.99 * slow + math.sqrt(1 - 0.99**2) * np.random.normal()
            value = (fast + 0.5 * slow) / math.sqrt(1.25)
            if t < n:
                total += value
                squares += value * value
            else:
                z[t - n] = value
        mean = total / n
        sd = math.sqrt(max(squares / n - mean * mean, 1e-12))
        for t in range(h):
            z[t] = (z[t] - mean) / sd
        _path_max_row(z, kinds, params, out[j])
    return out


def slow_observation(rng):
    # Exact stationary starts; separate components persist across the ref/monitor boundary.
    fast, slow = rng.normal(size=2)
    eps = rng.normal(size=(N + H, 2))
    x = np.empty(N + H)
    for t in range(N + H):
        fast = 0.6 * fast + 0.8 * eps[t, 0]
        slow = 0.99 * slow + np.sqrt(1 - 0.99**2) * eps[t, 1]
        x[t] = (fast + 0.5 * slow) / np.sqrt(1.25)
    return x


def run_d(task, rng):
    p = np.empty((task["reps"], 2, len(FLEET_SPECS)))
    kinds, params = spec_arrays(FLEET_SPECS)
    for i in range(task["reps"]):
        x = slow_observation(rng)
        obs = path_max(standardize(x[:N], x[N:]), FLEET_SPECS)
        boot = calibrate(x[:N], "sieve_t", H, task["cfg"]["b"], int(rng.integers(1 << 31)), specs=FLEET_SPECS)
        oracle = oracle_slow(task["cfg"]["b"], N, H, int(rng.integers(1 << 31)), kinds, params)
        p[i, 0], p[i, 1] = pvalues_from_max(boot, obs), pvalues_from_max(oracle, obs)
    return {"p": p, "schemes": np.array(["sieve_t", "oracle"]), "det_names": np.array([s.name for s in FLEET_SPECS])}


def run_task(task):
    return {"B": run_b, "C": run_c, "D": run_d}[task["group"]](task, rng_for(task))
