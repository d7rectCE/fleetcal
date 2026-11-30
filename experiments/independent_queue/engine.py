"""M/N/O diagnostic experiments, independent of fitted calibration E-H."""

import hashlib
import json
from pathlib import Path

import numba as nb
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SEED = 2026111507
H = 720
TAU = 180
FOLDERS = {"M": "E01M-robust-loss", "N": "E01N-two-channel", "O": "E01O-context-misspecification"}
NAMES = ("cusum025", "clip15", "clip3", "clip6", "mean168", "mean672", "whiten_cusum", "tail_cusum")


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def bases():
    out = [{"group": "M", "noise": noise, "n": 2000, "k": 1} for noise in ("ar03", "t3", "slow", "garch")]
    out += [{"group": "N", "noise": "ar03", "n": 2000, "k": k, "rho": rho} for k in (10, 30) for rho in (0.0, 0.6)]
    out += [
        {"group": "O", "noise": noise, "n": 2000, "k": 1, "link": link}
        for noise in ("ar03", "t3")
        for link in ("linear", "quadratic")
    ]
    for cfg in out:
        cfg["base"] = hashlib.sha256(canonical(cfg).encode()).hexdigest()[:16]
    return out


def variants(cfg):
    return {
        "M": ("raw",),
        "N": ("raw", "median", "pca"),
        "O": ("raw", "x_only", "linear_xw", "quadratic_xw", "oracle_context"),
    }[cfg["group"]]


def detector_indices(cfg):
    return tuple(range(8)) if cfg["group"] == "M" else (0, 2, 4)


def channels(cfg):
    return cfg["k"] + 1 if cfg["group"] == "N" else 1


def probabilities(cfg):
    if cfg["group"] == "N":
        q = np.tile([0.05 / cfg["k"], 0.025 / cfg["k"]], (channels(cfg), 1))
        q[-1] = [0.05, 0.025]
        return q
    return np.array([[0.05, 0.005, 0.025, 0.0025]])


def scenes(cfg):
    # Each cohort repeats the entire training and evaluation, with its OWN threshold.
    out = [("train", "null", 40000), ("eval", "null", 10000)]
    if cfg["group"] == "M":
        out += [
            ("eval", f"{shape}_{delta}", 1500)
            for shape in ("dense", "sparse27", "sparse5", "burst5")
            for delta in ("010", "025")
        ]
    elif cfg["group"] == "N":
        out += [("eval", scene, 1500) for scene in ("local10", "mass60", "mass100", "common_pulse")]
    else:
        out += [("eval", scene, 4000) for scene in ("covariate_shift", "measurement_error")]
        out += [("eval", scene, 1500) for scene in ("loss_shift", "link_change", "shift_and_covariate")]
    return out


def tasks():
    out = []
    for cfg in bases():
        for cohort in (0, 1):
            for stage, scene, total in scenes(cfg):
                config = dict(cfg, cohort=cohort, stage=stage, scene=scene)
                cid = hashlib.sha256(canonical(config).encode()).hexdigest()[:16]
                for chunk, start in enumerate(range(0, total, 100)):
                    out.append(
                        {
                            "group": cfg["group"],
                            "cfg": config,
                            "cid": cid,
                            "chunk": chunk,
                            "reps": min(100, total - start),
                        }
                    )
    return sorted(out, key=lambda t: (t["chunk"], t["group"], t["cid"]))


@nb.njit(cache=True)
def garch(z):
    out = np.empty(len(z))
    variance, prev = 1.0, 0.0
    for i in range(len(z)):
        variance = 0.05 + 0.1 * prev**2 + 0.85 * variance
        prev = np.sqrt(variance) * z[i]
        out[i] = prev
    return out


def latent(rng, length, noise, phi=None):
    burn = 3000 if noise == "slow" else 400
    size = length + burn
    p = phi if phi is not None else (0.3 if noise == "ar03" else 0.6)
    eps = rng.standard_t(3, size) / np.sqrt(3) if noise == "t3" else rng.standard_normal(size)
    if noise == "garch":
        eps = garch(eps)
    x = signal.lfilter([np.sqrt(1 - p * p)], [1, -p], eps)
    if noise == "slow":
        x += 0.5 * signal.lfilter([np.sqrt(1 - 0.99**2)], [1, -0.99], rng.standard_normal(size))
    return x[burn:]


def loss_injection(scene, rng):
    shift = np.zeros(H)
    if scene == "null":
        return shift
    shape, amount = scene.split("_")
    delta = {"010": 0.1, "025": 0.25}[amount]
    count = {"dense": H - TAU, "sparse27": 27, "sparse5": 5, "burst5": 5}[shape]
    if shape == "burst5":
        start = int(rng.integers(TAU, H - count + 1))
        indices = np.arange(start, start + count)
    else:
        indices = rng.choice(np.arange(TAU, H), count, replace=False)
    shift[indices] = delta * (H - TAU) / count
    return shift


def context_transform(loss, x, w, healthy, n):
    columns = (
        np.column_stack([np.ones(len(x)), x]),
        np.column_stack([np.ones(len(x)), x, w]),
        np.column_stack([np.ones(len(x)), x, w, x * x, w * w, x * w]),
    )
    output = [loss]
    for design in columns:
        beta = np.linalg.lstsq(design[:n], loss[:n], rcond=None)[0]
        output.append(loss - design @ beta)
    output.append(loss - healthy)
    return np.array(output)[:, None, :]


def panel_transform(x, n):
    centered = x - x[:, :n].mean(axis=1, keepdims=True)
    _, vec = np.linalg.eigh(centered[:, :n] @ centered[:, :n].T / n)
    loading = vec[:, -1]
    residual = centered - loading[:, None] * (loading @ centered)[None, :]
    common = x.mean(axis=0, keepdims=True)
    return np.array([np.concatenate([local, common]) for local in (x, x - np.median(x, axis=0), residual)])


def generate(cfg, rng):
    n, k, scene = cfg["n"], cfg["k"], cfg["scene"]
    changed = np.zeros(k, dtype=bool)
    extra = np.zeros((k, H))
    baseline_delta = 0.0
    if cfg["group"] == "M":
        x = 6 + np.abs(latent(rng, n + H, cfg["noise"]))
        extra[0] = loss_injection(scene, rng)
        x[n:] += extra[0]
        changed[0] = scene != "null"
        transformed = x[None, None, :]
    elif cfg["group"] == "N":
        common = np.abs(latent(rng, n + H, "ar03", 0.9))
        x = np.empty((k, n + H))
        for j in range(k):
            phi, loading = 0.2 + 0.65 * j / (k - 1), 0.4 + 1.2 * j / (k - 1)
            x[j] = (
                6
                + np.sqrt(1 - cfg["rho"]) * np.abs(latent(rng, n + H, "ar03", phi))
                + np.sqrt(cfg["rho"]) * loading * common
            )
        number = {
            "null": 0,
            "local10": max(1, round(0.1 * k)),
            "mass60": round(0.6 * k),
            "mass100": k,
            "common_pulse": k,
        }[scene]
        changed[rng.permutation(k)[:number]] = True
        end = TAU + 72 if scene == "common_pulse" else H
        extra[changed, TAU:end] = 0.5
        x[:, n:] += extra
        transformed = panel_transform(x, n)
    else:
        t = np.arange(n + H) + int(rng.integers(8760))
        x = np.sin(2 * np.pi * t / 8760) + 0.3 * np.tanh(latent(rng, n + H, "ar03", 0.9))
        w = np.sin(2 * np.pi * t / 168 + 0.5) + 0.3 * np.tanh(latent(rng, n + H, "ar03"))

        def profile(a, b):
            return 0.6 * (a + 2) + 0.4 * (b + 2) + (0.4 * a * a if cfg["link"] == "quadratic" else 0)

        original = profile(x, w)
        if scene in ("covariate_shift", "shift_and_covariate"):
            x[n + TAU :] += 0.6
        healthy = profile(x, w)
        baseline_delta = float(np.mean(healthy[n + TAU :] - original[n + TAU :]))
        loss = 6 + np.abs(latent(rng, n + H, cfg["noise"])) + healthy
        if scene in ("loss_shift", "shift_and_covariate"):
            extra[0, TAU:] = 0.25
        elif scene == "link_change":
            extra[0, TAU:] = 0.25 * (1 + 0.5 * x[n + TAU :])
        loss[n:] += extra[0]
        observed_x = x.copy()
        if scene == "measurement_error":
            observed_x[n + TAU :] += 0.75 * rng.standard_normal(H - TAU)
        transformed = context_transform(loss, observed_x, w, healthy, n)
        changed[0] = bool(extra.any())
    tau = TAU if changed.any() else H
    # All transformed channels use only their own reference for standardisation.
    return transformed, changed, tau, extra, baseline_delta


@nb.njit(cache=True)
def score_path(x, n, thresholds, indices):
    """All reference estimates frozen before monitoring; H denotes no crossing."""
    mu = np.mean(x[:n])
    sd = max(np.std(x[:n]), 1e-8)
    ref = (x[:n] - mu) / sd
    cov = np.sum(ref[1:] * ref[:-1])
    phi = min(0.995, max(-0.995, cov / max(np.sum(ref[:-1] ** 2), 1e-12)))
    residual = ref[1:] - phi * ref[:-1]
    white_mu, white_sd = np.mean(residual), max(np.std(residual), 1e-8)
    tail_mean = np.mean(np.maximum(ref - 3.0, 0.0))
    maximum = np.full(len(indices), -1e100)
    hits = np.full(thresholds.shape, len(x) - n, np.int16)
    prefix = np.zeros(len(x) - n + 1)
    sums = np.zeros(8)
    previous = ref[-1]
    for t in range(len(x) - n):
        z = (x[n + t] - mu) / sd
        prefix[t + 1] = prefix[t] + z
        sums[0] = max(0.0, sums[0] + z - 0.25)
        for j in range(3):
            cap = (1.5, 3.0, 6.0)[j]
            sums[j + 1] = max(0.0, sums[j + 1] + min(cap, max(-cap, z)) - 0.25)
        for j in range(2):
            length = (168, 672)[j]
            sums[j + 4] = (prefix[t + 1] - prefix[t + 1 - length]) / length if t + 1 >= length else -1e100
        white = (z - phi * previous - white_mu) / white_sd
        sums[6] = max(0.0, sums[6] + white - 0.25)
        sums[7] = max(0.0, sums[7] + max(z - 3.0, 0.0) - tail_mean - 0.05)
        previous = z
        for d in range(len(indices)):
            value = sums[indices[d]]
            maximum[d] = max(maximum[d], value)
            for qi in range(thresholds.shape[1]):
                if hits[d, qi] == len(x) - n and value >= thresholds[d, qi]:
                    hits[d, qi] = t
    return maximum, hits


def threshold_path(cfg, smoke=False):
    return HERE / ("thresholds_smoke" if smoke else "thresholds") / f"{cfg['base']}_{cfg['cohort']}.npz"


def thresholds_from_max(values, qs):
    ordered = np.sort(values, axis=0)[::-1]
    out = np.full(values.shape[1:] + (qs.shape[1],), np.inf)
    for c in range(qs.shape[0]):
        for qi, q in enumerate(qs[c]):
            rank = int(np.floor(q * (len(values) + 1))) - 1
            if rank >= 0:
                out[:, c, :, qi] = np.nextafter(ordered[rank, :, c, :], np.inf)
    return out


def run_task(task, smoke=False):
    cfg = task["cfg"]
    rng = np.random.default_rng(
        np.random.SeedSequence([SEED, int(task["cid"][:8], 16), int(task["cid"][8:], 16), task["chunk"]])
    )
    shape = (len(variants(cfg)), channels(cfg), len(detector_indices(cfg)))
    nq = probabilities(cfg).shape[1]
    threshold = np.full(shape + (nq,), np.inf)
    if cfg["stage"] != "train":
        with np.load(threshold_path(cfg, smoke), allow_pickle=False) as data:
            threshold = data["thresholds"]
    reps = task["reps"]
    out = {
        "maxima": np.empty((reps,) + shape),
        "hits": np.empty((reps,) + shape + (nq,), np.int16),
        "changed": np.empty((reps, cfg["k"]), bool),
        "tau": np.empty(reps, np.int16),
        "extra_loss": np.empty((reps, cfg["k"])),
        "baseline_delta": np.empty(reps),
        "loss_before_alarm": np.empty((reps,) + shape + (nq,)),
    }
    for r in range(reps):
        data, changed, tau, extra, baseline_delta = generate(cfg, rng)
        out["changed"][r], out["tau"][r] = changed, tau
        out["extra_loss"][r] = extra.sum(axis=1)
        out["baseline_delta"][r] = baseline_delta
        for a in range(shape[0]):
            for c in range(shape[1]):
                maximum, hits = score_path(data[a, c], cfg["n"], threshold[a, c], np.array(detector_indices(cfg)))
                out["maxima"][r, a, c], out["hits"][r, a, c] = maximum, hits
                series = extra[c] if c < cfg["k"] else extra.mean(axis=0)
                # Includes loss observed at the alert; no earlier causal intervention assumed.
                prefix = np.r_[0.0, np.cumsum(series)]
                out["loss_before_alarm"][r, a, c] = prefix[np.minimum(hits + 1, H)]
    out["variants"] = np.array(variants(cfg))
    out["detectors"] = np.array([NAMES[d] for d in detector_indices(cfg)])
    return out
