"""E02. Устойчивость калибровки AR-sieve: малые уровни, неверная модель ошибки, длина референсной выборки,
Page-Hinkley в двух вариантах, парк с неверной моделью ошибки, мощность на тяжёлых хвостах.

Период H = 720 ч, референсная выборка n = 2000 ч, B = 4000 бутстреп-траекторий, если не указано иное.
"""

import hashlib
import json

import numpy as np

from fleetcal.calib import calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import CUSUM, DETECTORS, PH_RUN, SLIDEMEAN, WINMEAN, DetectorSpec, first_cross, path_max
from fleetcal.sim import ar1, misspecified

BASE_SEED = 20261112
H, N_REF, B = 720, 2000, 4000
SPECS = (*DETECTORS, DetectorSpec(CUSUM, 0.1), DetectorSpec(PH_RUN, 0.1))
DET_NAMES = [d.name for d in SPECS]
K_LEVELS = (0.05, 0.005, 0.0005)
FLEET_SPECS = (DetectorSpec(CUSUM, 0.25), DetectorSpec(WINMEAN, 168))
POWER_SPECS = (
    DetectorSpec(CUSUM, 0.25),
    DetectorSpec(CUSUM, 0.5),
    DetectorSpec(SLIDEMEAN, 168),
    DetectorSpec(WINMEAN, 168),
)


def cfg_id(cfg: dict) -> str:
    return "_".join(f"{k}{'-'.join(v) if isinstance(v, list) else v}" for k, v in sorted(cfg.items()))


def task_rng(exp: str, cfg: dict, chunk: int) -> np.random.Generator:
    h = hashlib.sha256((exp + json.dumps(cfg, sort_keys=True)).encode()).digest()
    return np.random.default_rng(np.random.SeedSequence([BASE_SEED, int.from_bytes(h[:4], "little"), chunk]))


def standardize(ref, mon):
    return (mon - ref.mean()) / ref.std()


def series(rng, cfg, length):
    if cfg.get("dgp", "ar1") == "ar1":
        return ar1(rng, 1, length, cfg["phi"], cfg.get("noise", "gauss"))[0]
    return misspecified(rng, length, cfg["dgp"], cfg.get("phi", 0.6))


def run_level(cfg, reps, rng):
    """Нулевые данные: p-значения по схемам калибровки."""
    n = cfg.get("n", N_REF)
    schemes = cfg["schemes"]
    p = np.empty((reps, len(schemes), len(SPECS)), np.float32)
    for i in range(reps):
        x = series(rng, cfg, n + H)
        ref = x[:n]
        obs = path_max(standardize(ref, x[n:]), SPECS)
        for s, scheme in enumerate(schemes):
            p[i, s] = pvalues_from_max(calibrate(ref, scheme, H, B, int(rng.integers(1 << 31)), specs=SPECS), obs)
    return {"p": p, "schemes": np.array(schemes)}


def run_ph(cfg, reps, rng):
    """Page-Hinkley как в river (running mean) против варианта с фиксированной референсной выборкой (= CUSUM).

    shift = const: сдвиг на delta со всего периода; shift = mid: с момента tau в середине периода.
    Калибровка с допуском tol и без него.
    """
    p = np.empty((reps, 2, len(SPECS)), np.float32)
    for i in range(reps):
        x = ar1(rng, 1, N_REF + H, 0.6)[0]
        if cfg["shift"] == "const":
            x[N_REF:] += cfg["delta"]
        elif cfg["shift"] == "mid":
            x[N_REF + int(rng.integers(72, 361)) :] += cfg["delta"]
        ref = x[:N_REF]
        obs = path_max(standardize(ref, x[N_REF:]), SPECS)
        seed = int(rng.integers(1 << 31))
        p[i, 0] = pvalues_from_max(calibrate(ref, "sieve", H, B, seed, tol=cfg["tol"], specs=SPECS), obs)
        p[i, 1] = pvalues_from_max(calibrate(ref, "sieve", H, B, seed, tol=0.0, specs=SPECS), obs)
    return {"p": p}


def run_fleet(cfg, reps, rng):
    """Парк из 100 моделей с ошибкой |AR| и общим фактором; калибровка sieve; исходная ошибка и минус медиана."""
    k, b_fleet = 100, 3000
    p = np.empty((reps, 2, k, len(FLEET_SPECS)), np.float32)
    for r in range(reps):
        f = ar1(rng, 1, N_REF + H, 0.9)[0]
        e = np.stack([misspecified(rng, N_REF + H, "abs") for _ in range(k)])
        x = np.sqrt(cfg["rho"]) * f + np.sqrt(1 - cfg["rho"]) * e
        for v, xv in enumerate((x, x - np.median(x, axis=0, keepdims=True))):
            for j in range(k):
                ref = xv[j, :N_REF]
                obs = path_max(standardize(ref, xv[j, N_REF:]), FLEET_SPECS)
                boot = calibrate(ref, "sieve", H, b_fleet, int(rng.integers(1 << 31)), specs=FLEET_SPECS)
                p[r, v, j] = pvalues_from_max(boot, obs)
    return {"p": p}


def run_power(cfg, reps, rng):
    """Обнаружение на шуме t3 при равном уровне: калибровка sieve_t, B = 10 000."""
    hits = np.empty((reps, len(K_LEVELS), len(POWER_SPECS)), np.int16)
    taus = np.empty(reps, np.int16)
    for i in range(reps):
        x = ar1(rng, 1, N_REF + H, 0.6, "t3")[0]
        tau = int(rng.integers(72, 361))
        x[N_REF + tau :] += cfg["delta"]
        taus[i] = tau
        ref = x[:N_REF]
        thr = thresholds(calibrate(ref, "sieve_t", H, 10_000, int(rng.integers(1 << 31)), specs=POWER_SPECS), K_LEVELS)
        z = standardize(ref, x[N_REF:])
        for lv in range(len(K_LEVELS)):
            hits[i, lv] = first_cross(z, thr[lv], POWER_SPECS)
    return {"hits": hits, "tau": taus}


RUNNERS = {"level": run_level, "ph": run_ph, "fleet": run_fleet, "power": run_power}


def build_tasks() -> list[dict]:
    plan = []

    def add(exp, cfg, total, chunk, first):
        plan.append((exp, cfg, total, chunk, first))

    # малые уровни
    add("level", {"block": "lvl", "phi": 0.6, "noise": "t3", "schemes": ["sieve", "sieve_t"]}, 8000, 100, 10)
    for phi in (0.3, 0.6, 0.9):
        add("level", {"block": "lvl", "phi": phi, "noise": "gauss", "schemes": ["sieve"]}, 20_000, 500, 6)
    # неверная модель ошибки
    for dgp in ("abs", "arma", "slow", "garch", "outlier"):
        add("level", {"block": "mis", "dgp": dgp, "schemes": ["sieve", "sieve_t"]}, 3000, 100, 10)
    # длина референсной выборки
    for n in (500, 1000, 4000):
        add("level", {"block": "len", "phi": 0.6, "noise": "t3", "n": n, "schemes": ["sieve_t"]}, 1500, 100, 6)
        add("level", {"block": "len", "phi": 0.6, "noise": "gauss", "n": n, "schemes": ["sieve"]}, 5000, 500, 2)
    # Page-Hinkley
    add("ph", {"shift": "none", "delta": 0.0, "tol": 0.25}, 2000, 250, 2)
    for d in (0.25, 0.5, 1.0):
        add("ph", {"shift": "const", "delta": d, "tol": 0.25}, 2000, 250, 2)
    for d in (0.5, 1.0):
        add("ph", {"shift": "mid", "delta": d, "tol": 0.25}, 2000, 250, 2)
    # парк
    for rho in (0.0, 0.3, 0.6):
        add("fleet", {"rho": rho}, 100, 4, 6)
    # мощность на тяжёлых хвостах
    for d in (0.5, 1.0):
        add("power", {"delta": d}, 500, 25, 6)

    order = {"level": 0, "ph": 1, "power": 2, "fleet": 3}
    tasks = []
    for exp, cfg, total, chunk, first in plan:
        for c in range((total + chunk - 1) // chunk):
            reps = min(chunk, total - c * chunk)
            tasks.append(
                {"exp": exp, "cfg": cfg, "id": cfg_id(cfg), "chunk": c, "reps": reps, "tier": 0 if c < first else 1}
            )
    tasks.sort(key=lambda t: (t["tier"], t["chunk"] if t["tier"] else 0, order[t["exp"]]))
    return tasks


def run_task(task: dict) -> dict:
    out = RUNNERS[task["exp"]](task["cfg"], task["reps"], task_rng(task["exp"], task["cfg"], task["chunk"]))
    out["det_names"] = np.array(DET_NAMES)
    return out
