"""Prespecified mechanism diagnostics E01E/F/G/H. Does not alter fleetcal or earlier runs."""

import hashlib
import json
import math

import numba as nb
import numpy as np
from scipy import stats

from fleetcal.calib import ar_fit, calibrate, pvalues_from_max
from fleetcal.detectors import CUSUM, WINMEAN, DetectorSpec, _path_max_row, path_max, spec_arrays
from fleetcal.sim import ar1

SEED = 2026111401
H = 720
SPECS = (DetectorSpec(CUSUM, 0.25), DetectorSpec(WINMEAN, 168))
LEVELS = (0.05, 0.005, 0.0005)
FOLDERS = {
    "E": "E01E-ar-estimation",
    "F": "E01F-latent-absolute",
    "G": "E01G-double-bootstrap",
    "H": "E01H-oracle-tolerance",
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def tasks():
    out = []

    def add(group, cfg, reps, chunk):
        cfg = dict(h=H, seed=SEED, **cfg)
        cid = hashlib.sha256((group + canonical(cfg)).encode()).hexdigest()[:16]
        for i in range((reps + chunk - 1) // chunk):
            out.append({"group": group, "cfg": cfg, "cid": cid, "chunk": i, "reps": min(chunk, reps - i * chunk)})

    for n in (2000, 8000):
        add("E", {"n": n, "b": 4000, "kind": "null", "noise": "gauss"}, 10000, 25)
    for noise in ("gauss", "t3"):
        add("F", {"n": 2000, "b": 4000, "kind": "null", "noise": noise, "scale_change": 1.0}, 10000, 25)
        for scale in (1.25, 1.5):
            add("F", {"n": 2000, "b": 4000, "kind": "power", "noise": noise, "scale_change": scale}, 1000, 10)
    add("G", {"n": 2000, "b": 1999, "outer": 999, "kind": "null", "noise": "gauss", "delta": 0.0}, 4000, 1)
    add("G", {"n": 2000, "b": 1999, "outer": 999, "kind": "power", "noise": "gauss", "delta": 0.5}, 1000, 1)
    for noise in ("gauss", "t3"):
        for delta in (0.0, 0.25, 0.5, 1.0):
            add(
                "H",
                {"n": 2000, "b": 4000, "kind": "tolerance", "noise": noise, "delta": delta, "tol": 0.25},
                4000 if delta <= 0.25 else 1000,
                10,
            )
    # Every group gets work from the start; nested tasks are interleaved with cheaper ones.
    return sorted(out, key=lambda t: (t["chunk"], t["group"], t["cid"]))


def rng_for(task):
    token = hashlib.sha256((task["group"] + canonical(task["cfg"])).encode()).digest()
    return np.random.default_rng(np.random.SeedSequence([SEED, int.from_bytes(token[:4], "little"), task["chunk"]]))


def standardized(ref, mon):
    return (mon - ref.mean()) / ref.std()


def stable(coefs):
    """Radially shrink roots only if radius >= .999; record every repair."""
    coefs = np.asarray(coefs, dtype=float)
    radius = float(np.max(np.abs(np.roots(np.r_[1.0, -coefs])))) if len(coefs) else 0.0
    repaired = radius >= 0.999
    if repaired:
        coefs = coefs * (0.999 / radius) ** np.arange(1, len(coefs) + 1)
    return coefs, radius, int(repaired)


def fit_model(ref):
    raw, residual = ar_fit(ref)
    coefs, radius, repaired = stable(raw)
    df, _, scale = stats.t.fit(residual, floc=0.0)
    return coefs, float(np.clip(df, 2.1, 200)), float(scale), float(np.sqrt(np.mean(residual**2))), radius, repaired


@nb.njit(cache=True)
def _model_boot(coefs, df, scale, mean, n, h, b, seed, absolute, tol, burn, kinds, params):
    np.random.seed(seed)
    order = len(coefs)
    history = np.zeros(max(order, 1))
    mon = np.empty(h)
    out = np.empty((b, len(kinds)))
    for rep in range(b):
        history[:] = 0.0
        total, squares = 0.0, 0.0
        for t in range(burn + n + h):
            value = scale * (np.random.normal() if df == 0 else np.random.standard_t(df))
            for j in range(order):
                value += coefs[j] * history[j]
            for j in range(order - 1, 0, -1):
                history[j] = history[j - 1]
            if order:
                history[0] = value
            transformed = abs(value + mean) if absolute else value + mean
            if burn <= t < burn + n:
                total += transformed
                squares += transformed * transformed
            elif t >= burn + n:
                mon[t - burn - n] = transformed
        mu = total / n
        sd = math.sqrt(max(squares / n - mu * mu, 1e-12))
        for t in range(h):
            mon[t] = (mon[t] - mu) / sd + tol
        _path_max_row(mon, kinds, params, out[rep])
    return out


def boot(coefs, df, scale, mean, n, b, seed, absolute=False, tol=0.0, burn=200):
    kinds, params = spec_arrays(SPECS)
    return _model_boot(
        np.asarray(coefs, float),
        float(df),
        float(scale),
        float(mean),
        n,
        H,
        b,
        int(seed),
        absolute,
        tol,
        burn,
        kinds,
        params,
    )


def oracle(noise, n, b, seed, absolute=False, tol=0.0):
    # Exactly the same finite-burn DGP as fleetcal.sim.ar1, including t3 innovations.
    df = 0.0 if noise == "gauss" else 3.0
    scale = 0.8 if df == 0 else 0.8 / math.sqrt(3)
    return boot([0.6], df, scale, 0.0, n, b, seed, absolute, tol, burn=300)


@nb.njit(cache=True)
def fit_phi(ref):
    mu = np.mean(ref)
    numerator, denominator = 0.0, 0.0
    for i in range(1, len(ref)):
        numerator += (ref[i] - mu) * (ref[i - 1] - mu)
        denominator += (ref[i - 1] - mu) ** 2
    raw = numerator / max(denominator, 1e-12)
    return min(0.995, max(-0.995, raw)), raw


def run_e(task, rng):
    c, r = task["cfg"], task["reps"]
    p = np.empty((r, 4, 2))
    estimates = np.empty((r, 6))
    for i in range(r):
        x = ar1(rng, 1, c["n"] + H, 0.6)[0]
        ref = x[: c["n"]]
        observed = path_max(standardized(ref, x[c["n"] :]), SPECS)
        coefs, df, scale, sigma, radius, repaired = fit_model(ref)
        phi, raw_phi = fit_phi(ref)
        seed = int(rng.integers(1, 2**31 - 1))
        arrays = (
            oracle("gauss", c["n"], c["b"], seed),
            boot([phi], 0, math.sqrt(1 - phi**2), 0, c["n"], c["b"], seed),
            boot(coefs, 0, sigma, 0, c["n"], c["b"], seed),
            boot(coefs, df, scale, 0, c["n"], c["b"], seed),
        )
        for j, array in enumerate(arrays):
            p[i, j] = pvalues_from_max(array, observed)
        estimates[i] = [raw_phi, len(coefs), radius, repaired, df, int(phi != raw_phi)]
    return {"p": p, "estimates": estimates, "variants": np.array(["oracle", "ar1_gauss", "arp_gauss", "arp_t"])}


def run_f(task, rng):
    c, r = task["cfg"], task["reps"]
    p = np.empty((r, 3, 2))
    estimates = np.empty((r, 6))
    for i in range(r):
        x = ar1(rng, 1, c["n"] + H, 0.6, c["noise"])[0]
        ref_signed = x[: c["n"]]
        ref = np.abs(ref_signed)
        # Changes are around the fixed physical zero before abs, not a sample mean.
        mon = np.abs(x[c["n"] :] * c["scale_change"])
        observed = path_max(standardized(ref, mon), SPECS)
        coefs, df, scale, _, radius, repaired = fit_model(ref_signed)
        seed = int(rng.integers(1, 2**31 - 1))
        arrays = (
            calibrate(ref, "sieve_t", H, c["b"], seed, specs=SPECS),
            boot(coefs, df, scale, ref_signed.mean(), c["n"], c["b"], seed, absolute=True),
            oracle(c["noise"], c["n"], c["b"], seed, absolute=True),
        )
        for j, array in enumerate(arrays):
            p[i, j] = pvalues_from_max(array, observed)
        estimates[i] = [ref_signed.mean(), len(coefs), radius, repaired, df, scale]
    return {"p": p, "estimates": estimates, "variants": np.array(["direct_abs_t", "latent_t_then_abs", "oracle_abs"])}


@nb.njit(cache=True)
def _normal_path(phi, n, h):
    # Exact stationary Gaussian initial state; separate from the finite-burn E/F/H DGP.
    x = np.empty(n + h)
    previous = np.random.normal()
    sigma = math.sqrt(1 - phi * phi)
    for i in range(n + h):
        previous = phi * previous + sigma * np.random.normal()
        x[i] = previous
    return x


@nb.njit(cache=True)
def _normal_scores(phi, n, h, kinds, params):
    previous = np.random.normal()
    sigma = math.sqrt(1 - phi * phi)
    total, squares = 0.0, 0.0
    mon = np.empty(h)
    for t in range(n + h):
        previous = phi * previous + sigma * np.random.normal()
        if t < n:
            total += previous
            squares += previous * previous
        else:
            mon[t - n] = previous
    mu = total / n
    sd = math.sqrt(max(squares / n - mu * mu, 1e-12))
    for t in range(h):
        mon[t] = (mon[t] - mu) / sd
    scores = np.empty(len(kinds))
    _path_max_row(mon, kinds, params, scores)
    return scores


@nb.njit(cache=True)
def _inner_p(phi, n, h, b, observed, kinds, params):
    count = np.ones(len(kinds))
    for _ in range(b):
        generated = _normal_scores(phi, n, h, kinds, params)
        for d in range(len(kinds)):
            count[d] += generated[d] >= observed[d]
    return count / (b + 1)


@nb.njit(cache=True)
def double_one(n, h, inner, outer, delta, seed, kinds, params):
    np.random.seed(seed)
    x = _normal_path(0.6, n, h)
    ref = x[:n]
    phi, raw_phi = fit_phi(ref)
    z = (x[n:] + delta - np.mean(ref)) / np.std(ref)
    observed = np.empty(len(kinds))
    _path_max_row(z, kinds, params, observed)
    original = _inner_p(phi, n, h, inner, observed, kinds, params)
    counts, ties = np.ones(len(kinds)), np.zeros(len(kinds))
    clipped = int(phi != raw_phi)
    for _ in range(outer):
        sample = _normal_path(phi, n, h)
        ref_star = sample[:n]
        phi_star, raw_star = fit_phi(ref_star)
        clipped += int(phi_star != raw_star)
        z_star = (sample[n:] - np.mean(ref_star)) / np.std(ref_star)
        obs_star = np.empty(len(kinds))
        _path_max_row(z_star, kinds, params, obs_star)
        p_star = _inner_p(phi_star, n, h, inner, obs_star, kinds, params)
        for d in range(len(kinds)):
            counts[d] += p_star[d] <= original[d]
            ties[d] += p_star[d] == original[d]
    return original, counts / (outer + 1), ties, raw_phi, clipped


def run_g(task, rng):
    c, r = task["cfg"], task["reps"]
    p, ties = np.empty((r, 2, 2)), np.empty((r, 2))
    estimates = np.empty((r, 2))
    kinds, params = spec_arrays(SPECS)
    for i in range(r):
        base, adjusted, equal, phi, clipped = double_one(
            c["n"], H, c["b"], c["outer"], c["delta"], int(rng.integers(1, 2**31 - 1)), kinds, params
        )
        p[i, 0], p[i, 1], ties[i], estimates[i] = base, adjusted, equal, (phi, clipped)
    return {
        "p": p,
        "ties": ties,
        "estimates": estimates,
        "variants": np.array(["base_same_inner", "double_conservative"]),
    }


def run_h(task, rng):
    c, r = task["cfg"], task["reps"]
    p = np.empty((r, 4, 2))
    for i in range(r):
        x = ar1(rng, 1, c["n"] + H, 0.6, c["noise"])[0]
        ref, mon = x[: c["n"]], x[c["n"] :].copy()
        mon += c["delta"] * ref.std()
        observed = path_max(standardized(ref, mon), SPECS)
        seed = int(rng.integers(1, 2**31 - 1))
        arrays = (
            calibrate(ref, "sieve_t", H, c["b"], seed, specs=SPECS),
            calibrate(ref, "sieve_t", H, c["b"], seed, specs=SPECS, tol=c["tol"]),
            oracle(c["noise"], c["n"], c["b"], seed),
            oracle(c["noise"], c["n"], c["b"], seed, tol=c["tol"]),
        )
        for j, array in enumerate(arrays):
            p[i, j] = pvalues_from_max(array, observed)
    return {"p": p, "variants": np.array(["fitted_zero", "fitted_tol", "oracle_zero", "oracle_tol"])}


def run_task(task):
    result = {"E": run_e, "F": run_f, "G": run_g, "H": run_h}[task["group"]](task, rng_for(task))
    result["det_names"] = np.array([s.name for s in SPECS])
    return result
