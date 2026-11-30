"""Independent broad screening; no imports or mutations of active E-H scripts."""

import hashlib
import json
from pathlib import Path

import numba as nb
import numpy as np
from scipy import signal, stats

from fleetcal.calib import ar_fit

SEED = 2026111403
H = 720
NAMES = (
    "cusum025",
    "cusum050",
    "ewma005",
    "ewma020",
    "mean24",
    "mean168",
    "mean672",
    "scan_multiscale",
    "mosum24",
    "mosum168",
    "ph_running",
    "clipped_cusum",
)
NOISES = ("iid", "ar03", "ar09", "t3", "arma", "slow", "garch", "outliers")
FOLDERS = {
    "I": "E01I-detector-portfolio",
    "J": "E01J-seasonal-options",
    "K": "E01K-panel-options",
    "L": "E01L-calibrator-screen",
}
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def bases():
    out = []
    for noise in NOISES:
        out.append({"group": "I", "noise": noise, "n": 2000, "k": 1})
    for season in ("daily", "weekly", "both", "month", "calendar", "year", "multi"):
        for n in (2000, 8000):
            out.append({"group": "J", "noise": "ar03", "season": season, "n": n, "k": 1})
    for k in (10, 30):
        for rho in (0.0, 0.6):
            for hetero in (False, True):
                out.append({"group": "K", "noise": "ar03", "n": 2000, "k": k, "rho": rho, "hetero": hetero})
    for noise in NOISES:
        out.append({"group": "L", "noise": noise, "n": 2000, "k": 1, "b": 399})
    for cfg in out:
        cfg["base"] = hashlib.sha256(canonical(cfg).encode()).hexdigest()[:16]
    return out


def variants(cfg):
    return {
        "I": ("raw",),
        "J": ("raw", "hour", "fourier_short", "fourier_covered", "context", "oracle_profile"),
        "K": ("raw", "median", "leave_one_out", "pca_fixed"),
        "L": ("ar1_gaussian", "arp_gaussian", "arp_t", "stationary_block24", "oracle_unconditional"),
    }[cfg["group"]]


def levels(cfg):
    return np.array([0.5 / cfg["k"], 0.05 / cfg["k"]]) if cfg["group"] == "K" else np.array([0.05, 0.005])


def tasks():
    result = []
    for cfg in bases():
        group = cfg["group"]
        if group == "I":
            scenes = [("train", "null", 4000), ("eval", "null", 4000)]
            scenes += [
                ("eval", s, 1000) for s in ("step_early", "step_mid", "step_late", "ramp", "pulse", "repeat", "scale")
            ]
        elif group == "J":
            scenes = [("train", "null", 3000), ("eval", "null", 3000)]
            scenes += [("eval", s, 800) for s in ("step_mid", "ramp")]
        elif group == "K":
            scenes = [("train", "null", 2000), ("eval", "null", 2000)]
            scenes += [("eval", s, 400) for s in ("local10", "mass60", "mass100", "common_event")]
        else:
            scenes = [("fitted", "null", 1200), ("fitted", "step_mid", 600), ("fitted", "ramp", 600)]
        for stage, scene, total in scenes:
            for cohort in (0, 1):
                config = dict(cfg, stage=stage, scene=scene, cohort=cohort)
                cid = hashlib.sha256(canonical(config).encode()).hexdigest()[:16]
                chunk_size = 10 if group == "L" else 50
                for chunk, start in enumerate(range(0, total // 2, chunk_size)):
                    result.append(
                        {
                            "group": group,
                            "cfg": config,
                            "cid": cid,
                            "chunk": chunk,
                            "reps": min(chunk_size, total // 2 - start),
                        }
                    )
    return sorted(result, key=lambda t: (t["chunk"], t["group"], t["cid"]))


@nb.njit(cache=True)
def measure(z, thresholds):
    """Maxima and first crossing on full path. h means no crossing; zero based time."""
    h = len(z)
    nd = 12
    maximum = np.full(nd, -1e100)
    hits = np.full((nd, thresholds.shape[1]), h, np.int16)
    pref = np.zeros(h + 1)
    c1 = c2 = e1 = e2 = robust = ph = ph_min = mean = 0.0
    values = np.empty(nd)
    for t in range(h):
        x = z[t]
        pref[t + 1] = pref[t] + x
        c1 = max(0.0, c1 + x - 0.25)
        c2 = max(0.0, c2 + x - 0.5)
        e1 = 0.95 * e1 + 0.05 * x
        e2 = 0.8 * e2 + 0.2 * x
        robust = max(0.0, robust + min(3.0, max(-3.0, x)) - 0.25)
        mean += (x - mean) / (t + 1)
        ph += x - mean - 0.05
        ph_min = min(ph_min, ph)
        values[:] = -1e100
        values[0], values[1], values[2], values[3] = c1, c2, e1, e2
        for j, length in enumerate((24, 168, 672)):
            if t + 1 >= length:
                values[4 + j] = (pref[t + 1] - pref[t + 1 - length]) / length
        for length in (24, 72, 168, 336, 672):
            if t + 1 >= length:
                values[7] = max(values[7], (pref[t + 1] - pref[t + 1 - length]) / np.sqrt(length))
        for j, length in enumerate((24, 168)):
            if t + 1 >= 2 * length:
                values[8 + j] = (pref[t + 1] - 2 * pref[t + 1 - length] + pref[t + 1 - 2 * length]) / np.sqrt(
                    2 * length
                )
        if t >= 29:
            values[10] = ph - ph_min
        values[11] = robust
        for d in range(nd):
            maximum[d] = max(maximum[d], values[d])
            for q in range(thresholds.shape[1]):
                if hits[d, q] == h and values[d] >= thresholds[d, q]:
                    hits[d, q] = t
    return maximum, hits


def latent(rng, length, noise, phi=None):
    burn = 3000 if noise == "slow" else 400
    size = length + burn
    p = phi if phi is not None else {"iid": 0.0, "ar03": 0.3, "ar09": 0.9}.get(noise, 0.6)
    eps = rng.standard_t(3, size) / np.sqrt(3) if noise == "t3" else rng.standard_normal(size)
    if noise == "garch":
        eps = garch(eps)
    x = signal.lfilter([np.sqrt(1 - p * p)], [1.0, -p], eps)
    if noise == "arma":
        x = signal.lfilter([1.0, 0.4], [1.0], x)
    if noise == "slow":
        x += 0.5 * signal.lfilter([np.sqrt(1 - 0.99**2)], [1.0, -0.99], rng.standard_normal(size))
    if noise == "outliers":
        mask = rng.random(size) < 0.01
        x[mask] += 6 * rng.choice(np.array([-1.0, 1.0]), int(mask.sum()))
    return x[burn:]


@nb.njit(cache=True)
def garch(z):
    out = np.empty(len(z))
    variance, prev = 1.0, 0.0
    for t in range(len(z)):
        variance = 0.05 + 0.1 * prev**2 + 0.85 * variance
        prev = np.sqrt(variance) * z[t]
        out[t] = prev
    return out


def change(scene, rng):
    shift = np.zeros(H)
    tau = {"step_early": 0, "step_mid": 180, "step_late": 600}.get(scene, 180)
    if scene.startswith("step") or scene in ("local10", "mass60", "mass100"):
        shift[tau:] = 0.5
    elif scene == "ramp":
        shift[tau:] = np.linspace(0.0, 1.0, H - tau)
    elif scene in ("pulse", "common_event"):
        shift[tau : tau + 72] = 1.0
    elif scene == "repeat":
        for start in (120, 360, 600):
            shift[start : start + 48] = 0.75
        tau = 120
    elif scene == "null":
        tau = H
    return shift, tau


def seasonal_driver(t, season):
    daily = np.sin(2 * np.pi * t / 24)
    weekly = np.sin(2 * np.pi * t / 168 + 0.5)
    month = np.sin(2 * np.pi * t / 720 + 0.7)
    year = np.sin(2 * np.pi * t / 8760 + 0.4)
    # Calendar experiment: non-leap 365-day calendar with actual month lengths.
    lengths = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]) * 24
    boundaries = np.r_[0, np.cumsum(lengths)]
    hour = np.mod(t, 8760)
    index = np.searchsorted(boundaries[1:], hour, side="right")
    calendar = np.sin(2 * np.pi * (hour - boundaries[index]) / lengths[index])
    return {
        "daily": daily,
        "weekly": weekly,
        "both": daily + weekly,
        "month": month,
        "calendar": calendar,
        "year": year,
        "multi": daily + 0.7 * weekly + month + year,
    }[season]


def fourier(t, periods):
    cols = [np.ones(len(t))]
    for period in periods:
        for harmonic in (1, 2):
            cols.extend([np.sin(2 * np.pi * harmonic * t / period), np.cos(2 * np.pi * harmonic * t / period)])
    return np.column_stack(cols)


def transform_single(x, context, driver, t, n):
    hour = t.astype(int) % 24
    hourly = np.array([x[:n][hour[:n] == h].mean() for h in range(24)])
    output = [x, x - hourly[hour]]
    for periods in ((24, 168), tuple(p for p in (24, 168, 720, 8760) if n >= 3 * p)):
        design = fourier(t, periods)
        beta = np.linalg.lstsq(design[:n], x[:n], rcond=None)[0]
        output.append(x - design @ beta)
    design = np.column_stack([np.ones(len(x)), context])
    beta = np.linalg.lstsq(design[:n], x[:n], rcond=None)[0]
    output.extend([x - design @ beta, x - 0.6 * context])
    return np.array(output)[:, None, :]


def generate(cfg, rng):
    n, k, scene = cfg["n"], cfg["k"], cfg["scene"]
    shift, tau = change(scene, rng)
    changed = np.ones(k, bool) if scene != "null" else np.zeros(k, bool)
    if cfg["group"] == "K":
        common = np.abs(latent(rng, n + H, "ar09"))
        x = np.empty((k, n + H))
        for j in range(k):
            phi = 0.2 + 0.65 * j / max(k - 1, 1) if cfg["hetero"] else 0.3
            loading = 0.4 + 1.2 * j / max(k - 1, 1) if cfg["hetero"] else 1.0
            x[j] = 6 + np.sqrt(1 - cfg["rho"]) * np.abs(latent(rng, n + H, "ar03", phi))
            x[j] += np.sqrt(cfg["rho"]) * loading * common
        changed[:] = False
        number = {"local10": max(1, round(0.1 * k)), "mass60": round(0.6 * k), "mass100": k, "common_event": k}.get(
            scene, 0
        )
        # Random affected indices avoid coupling heterogeneous noise to change status.
        changed[rng.permutation(k)[:number]] = True
        x[changed, n:] += x[changed, :n].std(axis=1)[:, None] * shift
        med = np.median(x, axis=0)
        loo = np.array([x[j] - np.median(np.delete(x, j, axis=0), axis=0) for j in range(k)])
        refmean = x[:, :n].mean(axis=1, keepdims=True)
        centered = x - refmean
        _, vec = np.linalg.eigh(centered[:, :n] @ centered[:, :n].T / n)
        loading = vec[:, -1]
        projected = centered - loading[:, None] * (loading @ centered)[None, :]
        return np.array([x, x - med, loo, projected]), changed, tau
    signed = latent(rng, n + H, cfg["noise"])
    if scene == "scale":
        signed[n + tau :] *= 1.5
    x = 6 + np.abs(signed)
    if cfg["group"] == "J":
        t = np.arange(n + H) + int(rng.integers(8760))
        driver = seasonal_driver(t, cfg["season"])
        context = driver + 0.15 * rng.standard_normal(n + H)
        x += 0.6 * context
        # Injection magnitude in healthy loss SD; no future values used.
        x[n:] += x[:n].std() * shift
        return transform_single(x, context, driver, t, n), changed, tau
    x[n:] += x[:n].std() * shift
    return x[None, None, :], changed, tau


def threshold_from_max(data, qs):
    ordered = np.sort(data, axis=0)[::-1]
    result = np.full(data.shape[1:] + (len(qs),), np.inf)
    for i, q in enumerate(qs):
        rank = int(np.floor(q * (len(data) + 1))) - 1
        if rank >= 0:
            result[..., i] = np.nextafter(ordered[rank], np.inf)
    return result


def stable(coefs):
    if not len(coefs):
        return coefs, False
    radius = float(np.max(np.abs(np.roots(np.r_[1.0, -coefs]))))
    return (coefs * (0.995 / radius) ** np.arange(1, len(coefs) + 1), True) if radius >= 0.995 else (coefs, False)


@nb.njit(cache=True)
def model_maxima(coefs, df, scale, n, b, seed):
    np.random.seed(seed)
    out = np.empty((b, 12))
    hist = np.zeros(max(1, len(coefs)))
    z = np.empty(H)
    inf = np.full((12, 2), np.inf)
    for repetition in range(b):
        hist[:] = 0.0
        total = total2 = 0.0
        for t in range(400 + n + H):
            v = scale * (np.random.standard_t(df) if df > 0 else np.random.standard_normal())
            for j in range(len(coefs)):
                v += coefs[j] * hist[j]
            for j in range(len(coefs) - 1, 0, -1):
                hist[j] = hist[j - 1]
            hist[0] = v
            if 400 <= t < 400 + n:
                total += v
                total2 += v * v
            elif t >= 400 + n:
                z[t - 400 - n] = v
        mean = total / n
        sd = np.sqrt(max(total2 / n - mean**2, 1e-12))
        z = (z - mean) / sd
        out[repetition] = measure(z, inf)[0]
    return out


def threshold_path(base, smoke=False):
    return HERE / ("thresholds_smoke" if smoke else "thresholds") / f"{base}.npz"


@nb.njit(cache=True)
def stationary_maxima(ref, b, seed):
    np.random.seed(seed)
    n = len(ref)
    x = np.empty(n + H)
    output = np.empty((b, 12))
    inf = np.full((12, 2), np.inf)
    for r in range(b):
        index = np.random.randint(n)
        for t in range(n + H):
            if np.random.random() < 1 / 24:
                index = np.random.randint(n)
            x[t] = ref[index]
            index = (index + 1) % n
        z = (x[n:] - x[:n].mean()) / max(x[:n].std(), 1e-8)
        output[r] = measure(z, inf)[0]
    return output


def run_task(task, smoke=False):
    cfg, reps = task["cfg"], task["reps"]
    token = int(task["cid"][:8], 16)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, token, task["chunk"]]))
    m, k, d = len(variants(cfg)), cfg["k"], len(NAMES)
    maxima = np.empty((reps, m, k, d))
    hits = np.full((reps, m, k, d, 2), H, np.int16)
    changed = np.zeros((reps, k), bool)
    tau = np.empty(reps, np.int16)
    pvalues = np.ones_like(maxima)
    diagnostics = np.zeros((reps, 3))
    thr = np.full((m, k, d, 2), np.inf)
    if cfg["stage"] == "eval":
        with np.load(threshold_path(cfg["base"], smoke), allow_pickle=False) as data:
            thr = data["thresholds"]
    if cfg["group"] == "L":
        oracle_cfg = next(c for c in bases() if c["group"] == "I" and c["noise"] == cfg["noise"])
        with np.load(threshold_path(oracle_cfg["base"], smoke), allow_pickle=False) as data:
            oracle_thr = data["thresholds"][0, 0]
    for r in range(reps):
        paths, changed[r], tau[r] = generate(cfg, rng)
        if cfg["group"] == "L":
            ref = paths[0, 0, : cfg["n"]]
            mon = paths[0, 0, cfg["n"] :]
            z = (mon - ref.mean()) / max(ref.std(), 1e-8)
            center = ref - ref.mean()
            phi = np.dot(center[1:], center[:-1]) / max(np.dot(center[:-1], center[:-1]), 1e-12)
            coefs, residual = ar_fit(ref)
            coefs, repair = stable(coefs)
            df, _, scale = stats.t.fit(residual, floc=0.0)
            models = [
                (
                    np.array([np.clip(phi, -0.995, 0.995)]),
                    0.0,
                    np.std(center[1:] - np.clip(phi, -0.995, 0.995) * center[:-1]),
                ),
                (coefs, 0.0, np.std(residual)),
                (coefs, float(np.clip(df, 2.1, 200.0)), scale),
            ]
            diagnostics[r] = [phi, float(repair), df]
            for a, (coef, degrees, sd) in enumerate(models):
                boot = model_maxima(
                    coef, degrees, max(float(sd), 1e-8), cfg["n"], cfg["b"], int(rng.integers(2**31 - 1))
                )
                thresholds = threshold_from_max(boot, levels(cfg))
                maxima[r, a, 0], hits[r, a, 0] = measure(z, thresholds)
                pvalues[r, a, 0] = (1 + (boot >= maxima[r, a, 0]).sum(axis=0)) / (len(boot) + 1)
            boot = stationary_maxima(ref, cfg["b"], int(rng.integers(2**31 - 1)))
            maxima[r, 3, 0], hits[r, 3, 0] = measure(z, threshold_from_max(boot, levels(cfg)))
            pvalues[r, 3, 0] = (1 + (boot >= maxima[r, 3, 0]).sum(axis=0)) / (len(boot) + 1)
            maxima[r, 4, 0], hits[r, 4, 0] = measure(z, oracle_thr)
            # No fitted-bootstrap p for the independently trained oracle threshold arm.
        else:
            for a in range(m):
                for j in range(k):
                    ref, mon = paths[a, j, : cfg["n"]], paths[a, j, cfg["n"] :]
                    z = (mon - ref.mean()) / max(ref.std(), 1e-8)
                    maxima[r, a, j], hits[r, a, j] = measure(z, thr[a, j])
    return {
        "maxima": maxima,
        "hits": hits,
        "changed": changed,
        "tau": tau,
        "p": pvalues,
        "p_available": np.array([a < 4 and cfg["group"] == "L" for a in range(m)]),
        "diagnostics": diagnostics,
        "variants": np.array(variants(cfg)),
        "detectors": np.array(NAMES),
    }
