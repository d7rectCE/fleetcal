"""E01P only: two fitted calibrators, one deterministic p margin; no full launch on import."""

import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "NUMBA_NUM_THREADS",
):
    os.environ[variable] = "1"
_cache_path = str(HERE / "preflight" / "nc")
os.environ["NUMBA_CACHE_DIR"] = ("\\\\?\\" + _cache_path) if os.name == "nt" else _cache_path
sys.path[:0] = [str(ROOT), str(ROOT / "experiments" / "mechanism_queue")]

import numba as nb
import numpy as np
from mechanism_engine import _model_boot, stable
from scipy import signal, stats

from fleetcal.calib import _boot_sieve_t, ar_fit, pvalues_from_max, thresholds
from fleetcal.detectors import CUSUM, WINMEAN, DetectorSpec, first_cross, path_max, spec_arrays
from fleetcal.sim import ar1

nb.set_num_threads(1)
BASE_SEED = 2026111601
N, H, B = 2000, 720, 4000
LEVELS = (0.05, 0.005)
SPECS = (DetectorSpec(CUSUM, 0.25), DetectorSpec(WINMEAN, 168))
VARIANTS = ("direct_abs_t", "latent_t_then_abs", "latent_margin2")
FIT_FIELDS = ("ref_mean", "ref_sd", "order", "raw_radius", "repair", "df_used", "innovation_scale", "df_raw")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def tasks():
    result = []
    for dgp in ("ar1_t3", "arma11_t3"):
        for scale in (1.0, 1.25, 1.5):
            cfg = {
                "dgp": dgp,
                "scale": scale,
                "kind": "null" if scale == 1 else "power",
                "n": N,
                "h": H,
                "b": B,
                "phi": 0.6,
                "theta": 0.0 if dgp == "ar1_t3" else 0.4,
                "burn": 300 if dgp == "ar1_t3" else 3000,
                "tau": H if scale == 1 else 72,
                "tol": 0.0,
            }
            cid = hashlib.sha256(("P" + canonical(cfg)).encode()).hexdigest()[:16]
            for cohort in (0, 1):
                for chunk in range(500 if scale == 1 else 50):
                    result.append(
                        {
                            "group": "P",
                            "cfg": cfg,
                            "cid": cid,
                            "cohort": cohort,
                            "chunk": chunk,
                            "reps": 10,
                            "purpose": "evaluation",
                        }
                    )
    return sorted(result, key=lambda t: (t["chunk"], t["cohort"], t["cid"]))


def seed_material(task, rep):
    identity = {k: task[k] for k in ("group", "cfg", "cohort", "chunk", "purpose")}
    token = hashlib.sha256(canonical({"identity": identity, "rep": rep, "base": BASE_SEED}).encode()).digest()
    return np.frombuffer(token, dtype="<u4").astype(np.uint32)


def bootstrap_seed(task, rep):
    # Distinct domain from observation RNG. Guard all evaluation scalar seeds before preparation.
    token = hashlib.sha256(seed_material(task, rep).tobytes() + b"bootstrap").digest()
    return int.from_bytes(token[:8], "little") % (2**31 - 1)


def validate_seed_plan(plan):
    keys, materials, boot_seeds = set(), set(), set()
    cids = {}
    for task in plan:
        key = (task["cid"], task["cohort"], task["chunk"])
        if key in keys or (task["cid"] in cids and cids[task["cid"]] != task["cfg"]):
            raise ValueError("Task/config ID collision")
        keys.add(key)
        cids[task["cid"]] = task["cfg"]
        for rep in range(task["reps"]):
            material, seed = seed_material(task, rep).tobytes(), bootstrap_seed(task, rep)
            if material in materials or seed in boot_seeds:
                raise ValueError("Seed collision in frozen plan")
            materials.add(material)
            boot_seeds.add(seed)
    return {
        "tasks": len(keys),
        "seed_configurations": len({(t["cid"], t["cohort"]) for t in plan}),
        "repeats": len(materials),
        "unique_bootstrap_seeds": len(boot_seeds),
    }


def arma_from_innovations(eps, phi=0.6, theta=0.4):
    variance = (1 + theta * theta + 2 * phi * theta) / (1 - phi * phi)
    return signal.lfilter([1.0, theta], [1.0, -phi], eps) / math.sqrt(variance)


def generate_signed(cfg, rng):
    length = cfg["n"] + cfg["h"]
    if cfg["dgp"] == "ar1_t3":
        return ar1(rng, 1, length, cfg["phi"], "t3", burn=cfg["burn"])[0]
    if cfg["dgp"] != "arma11_t3":
        raise ValueError(cfg["dgp"])
    eps = rng.standard_t(3, length + cfg["burn"]) / math.sqrt(3)
    return arma_from_innovations(eps, cfg["phi"], cfg["theta"])[cfg["burn"] :]


def observed_pair(signed, cfg):
    ref_signed = np.array(signed[: cfg["n"]], copy=True)
    mon_signed = np.array(signed[cfg["n"] :], copy=True)
    mon_signed[cfg["tau"] :] *= cfg["scale"]
    ref, mon = np.abs(ref_signed), np.abs(mon_signed)
    sd = ref.std()
    if not np.isfinite(sd) or sd <= 0:
        raise ValueError("Invalid observed reference sd")
    return ref_signed, ref, (mon - ref.mean()) / sd


def fit(ref, repair):
    # Transparent E01F fit_model/calibrate decomposition: same ar_fit/t.fit calls, no duplicate fit.
    coefs, residual = ar_fit(ref)
    radius = float(np.max(np.abs(np.roots(np.r_[1.0, -coefs])))) if len(coefs) else 0.0
    repaired = 0
    if repair:
        coefs, radius, repaired = stable(coefs)
    raw_df, _, scale = stats.t.fit(residual, floc=0.0)
    df = float(np.clip(raw_df, 2.1, 200))
    diagnostics = np.array([ref.mean(), ref.std(), len(coefs), radius, repaired, df, scale, raw_df])
    if not np.isfinite(diagnostics).all() or scale <= 0:
        raise ValueError("Invalid fitted model")
    return coefs, df, float(scale), diagnostics


def calibrator(ref, cfg, seed, latent):
    coefs, df, scale, diag = fit(ref, repair=latent)
    kinds, params = spec_arrays(SPECS)
    if latent:
        out = _model_boot(
            coefs, df, scale, float(ref.mean()), cfg["n"], cfg["h"], cfg["b"], seed, True, 0.0, 200, kinds, params
        )
    else:
        out = np.empty((cfg["b"], len(SPECS)))
        _boot_sieve_t(coefs, df, scale, cfg["n"], cfg["h"], cfg["b"], 0.0, 200, kinds, params, seed, out)
    if not np.isfinite(out).all():
        raise ValueError("Nonfinite bootstrap maxima")
    return out, diag


def score_arms(z, direct, latent):
    maximum = path_max(z, SPECS)
    bases = np.stack([pvalues_from_max(x, maximum) for x in (direct, latent)])
    p = np.concatenate([bases, np.minimum(1, 2 * bases[1:2])])
    cutoffs = np.stack(
        [thresholds(direct, LEVELS), thresholds(latent, LEVELS), thresholds(latent, [q / 2 for q in LEVELS])]
    )
    hits = np.array([[first_cross(z, th, SPECS) for th in arm] for arm in cutoffs], dtype=np.int16)
    if not np.array_equal(hits < len(z), p[:, None, :] <= np.asarray(LEVELS)[None, :, None]):
        raise ValueError("First crossing / p disagreement")
    counts = np.stack([np.sum(x >= maximum[None, :], axis=0) for x in (direct, latent)])
    limits = np.stack([np.stack([x.min(axis=0), x.max(axis=0)]) for x in (direct, latent)])
    return p, maximum, cutoffs, hits, counts, limits


def run_task(task):
    cfg, reps = task["cfg"], task["reps"]
    records = []
    for rep in range(reps):
        material = seed_material(task, rep)
        rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, *map(int, material)]))
        seed = bootstrap_seed(task, rep)
        begun = time.perf_counter()
        signed = generate_signed(cfg, rng)
        ref_signed, ref_abs, z = observed_pair(signed, cfg)
        start = time.perf_counter()
        direct, diag_direct = calibrator(ref_abs, cfg, seed, latent=False)
        middle = time.perf_counter()
        latent, diag_latent = calibrator(ref_signed, cfg, seed, latent=True)
        finish = time.perf_counter()
        p, mx, cutoffs, hits, counts, limits = score_arms(z, direct, latent)
        records.append(
            {
                "p": p,
                "observed_max": mx,
                "thresholds": cutoffs,
                "hits": hits,
                "exceedance_counts": counts,
                "bootstrap_limits": limits,
                "fit_diagnostics": np.stack([diag_direct, diag_latent]),
                "seed_words": material,
                "bootstrap_seed": seed,
                "scheme_seconds": np.array([middle - start, finish - middle]),
                "repeat_seconds": time.perf_counter() - begun,
                "tau": cfg["tau"],
            }
        )
    out = {key: np.array([r[key] for r in records]) for key in records[0]}
    out.update(
        variants=np.array(VARIANTS),
        det_names=np.array([s.name for s in SPECS]),
        fit_fields=np.array(FIT_FIELDS),
        levels=np.array(LEVELS),
    )
    return out
