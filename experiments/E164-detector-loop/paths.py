"""Independent hourly scenarios, including each counterfactual fit. See README."""

import math
import os
from pathlib import Path

import numpy as np
from numba import njit
from river._river_rust.drift import AdaptiveWindowing

HERE = Path(__file__).resolve().parent
SEEDS = (164012, 164913)
LABELS = ("ADWIN", "PH", "CUSUM", "EWMA", "MAE", "Joint", "White", "DDM", "Rate")
WINS = (1, 3, 7, 14)
H = 720
PHI = 0.7
SD = math.sqrt(0.51)
ABS = math.sqrt(2 / math.pi)
SABS = math.sqrt(1 - 2 / math.pi)


def rng(c, *keys):
    return np.random.default_rng(np.random.SeedSequence([SEEDS[c], *keys]))


def save_npz(p, **values):
    tmp = p.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        np.savez(stream, **values)
    os.replace(tmp, p)


@njit(cache=True)
def ar(z):
    for i in range(len(z)):
        for t in range(1, z.shape[1]):
            z[i, t] = PHI * z[i, t - 1] + SD * z[i, t]
    return z


def reference(c):
    ref = ar(rng(c, 1).normal(size=(1, 256)))[0]
    binary = (rng(c, 2).random(256) < 0.15).astype(np.int8)
    return ref, binary


def fit(c):
    x = ar(rng(c, 3).normal(size=(8192, 336)))
    v = np.clip(x, -1.5, 1.5)
    return np.array(
        [[abs(v[:, : w * 24]).mean(), abs(v[:, : w * 24]).mean(1).std(), v[:, : w * 24].mean(1).std()] for w in WINS]
    )


def adwin(values):
    machine = AdaptiveWindowing(delta=0.002, clock=32, max_buckets=5, min_window_length=5, grace_period=10)
    step = machine.update
    for j, x in enumerate(values):
        if step(x):
            if j >= 256:
                return 720 - (j - 256)
            machine = AdaptiveWindowing(delta=0.002, clock=32, max_buckets=5, min_window_length=5, grace_period=10)
            step = machine.update
    return 0


@njit(cache=True)
def ph(x):
    n = 0
    mean = total = peak = 0.0
    low = np.inf
    when = 0
    for j in range(len(x)):
        n += 1
        mean += (1.0 / n) * (x[j] - mean)
        total = 0.9999 * total + (x[j] - mean) - 0.005
        low = min(low, total)
        diff = total - low
        if n >= 30 and diff > 50:
            if j >= 256:
                if when == 0:
                    when = j - 255
                peak = max(diff, peak)
            mean = total = 0.0
            low = np.inf
            n = 0
    return peak, when


@njit(cache=True)
def ddm(prefix, data, flip):
    n = 0
    p = mp = ms = 0.0
    low = np.inf
    for j in range(976):
        y = prefix[j] if j < 256 else (data[j - 256] ^ flip)
        n += 1
        p += (1.0 / n) * (y - p)
        if n > 30:
            s = math.sqrt(p * (1.0 - p) / n)
            if p + s <= low:
                mp, ms, low = p, s, p + s
            if p + s > mp + 3 * ms:
                if j >= 256:
                    return 976 - j
                n = 0
                low = np.inf
                p = mp = ms = 0.0
    return 0


@njit(cache=True)
def measures(x, scales):
    ac = ew = wc = mx = wmx = joint = tot = 0.0
    emx = -np.inf
    u = np.zeros(31)
    v = np.zeros(31)
    for t in range(720):
        y = x[t]
        z = (abs(y) - ABS) / SABS
        tot += abs(y)
        ac = max(0.0, ac + z - 0.25)
        mx = max(mx, ac)
        ew = 0.9 * ew + 0.1 * z
        emx = max(emx, ew)
        white = y if t == 0 else (y - PHI * x[t - 1]) / SD
        wc = max(0.0, wc + (abs(white) - ABS) / SABS - 0.25)
        wmx = max(wmx, wc)
        day = 1 + t // 24
        val = min(1.5, max(y, -1.5))
        u[day] += abs(val)
        v[day] += val
        if (t + 1) % 24 == 0:
            u[day] += u[day - 1]
            v[day] += v[day - 1]
            for i, w in enumerate(WINS):
                if day >= w:
                    a = ((u[day] - u[day - w]) / (w * 24) - scales[i, 0]) / scales[i, 1]
                    b = abs((v[day] - v[day - w]) / (w * 24)) / scales[i, 2]
                    joint = max(joint, a, b)
    return mx, emx, tot / 720, joint, wmx


@njit(cache=True)
def batch(x, cls, ref, pref, scales):
    n = len(x)
    out = np.zeros((n, 3, 9))
    times = np.zeros((n, 3), np.int16)
    fits = np.zeros((n, 2, 2), np.uint8)
    stack = np.empty(976)
    stack[:256] = np.abs(ref)
    for j in range(n):
        er = x[j].mean()
        br = cls[j].sum() / 720.0
        fits[j, 0, 0] = er > 0.35
        fits[j, 0, 1] = er > -0.35
        fits[j, 1, 0] = br > 0.5
        fits[j, 1, 1] = br < 0.5
        for st, b in enumerate((0.0, 0.7, -0.7)):
            r = x[j] + b
            stack[256:] = np.abs(r)
            out[j, st, 1], times[j, st] = ph(stack)
            vals = measures(r, scales)
            for k in range(5):
                out[j, st, k + 2] = vals[k]
            out[j, st, 7] = ddm(pref, cls[j], int(st != 0))
            out[j, st, 8] = br if st == 0 else 1 - br
    return out, times, fits


def inputs(c, role, b, n):
    # Role 2 is the *same* B innovations under misspecification.
    x = ar(rng(c, 11, min(role, 1), b).normal(size=(n, H)))
    u = rng(c, 12, min(role, 1), b).random((n, H))
    if role == 2:
        x *= 1.25
    return x, (u < (0.22 if role == 2 else 0.15)).astype(np.int8)


def generate(job):
    folder, c, role, b, n = job
    path = folder / f"x-{c}-{role}-{b:04d}.npz"
    if path.exists():
        return
    ref, pref = reference(c)
    scales = np.load(folder / f"scale{c}.npz")["scale"]
    x, y = inputs(c, role, b, n)
    out, times, fits = batch(x, y, ref, pref, scales)
    prefix = abs(ref).tolist()
    for st, offset in enumerate((0.0, 0.7, -0.7)):
        for j, row in enumerate(x):
            out[j, st, 0] = adwin(prefix + np.abs(row + offset).tolist())
    save_npz(path, score=out, ph_time=times, refit=fits)
