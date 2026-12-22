"""E278-279 fixed-time flag checks. Inputs and old ranks match E276 one by one."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import audit
import numba as nb
import numpy as np
from scipy.stats import beta

from fleetcal._river_score import adwin_replay, ddm_replay, ph_replay
from fleetcal.river_flag import flag_rank

old = Path(audit.__file__).parent / "results"


@nb.njit(cache=True, nogil=True)
def score_all(x, kind, params):
    s = np.empty(len(x))
    f = np.empty(len(x), np.bool_)
    for j in range(len(x)):
        if kind == 0:
            s[j], f[j], _ = ph_replay(x[j], params)
        elif kind == 1:
            s[j], f[j] = ddm_replay(x[j], params)
        else:
            s[j], f[j] = adwin_replay(x[j], params)
    return s, f


@nb.njit(cache=True, nogil=True)
def rank_all(x, s, kind, params, rng):
    a = np.empty((len(x), 6), np.int64)
    cap = (24 - kind) * 2000 - 1
    for i in range(len(x)):
        a[i] = flag_rank(x[i], params, kind, s[i], 8, cap, 65536, rng)
    return a


def describe(a, primary=False):
    if len(a) == 0:
        return None
    n = len(a)
    num, den, att, got, _hits, reason = a.T
    rates = []
    for div in audit.LEVELS:
        count = int((num * div <= den).sum())
        risk = 0.05 / (12 if primary else 1)
        lo = float(beta.ppf(risk / 2, count, n - count + 1)) if count else 0
        hi = float(beta.ppf(1 - risk / 2, count + 1, n - count)) if count < n else 1
        rates.append(
            {
                "q": 1 / div,
                "count": count,
                "n": n,
                "ci": [lo, hi],
                "verdict": "above" if lo > 1 / div else "bounded" if hi <= 1 / div else "unresolved",
            }
        )
    return {
        "rates": rates,
        "ones": int((num == den).sum()),
        "unique": len(np.unique(num / den)),
        "median": float(np.median(num / den)),
        "proposals": np.percentile(att, [50, 95, 100]).tolist(),
        "accepted": np.percentile(got, [50, 95, 100]).tolist(),
        "reasons": np.bincount(reason, minlength=5).tolist(),
        "zero_accepted": int((got == 0).sum()),
    }


def cell(seed, i, pool):
    primary = i == -1
    if primary:
        name = "scale20"
        x = 2 + 20 * (audit.generate("ar", 0.7, 160000, np.random.default_rng([seed + 200, 88])) - 2)
        kind = 0
    else:
        name, phi = audit.CELLS[i]
        kind = {"ddm": 1, "adwin": 2}.get(name, 0)

        def part(j):
            path = audit.generate(name, phi, 2500, np.random.default_rng([seed, i, j, 0]))
            orig = audit.evaluate(path, kind, np.random.default_rng([seed, i, j, 1]))
            return path, orig

        pairs = list(pool.map(part, range(16)))
        x = np.concatenate([p[0] for p in pairs])
        ranks = np.concatenate([p[1] for p in pairs])
        if not np.array_equal(ranks, np.load(old / f"{seed}-{name}.npy")):
            raise ValueError(f"E276 mismatch {seed} {name}")
    params = [audit.PH, audit.DDM, audit.ADWIN][kind]
    s, f = score_all(x, kind, params)
    ix = np.flatnonzero(f)[:40000]
    used = int(ix[-1] + 1) if primary and len(ix) == 40000 else len(x)

    def sub(j):
        take = ix[j::16]
        return rank_all(
            x[take], s[take], kind, params, np.random.default_rng([seed + (300 if kind else 200), i + 1, j])
        )

    a = np.empty((len(ix), 6), np.int64)
    for j, r in enumerate(pool.map(sub, range(16))):
        a[j::16] = r
    out = {"used": used, "flags": len(ix), "stats": describe(a, primary)}
    return f"{seed}-{name}", out, np.column_stack([ix, a])


def synthetic(emit):
    cells = {}
    with ThreadPoolExecutor(8) as pool:
        for seed in audit.SEEDS:
            for i in [-1, 0, 1, 2, 3, 4, 5, 6, 8, 9]:
                key, stats, a = cell(seed, i, pool)
                emit(key + ".npy", a)
                cells[key] = stats
                print(key, len(a), flush=True)
    return cells
