"""Эксперименты проверки осуществимости методики. Каждая задача = часть повторов одной конфигурации.

Период мониторинга H = 720 (30 суток почасовых ошибок), опора n = 2000, уровень на парк alpha = 0.05.
Сдвиги и допуск заданы в стандартных отклонениях ошибки.
"""

import functools
import hashlib
import json

import numpy as np
from fleetcal.calib import ar_fit, ar_whiten, calibrate, pvalues_from_max, thresholds
from fleetcal.detectors import (
    CUSUM,
    DETECTORS,
    WINMEAN,
    DetectorSpec,
    first_cross,
    path_max,
)
from fleetcal.sim import ar1, ar1_switch, fleet, seasonal

BASE_SEED = 20261110
H = 720
N_REF = 2000
B = 4000
LEVELS = (
    0.05,
    0.01,
    0.005,
    0.0005,
)  # уровень на модель при K = 1, 5, 10, 100 и alpha = 0.05
K_LEVELS = (0.05, 0.005, 0.0005)  # K = 1, 10, 100
DET_NAMES = [d.name for d in DETECTORS]
FLEET_SPECS = (DetectorSpec(CUSUM, 0.25), DetectorSpec(WINMEAN, 168))


def cfg_id(cfg: dict) -> str:
    text = "_".join(f"{k}{v}" for k, v in sorted(cfg.items()) if k != "schemes")
    if "schemes" in cfg:
        text += "_" + "-".join(cfg["schemes"])
    return text.replace(" ", "")


def task_seed(exp: str, cfg: dict, chunk: int) -> np.random.Generator:
    h = hashlib.sha256((exp + json.dumps(cfg, sort_keys=True)).encode()).digest()
    return np.random.default_rng(
        np.random.SeedSequence([BASE_SEED, int.from_bytes(h[:4], "little"), chunk])
    )


def standardize(ref: np.ndarray, mon: np.ndarray) -> np.ndarray:
    return (mon - ref.mean()) / ref.std()


@functools.lru_cache(maxsize=1)
def oracle_thresholds() -> np.ndarray:
    """Пороги при независимых гауссовских данных с известными средним и дисперсией (штатный расчёт).

    Уровни: 0.05, 0.005, 0.0005 за период H. Возвращает (3, D).
    """
    rng = np.random.default_rng(BASE_SEED)
    maxima = [path_max(rng.standard_normal((10_000, H))) for _ in range(20)]
    allmax = np.concatenate(maxima)
    return thresholds(allmax, K_LEVELS)


# ---------- Гипотеза 1: штатные пороги на автокоррелированной ошибке ----------


def run_e1(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    import river.drift as rd
    from river.drift.binary import DDM

    thr = oracle_thresholds()
    x = ar1(rng, reps, N_REF + H, cfg["phi"], cfg["noise"])
    alarms = np.zeros((reps, len(K_LEVELS), len(DETECTORS)), bool)
    river_names = ["adwin", "pagehinkley", "ddm_bin90", "kswin"]
    counts = np.full((reps, len(river_names)), -1, np.int16)
    for i in range(reps):
        ref = x[i, :N_REF]
        z_all = (x[i] - ref.mean()) / ref.std()
        mx = path_max(z_all[N_REF:])
        alarms[i] = mx[None, :] > thr
        q90 = np.quantile(ref, 0.9)
        dets = [rd.ADWIN(), rd.PageHinkley(), DDM()]
        if i < cfg.get("kswin_streams", 40):
            dets.append(rd.KSWIN(seed=int(rng.integers(1 << 30))))
        for j, det in enumerate(dets):
            vals = (x[i] > q90).astype(float) if j == 2 else z_all
            c = 0
            for t, v in enumerate(vals):
                det.update(v)
                if t >= N_REF and det.drift_detected:
                    c += 1
            counts[i, j] = c
    return {
        "alarms": alarms,
        "river_counts": counts,
        "river_names": np.array(river_names),
    }


# ---------- Гипотеза 2: уровень калибровки ----------


def run_e2(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    schemes = cfg["schemes"]
    n = cfg.get("n", N_REF)
    p = np.empty((reps, len(schemes), len(DETECTORS)), np.float32)
    for i in range(reps):
        x = ar1(rng, 1, n + H, cfg["phi"], cfg.get("noise", "gauss"))[0]
        ref = x[:n]
        obs = path_max(standardize(ref, x[n:]))
        for s, scheme in enumerate(schemes):
            boot = calibrate(
                ref,
                scheme,
                H,
                B,
                int(rng.integers(1 << 31)),
                ell_mult=cfg.get("ell_mult", 1.0),
            )
            p[i, s] = pvalues_from_max(boot, obs)
    return {"p": p, "schemes": np.array(schemes)}


# ---------- Гипотеза 3: задержка при равном уровне ----------


def run_e3(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    b_big = 10_000
    scheme = cfg.get("scheme", "mbb")
    methods = [f"raw_{scheme}", "white_iid", "white_theory"]
    hits = np.empty((reps, len(methods), len(K_LEVELS), len(DETECTORS)), np.int16)
    taus = np.empty(reps, np.int16)
    thr_theory = oracle_thresholds()
    for i in range(reps):
        x = ar1(rng, 1, N_REF + H, cfg["phi"])[0]
        tau = int(rng.integers(72, 361))
        x[N_REF + tau :] += cfg["delta"]
        taus[i] = tau
        ref, mon = x[:N_REF], x[N_REF:]
        thr = thresholds(
            calibrate(ref, scheme, H, b_big, int(rng.integers(1 << 31))), K_LEVELS
        )
        z = standardize(ref, mon)
        for lv in range(len(K_LEVELS)):
            hits[i, 0, lv] = first_cross(z, thr[lv])
        coefs, _ = ar_fit(ref)
        p = len(coefs)
        mu = ref.mean()
        w_ref = ar_whiten(ref[p:], coefs, ref[:p], mu)
        w_mon = ar_whiten(mon, coefs, ref, mu)
        zw = standardize(w_ref, w_mon)
        thr_w = (
            thresholds(
                calibrate(w_ref, "iid", H, b_big, int(rng.integers(1 << 31))), K_LEVELS
            )
            if scheme == "mbb"
            else np.full((len(K_LEVELS), len(DETECTORS)), np.inf)
        )
        for lv in range(len(K_LEVELS)):
            hits[i, 1, lv] = first_cross(zw, thr_w[lv])
            hits[i, 2, lv] = first_cross(zw, thr_theory[lv])
    return {"hits": hits, "tau": taus, "methods": np.array(methods)}


# ---------- Гипотеза 4: допуск ----------


def run_e4(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    import river.drift as rd

    tol = cfg["tol"]
    scheme = cfg.get("scheme", "mbb")
    p = np.empty((reps, 2, len(DETECTORS)), np.float32)
    simple = np.zeros((reps, 2), bool)
    river_alarm = np.zeros((reps, 2), bool)
    i24 = DET_NAMES.index("slidemean_24")
    i168 = DET_NAMES.index("slidemean_168")
    for i in range(reps):
        x = ar1(rng, 1, N_REF + H, cfg["phi"])[0]
        x[N_REF:] += cfg["delta"]
        ref = x[:N_REF]
        obs = path_max(standardize(ref, x[N_REF:]))
        seed = int(rng.integers(1 << 31))
        p[i, 0] = pvalues_from_max(calibrate(ref, scheme, H, B, seed, tol=tol), obs)
        p[i, 1] = pvalues_from_max(calibrate(ref, scheme, H, B, seed, tol=0.0), obs)
        simple[i] = [obs[i24] > tol, obs[i168] > tol]
        if i < cfg.get("river_streams", 500):
            z_all = (x - ref.mean()) / ref.std()
            for j, det in enumerate([rd.ADWIN(), rd.PageHinkley()]):
                for t, v in enumerate(z_all):
                    det.update(v)
                    if t >= N_REF and det.drift_detected:
                        river_alarm[i, j] = True
                        break
    return {"p": p, "simple": simple, "river": river_alarm}


# ---------- Парк: общий фактор, вычитание медианы по парку ----------


def run_e5(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    k = 100
    b_fleet = 3000
    p = np.empty((reps, 2, k, len(FLEET_SPECS)), np.float32)
    changed = np.zeros((reps, k), bool)
    for r in range(reps):
        x = fleet(rng, k, N_REF + H, 0.6, cfg["rho"])
        n_ch = round(cfg["pi"] * k)
        changed[r, :n_ch] = True
        for j in range(n_ch):
            x[j, N_REF + int(rng.integers(72, 361)) :] += 0.5
        if cfg["shock"]:
            ts = N_REF + int(rng.integers(72, 601))
            x[:, ts : ts + 48] += 1.0
        variants = [x, x - np.median(x, axis=0, keepdims=True)]
        for v, xv in enumerate(variants):
            for j in range(k):
                ref = xv[j, :N_REF]
                obs = path_max(standardize(ref, xv[j, N_REF:]), FLEET_SPECS)
                boot = calibrate(
                    ref,
                    cfg.get("scheme", "mbb"),
                    H,
                    b_fleet,
                    int(rng.integers(1 << 31)),
                    specs=FLEET_SPECS,
                )
                p[r, v, j] = pvalues_from_max(boot, obs)
    return {"p": p, "changed": changed}


# ---------- Сезонность и разложение ряда ----------


def run_e6(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    from statsmodels.tsa.seasonal import STL

    period = 24
    scheme = cfg.get("scheme", "mbb")
    methods = (
        ["raw_mbb", "raw_smbb", "phase_mbb", "stl_mbb"]
        if scheme == "mbb"
        else [f"raw_{scheme}", f"phase_{scheme}", f"stl_{scheme}"]
    )
    p = np.empty((reps, len(methods), len(DETECTORS)), np.float32)
    phase_ref = np.arange(N_REF) % period
    phase_mon = np.arange(N_REF, N_REF + H) % period
    for i in range(reps):
        x = ar1(rng, 1, N_REF + H, 0.6)[0] + seasonal(N_REF + H, cfg["A"], period)
        if cfg["delta"]:
            x[N_REF + int(rng.integers(72, 361)) :] += cfg["delta"]
        ref, mon = x[:N_REF], x[N_REF:]
        seed = int(rng.integers(1 << 31))
        prof = np.array([ref[phase_ref == ph].mean() for ph in range(period)])
        stl = STL(ref, period=period, robust=True).fit()
        prof_stl = np.array(
            [stl.seasonal[phase_ref == ph].mean() for ph in range(period)]
        )
        series = [
            (ref, mon, scheme),
            (ref, mon, "smbb"),
            (ref - prof[phase_ref], mon - prof[phase_mon], scheme),
            (ref - prof_stl[phase_ref], mon - prof_stl[phase_mon], scheme),
        ]
        if scheme != "mbb":
            del series[1]
        for m, (r_, m_, scheme) in enumerate(series):
            obs = path_max(standardize(r_, m_))
            p[i, m] = pvalues_from_max(calibrate(r_, scheme, H, B, seed), obs)
    return {"p": p, "methods": np.array(methods)}


# ---------- Нарушения вне гипотезы: рост автокорреляции или дисперсии без роста среднего ----------


def run_e8(cfg: dict, reps: int, rng: np.random.Generator) -> dict:
    p = np.empty((reps, len(DETECTORS)), np.float32)
    for i in range(reps):
        if cfg["case"] == "phi_up":
            x = ar1_switch(rng, N_REF + H, 0.6, 0.85, N_REF)
        else:
            x = ar1(rng, 1, N_REF + H, 0.6)[0]
            if cfg["case"] == "var_up":
                x[N_REF:] *= 1.5
        ref = x[:N_REF]
        obs = path_max(standardize(ref, x[N_REF:]))
        p[i] = pvalues_from_max(
            calibrate(ref, cfg.get("scheme", "mbb"), H, B, int(rng.integers(1 << 31))),
            obs,
        )
    return {"p": p}


RUNNERS = {
    "e1": run_e1,
    "e2": run_e2,
    "e3": run_e3,
    "e4": run_e4,
    "e5": run_e5,
    "e6": run_e6,
    "e8": run_e8,
}
SCHEMES4 = ["iid", "mbb", "sb", "sieve"]


def build_tasks() -> list[dict]:
    """(эксперимент, конфигурация, число повторов, размер части, сколько частей идут в первую очередь)."""
    plan = []

    def add(exp, cfg, total, chunk, first):
        plan.append((exp, cfg, total, chunk, first))

    for phi in (0.0, 0.3, 0.6, 0.8, 0.9, 0.95):
        for noise in ("gauss", "t3"):
            add("e1", {"phi": phi, "noise": noise}, 2000, 500, 4)
    for phi, total in (
        (0.0, 10_000),
        (0.3, 10_000),
        (0.6, 20_000),
        (0.8, 10_000),
        (0.9, 20_000),
        (0.95, 10_000),
    ):
        add(
            "e2",
            {"phi": phi, "noise": "gauss", "n": N_REF, "schemes": SCHEMES4},
            total,
            250,
            20,
        )
    for phi in (0.6, 0.9):
        add(
            "e2",
            {"phi": phi, "noise": "t3", "n": N_REF, "schemes": SCHEMES4},
            5000,
            250,
            4,
        )
        add(
            "e2",
            {"phi": phi, "noise": "gauss", "n": 500, "schemes": SCHEMES4},
            5000,
            250,
            4,
        )
        add(
            "e2",
            {"phi": phi, "noise": "gauss", "n": 8000, "schemes": SCHEMES4},
            5000,
            250,
            4,
        )
        for mult in (0.5, 2.0):
            add(
                "e2",
                {
                    "phi": phi,
                    "noise": "gauss",
                    "n": N_REF,
                    "schemes": ["mbb", "sb"],
                    "ell_mult": mult,
                },
                5000,
                500,
                2,
            )
    add(
        "e2",
        {
            "phi": 0.6,
            "noise": "gauss",
            "n": N_REF,
            "schemes": SCHEMES4,
            "seed_tag": "rep2",
        },
        5000,
        250,
        4,
    )
    for phi in (0.3, 0.6, 0.9):
        for delta in (0.25, 0.5, 1.0):
            add("e3", {"phi": phi, "delta": delta}, 1000, 100, 5)
    for phi in (0.3, 0.6):
        for delta in (0.0, 0.1, 0.2, 0.25, 0.35, 0.5, 1.0):
            add("e4", {"phi": phi, "delta": delta, "tol": 0.25}, 2000, 250, 4)
    for rho in (0.0, 0.3, 0.6):
        add("e5", {"rho": rho, "pi": 0.0, "shock": False}, 400, 10, 10)
        add("e5", {"rho": rho, "pi": 0.1, "shock": False}, 200, 10, 5)
        add("e5", {"rho": rho, "pi": 0.0, "shock": True}, 200, 10, 5)
    for amp in (0.5, 1.0):
        add("e6", {"A": amp, "delta": 0.0}, 4000, 200, 5)
        add("e6", {"A": amp, "delta": 0.5}, 1000, 200, 2)
    for case in ("none", "phi_up", "var_up"):
        add("e8", {"case": case}, 2000, 250, 4)

    # Повтор экспериментов 3-6 и 8 на AR-sieve: блочный бутстреп завышал уровень (см. отклонения в protocol.md)
    for phi in (0.3, 0.6, 0.9):
        for delta in (0.25, 0.5, 1.0):
            add("e3", {"phi": phi, "delta": delta, "scheme": "sieve"}, 1000, 100, 5)
    for phi in (0.3, 0.6):
        for delta in (0.0, 0.1, 0.2, 0.25, 0.35, 0.5, 1.0):
            add(
                "e4",
                {"phi": phi, "delta": delta, "tol": 0.25, "scheme": "sieve"},
                1000,
                250,
                4,
            )
    for rho in (0.0, 0.3, 0.6):
        add(
            "e5", {"rho": rho, "pi": 0.0, "shock": False, "scheme": "sieve"}, 200, 5, 10
        )
        add("e5", {"rho": rho, "pi": 0.1, "shock": False, "scheme": "sieve"}, 100, 5, 5)
        add("e5", {"rho": rho, "pi": 0.0, "shock": True, "scheme": "sieve"}, 100, 5, 5)
    for amp in (0.5, 1.0):
        add("e6", {"A": amp, "delta": 0.0, "scheme": "sieve"}, 3000, 200, 5)
        add("e6", {"A": amp, "delta": 0.5, "scheme": "sieve"}, 1000, 200, 2)
    for case in ("none", "phi_up", "var_up"):
        add("e8", {"case": case, "scheme": "sieve"}, 2000, 250, 4)
    # Тяжёлые хвосты: sieve с остатками опоры против sieve с подобранными t-инновациями
    tails = ["sieve", "sieve_t"]
    for phi in (0.6, 0.9):
        add(
            "e2",
            {"phi": phi, "noise": "t3", "n": N_REF, "schemes": tails, "tag": "tails"},
            10_000,
            250,
            8,
        )
    add(
        "e2",
        {"phi": 0.6, "noise": "t3", "n": 8000, "schemes": tails, "tag": "tails"},
        5000,
        250,
        4,
    )
    add(
        "e2",
        {"phi": 0.6, "noise": "gauss", "n": N_REF, "schemes": tails, "tag": "tails"},
        5000,
        250,
        4,
    )

    tasks = []
    order = {e: i for i, e in enumerate(["e1", "e2", "e4", "e3", "e8", "e6", "e5"])}
    for exp, cfg, total, chunk, first in plan:
        for c in range((total + chunk - 1) // chunk):
            reps = min(chunk, total - c * chunk)
            tasks.append(
                {
                    "exp": exp,
                    "cfg": cfg,
                    "id": cfg_id(cfg),
                    "chunk": c,
                    "reps": reps,
                    "tier": 0 if c < first else 1,
                }
            )
    tasks.sort(
        key=lambda t: (t["tier"], t["chunk"] if t["tier"] else 0, order[t["exp"]])
    )
    return tasks


def run_task(task: dict) -> dict:
    rng = task_seed(task["exp"], task["cfg"], task["chunk"])
    out = RUNNERS[task["exp"]](task["cfg"], task["reps"], rng)
    out["det_names"] = np.array(DET_NAMES)
    return out
