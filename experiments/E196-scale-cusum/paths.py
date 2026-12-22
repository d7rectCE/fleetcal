"""Simulation and replay for E196. No parameter selection on the test streams."""

import json
import math
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
from fleetcal.scale_cusum import _components, _estimate, _scale_path

E04 = HERE.parent / "E04-dependent-calibration"
DESIGN = E04 / "design-development.json"
CASES = [
    c
    for c in json.loads(DESIGN.read_bytes())["scenarios"]
    if c["name"] in ("kel_garch", "pen_garch", "pen_daily_regime_stress")
]
N, H, BURN = 2160, 720, 350
SEEDS = (196014, 196114)
D = 9
METHODS = ("fit", "fixed", "whiten", "raw", "rank", "rank_mean", "fit_mean", "fit_full", "fixed_full")
ALT = np.array([[0, 1.5], [72, 1.5], [360, 1.5], [552, 1.5], [72, 1.25], [72, 2.0]])
SIZES = (200000, 240000, 12000, 40000)
BATCH = 500
Q = np.array([0.0005, 0.005, 0.01])
BASIS = HERE.parent / "E04H-scenario-envelope/results/envelope/thresholds.csv"
E05 = HERE.parent / "E05-fleet-policies/results"
ARCH = HERE.parent / "E03-scada-residuals/results"


def settings(g):
    c = CASES[min(g, 1)]
    return np.array([c["phi"], c["garch_alpha"], c["garch_beta"], c["location"] * c["unit_sd"], c["unit_sd"] ** 2])


def mask_bank(g):
    df = pd.read_csv(E04 / CASES[g]["mask_bank"], usecols=["target_year", "healthy_soft"])
    return df.loc[df.target_year == 2021, "healthy_soft"].to_numpy(bool).reshape(365, 24)


@nb.njit(nogil=True)
def generate(noise, phase, indices, bank, params, regime, daily, ratio, transition):
    p, a, b, mu, v = params
    z = np.empty((len(noise), N + H))
    keep = np.empty_like(z, dtype=np.bool_)
    for j in range(len(noise)):
        y = 0.0
        h = 1.0
        active = regime[j, 0] < 0.5 if ratio != 1.0 else False
        for i in range(BURN + N + H):
            e = noise[j, i] * math.sqrt(h)
            h = 1.0 - a - b + a * e**2 + b * h
            if ratio != 1.0:
                if regime[j, i + 1] < transition:
                    active = not active
                e *= (ratio if active else 1.0) / math.sqrt((1 + ratio**2) / 2)
            y = p * y + math.sqrt(1 - p * p) * e
            if i >= BURN:
                t = i - BURN
                hour = phase[j] + t
                factor = math.exp(daily * math.cos(hour * math.pi / 12)) if daily else 1.0
                z[j, t] = mu + math.sqrt(v) * factor * y
                keep[j, t] = bank[indices[j, hour // 24], hour % 24]
    return z, keep


def sample(seed, g, role, i, bank, n=BATCH):
    c = CASES[g]
    rng = np.random.default_rng(np.random.SeedSequence([seed, g, role, i]))
    df = c["df"]
    noise = rng.standard_t(df, size=(n, BURN + N + H)) * math.sqrt((df - 2) / df)
    phase = rng.integers(24, size=n)
    idx = rng.integers(len(bank), size=(n, 121))
    reg = rng.random((n, BURN + N + H + 1)) if g == 2 else np.zeros((1, 1))
    params = settings(g)
    if g == 2:
        params[1:3] = 0.0
    return generate(
        noise,
        phase,
        idx,
        bank,
        params,
        reg,
        c.get("daily_log_scale", 0.0),
        c.get("volatility_ratio", 1.0),
        c.get("volatility_transition", 0.0),
    )


@nb.njit
def whitened(c, theta):
    return np.sqrt(c[:, 0] / (c[:, 1] + c[:, 2] * theta))


@nb.njit
def prepare(ref, params, all_scores):
    p, a, b = params[:3]
    center, theta, c = _estimate(ref, p, a, b)
    ordered = np.empty(0)
    wm = ws = rm = rs = am = ass = 0.0
    if all_scores:
        w = whitened(c, theta)
        w = w[np.isfinite(w)]
        wm = w.mean()
        ws = max(1e-12, w.std())
        ordered = np.sort(np.abs(ref[np.isfinite(ref)]))
        am = ordered.mean()
        ass = max(1e-12, ordered.std())
        n = len(ordered)
        # Match the right-continuous ECDF and tie treatment of E04H.
        idx = 0
        total = var = 0.0
        for j in range(n):
            if j == idx:
                idx += 1
                while idx < n and ordered[idx] == ordered[j]:
                    idx += 1
            r = idx / n
            total += r
            var += r * r
        rm = total / n
        rs = math.sqrt(max(var / n - rm**2, 1e-24))
    return center, theta, ordered, np.array([wm, ws, rm, rs, am, ass])


@nb.njit
def scores(refinfo, x, params, full):
    center, theta, ordered, stats = refinfo
    p, a, b, mu, v = params
    c = _components(x, center, p, a, b)
    out = np.full((2 if full else 7, H), -np.inf)
    out[0], meanfit = _scale_path(c, theta, 1.5)
    out[1], _ = _scale_path(_components(x, mu, p, a, b), v, 1.5)
    w = whitened(c, theta)
    wm, ws, rm, rs, am, ass = stats
    sw = sa = sr = total = 0.0
    n = 0
    for i, r in enumerate(x):
        if not math.isfinite(r):
            out[0, i] = out[1, i] = -np.inf
            continue
        if full:
            continue
        loss = abs(r)
        z = (np.searchsorted(ordered, loss, side="right") / len(ordered) - rm) / rs
        total += z
        n += 1
        sw = max(0.0, sw + (w[i] - wm) / ws - 0.25)
        sa = max(0.0, sa + (loss - am) / ass - 0.25)
        sr = max(0.0, sr + z - 0.10)
        out[2, i] = sw
        out[3, i] = sa
        out[4, i] = sr
    if n and not full:
        out[5, -1] = total / n
        out[6, -1] = meanfit
    return out


@nb.njit(nogil=True)
def maxima(z, keep, params):
    result = np.empty((len(z), D))
    for j in range(len(z)):
        for mode in range(2):
            x = z[j] if mode else np.where(keep[j], z[j], np.nan)
            info = prepare(x[:N], params, not mode)
            s = scores(info, x[N:], params, mode == 1)
            for k in range(len(s)):
                result[j, k + 7 * mode] = s[k].max()
    return result


@nb.njit
def crossings(x, limits, tau):
    # Nine operating cutoffs plus a lower and upper time after the intervention.
    times = np.full(11, H, np.int16)
    high = -np.inf
    after = -np.inf
    for i, v in enumerate(x):
        if v > high:
            high = v
            for j in range(9):
                if times[j] == H and (v > limits[j] or (j == 6 and v == limits[j])):
                    times[j] = i
        if i >= tau and v > after:
            after = v
            if times[9] == H and v >= limits[6]:
                times[9] = i
            if times[10] == H and v > limits[7]:
                times[10] = i
    return times


@nb.njit(nogil=True)
def changes(z, keep, params, limits):
    out = np.empty((len(z), len(ALT), D, 11), np.int16)
    for j in range(len(z)):
        for mode in range(2):
            x = z[j] if mode else np.where(keep[j], z[j], np.nan)
            info = prepare(x[:N], params, not mode)
            for col in range(len(ALT)):
                tau = int(ALT[col, 0])
                scale = ALT[col, 1]
                y = x[N:].copy()
                y[tau:] = params[3] + scale * (y[tau:] - params[3])
                s = scores(info, y, params, mode == 1)
                for k in range(len(s)):
                    out[j, col, k + 7 * mode] = crossings(s[k], limits[k + 7 * mode], tau)
    return out
