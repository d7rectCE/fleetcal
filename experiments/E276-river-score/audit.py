"""Frozen null cells. Each worker owns a separate Generator. No use of future data in rankings."""

from concurrent.futures import ThreadPoolExecutor

import numba as nb
import numpy as np
from river import drift
from scipy import signal, stats

from fleetcal._river_score import adwin_replay, binary_rank, ddm_replay, gaussian_rank, ph_replay
from fleetcal.calib import ar_fit
from fleetcal.river_score import _configuration

PH, DDM, ADWIN = [
    np.array(_configuration(d)[1], float) for d in [drift.PageHinkley(), drift.binary.DDM(), drift.ADWIN()]
]
SEEDS = (27601, 27602)
LEVELS = (10, 20, 100, 200, 1000, 2000)
CELLS = [
    ("ar_neg", -0.5),
    ("iid", 0.0),
    ("ar", 0.7),
    ("strong", 0.95),
    ("student", 0.7),
    ("season", 0.7),
    ("variance", 0.7),
    ("short", 0.7),
    ("ddm", 0.0),
    ("adwin", 0.0),
    ("full", 0.7),
]


def generate(name, phi, n, rng):
    if name in ("ddm", "adwin"):
        x = np.zeros((n, 64))
        for t in range(1, 64):
            x[:, t] = rng.random(n) < (0.1 + 0.4 * x[:, t - 1])
        return x
    h = {"short": 32, "full": 720}.get(name, 30)
    e = rng.standard_t(3, size=(n, h)) / np.sqrt(3) if name == "student" else rng.normal(size=(n, h))
    e[:, 1:] *= np.sqrt(1 - phi**2)
    x = signal.lfilter([1.0], [1.0, -phi], e, axis=1)
    if name == "season":
        x += 2 * np.sin(2 * np.pi * np.arange(1, h + 1) / 24)
    if name == "variance":
        x[:, 15:] *= 2
    return x + 2


@nb.njit(cache=True, nogil=True)
def evaluate(x, kind, rng):
    n, h = x.shape
    start = 30 if h == 32 or h == 720 else h
    out = np.zeros((n, h - start + 1, 3), np.int64)
    for i in range(n):
        for t in range(start, h + 1):
            prefix = x[i, :t]
            if kind == 0:
                s = ph_replay(prefix, PH)[0]
                cap = 5999 if h == 32 else 1381999
                a, b, c = gaussian_rank(prefix, PH, s, 8, cap, rng)
            elif kind == 1:
                s = ddm_replay(prefix, DDM)[0]
                a, b, c = binary_rank(prefix, DDM, kind, s, 8, 1379999, rng)
            else:
                s = adwin_replay(prefix, ADWIN)[0]
                a, b, c = binary_rank(prefix, ADWIN, kind, s, 8, 43999, rng)
            out[i, t - start, 0] = a
            out[i, t - start, 1] = b
            out[i, t - start, 2] = c
    return out


def cell(seed, index, count, threads=8):
    name, phi = CELLS[index]
    kind = {"ddm": 1, "adwin": 2}.get(name, 0)

    def part(i):
        rng = np.random.default_rng([seed, index, i, 0])
        x = generate(name, phi, count // 16, rng)
        return evaluate(x, kind, np.random.default_rng([seed, index, i, 1]))

    assert count % 16 == 0
    with ThreadPoolExecutor(threads) as pool:
        return np.concatenate(list(pool.map(part, range(16))))


def interval(h, n, alpha):
    return [
        float(stats.beta.ppf(alpha / 2, h, n - h + 1)) if h else 0.0,
        float(stats.beta.ppf(1 - alpha / 2, h + 1, n - h)) if h < n else 1.0,
    ]


def describe(v, mult=1, simultaneous=False):
    a, b, c = v.T
    p = np.minimum(1, mult * a / b)
    n = len(p)
    rates = []
    for d in LEVELS:
        h = int((a * (d * mult) <= b).sum())
        low, high = interval(h, n, 0.05 / 48 if simultaneous else 0.05)
        rates.append(
            {
                "q": 1 / d,
                "count": h,
                "rate": h / n,
                "low": low,
                "high": high,
                "decision": "above" if low > 1 / d else "bounded" if high <= 1 / d else "unresolved",
            }
        )
    return {
        "n": n,
        "p_one": int((p == 1).sum()),
        "median": float(np.median(p)),
        "unique": len(np.unique(p)),
        "draws_mean": float(c.mean()),
        "draws_max": int(c.max()),
        "draws_median": float(np.median(c)),
        "rates": rates,
    }


def summarize(name, out):
    if name not in ("short", "full"):
        return {"fixed": describe(out[:, 0], simultaneous=name in ("ar_neg", "iid", "ar", "strong"))}
    j = out.shape[1]
    ix = (out[:, :, 0] / out[:, :, 1]).argmin(axis=1)
    first = out[np.arange(len(out)), ix]
    data = {"period": describe(first, j)}
    if name == "full":
        for t in (30, 120, 720):
            data[str(t)] = describe(out[:, t - 30])
    return data


@nb.njit(cache=True, nogil=True)
def maxima(x):
    out = np.empty(len(x))
    for i in range(len(x)):
        out[i] = ph_replay(x[i], PH)[2]
    return out


def banks(seed):
    # Independent random streams for direct bank, training, sieve and queries.
    a, b, c, d = [np.random.default_rng([seed, 999, k]) for k in range(4)]
    bank = maxima(generate("full", 0.7, 60, a))
    # One continuous 2160-hour training path, not three reset segments.
    innovations = b.standard_normal(2160)
    innovations[1:] *= np.sqrt(1 - 0.7**2)
    history = 2 + signal.lfilter([1.0], [1.0, -0.7], innovations)
    coeff, resid = ar_fit(history)
    df, _, scale = stats.t.fit(resid, floc=0.0)
    df = float(np.clip(df, 2.1, 200.0))
    if np.any(np.abs(np.roots(np.r_[1.0, -coeff])) >= 1):
        raise ValueError("unstable")
    x = signal.lfilter([1.0], np.r_[1.0, -coeff], c.standard_t(df, size=(3999, 920)) * scale, axis=1)
    sieve = maxima((x[:, 200:] + history.mean()).copy())
    test = np.concatenate([maxima(generate("full", 0.7, 1000, d)) for _ in range(40)])
    return bank, sieve, test, {"df": df, "order": len(coeff), "scale": float(scale)}
