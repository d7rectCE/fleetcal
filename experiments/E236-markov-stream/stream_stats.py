"""E236: the sole outcome is the first allowed crossing, even if it is early."""

import numpy as np
from numba import njit
from scipy.stats import beta
from stream_core import FILTERS, LAWS, MODES, e

TAIL = 0.05 / 308
CERT = (0.852148124189, 0.852148124390)


def cp(x, n):
    return [float(beta.ppf(TAIL, x, n - x + 1)) if x else 0.0, float(beta.isf(TAIL, x + 1, n - x)) if x < n else 1.0]


def number(x):
    return int(np.count_nonzero(x))


@njit
def raw(offsets, ticks, onset):
    """First raw tick and availability, retaining co-firing sources in a single OR."""
    n = len(onset)
    first = np.zeros((n, 7), np.int32)
    available = np.zeros((n, 7), np.bool_)
    available[:, 0] = True
    after = np.zeros((n, 7), np.bool_)
    after[:, 0] = True
    for i in range(n):
        low = onset[i] if onset[i] else 1
        high = low + 191 if onset[i] else 720
        for d in range(5):
            for p in range(offsets[i * 5 + d], offsets[i * 5 + d + 1]):
                t = ticks[p]
                for j in (1, d + 2):
                    if not first[i, j] or t < first[i, j]:
                        first[i, j] = t
                    if t >= low:
                        after[i, j] = True
                        if t <= high:
                            available[i, j] = True
    return first, available, after


def raw_summary(first, available, after, s):
    data = {}
    for j, key in enumerate(FILTERS[1:], 1):
        times = first[:, j]
        info = {
            "ever": number(times),
            "no_raw": number(times == 0),
            "available": number(available[:, j]),
            "from_start_to_end": number(after[:, j]),
        }
        if np.any(s):
            info.update(
                first_early=number((times > 0) & (times < s)),
                first_timely=number((times >= s) & (times <= s + 191)),
                first_late=number(times > s + 191),
            )
        data[key] = info
    return data


def changed(f, s, flag, cross):
    n = len(s)
    delta = f.astype(int) - s.astype(int) + 1
    early = (f > 0) & (delta <= 0)
    ok = (delta >= 1) & (delta <= 192)
    x = number(ok)
    missing = ~(early | ok)
    # Disjoint in this order. A lack of both a flag and a crossing goes under no_flag.
    reasons = {
        "early": number(early),
        "no_flag": number(missing & ~flag),
        "no_cross_with_flag": number(missing & flag & ~cross),
        "misaligned": number(missing & flag & cross),
    }
    e.check(x + sum(reasons.values()) == n and np.all(~ok | (flag & cross)), "miss partition")
    return {
        "n": n,
        "success": x,
        "rate": x / n,
        "through_end": number(delta > 0),
        "through_end_rate": number(delta > 0) / n,
        "early": number(early),
        "late": number(delta > 192),
        "no_alert": number(f == 0),
        "available": number(flag),
        "any_cross": number(cross),
        "no_cross_total": number(~cross),
        "misses": reasons,
        "mean_delay": float(delta[ok].mean()) if x else None,
        "penalized": (int(delta[ok].sum()) + 193 * (n - x)) / n,
    }


def cell_metrics(data, seed, law):
    s = data["onset"].astype(int)
    n = len(s)
    raw_first, available, after = raw(data["offsets"], data["tick"], s)
    result = {"seed": seed, "law": law, "n": n, "raw": raw_summary(raw_first, available, after, s), "modes": {}}
    change = law in ("F", "U", "M")
    e.check((s > 0).all() if change else (s == 0).all(), "mixed laws")
    for pos, mode in enumerate(MODES[LAWS.index(law)]):
        first = data["first"][pos]
        hits = np.unpackbits(data["cross"][pos], axis=1).astype(bool)
        if change:
            ix = (s[:, None] - 1) + np.arange(192)
            cross = hits[np.arange(n)[:, None], ix].any(axis=1)
        result["modes"][mode] = {}
        for j, key in enumerate(FILTERS):
            f = first[:, j]
            fired = f > 0
            e.check(np.all(hits[np.flatnonzero(fired), f[fired] - 1]), "release without crossing")
            if change:
                stats = changed(f, s, available[:, j], cross)
                stats["cp"] = cp(stats["success"], n)
                if law in ("U", "M"):
                    bands = {}
                    for lo, hi in ((1, 144), (145, 336), (337, 529)):
                        which = (s >= lo) & (s <= hi)
                        if which.any():
                            bands[f"{lo}-{hi}"] = changed(f[which], s[which], available[which, j], cross[which])
                    e.check(sum(a["n"] for a in bands.values()) == n, "date bands")
                    stats["bands"] = bands
                if mode == "planned" and j == 0:
                    left, right = stats["cp"]
                    stats["certificate_inside"] = left <= CERT[0] and right >= CERT[1]
            else:
                x = number(fired)
                ci = cp(x, n)
                stats = {
                    "alerts": x,
                    "rate": x / n,
                    "cp": ci,
                    "fleet": 100 * x / n,
                    "fleet_cp": [100 * y for y in ci],
                    "load_only": law == "C" and mode == "continuous",
                }
            result["modes"][mode][key] = stats
    return result


def decide(cells):
    result = {}
    e.check(sum(len(m) for cell in cells for m in cell["modes"].values()) == 154, "wrong confidence family")
    for mode in ("planned", "continuous", "continuous_01"):
        result[mode] = {}
        for key in FILTERS:
            nulls = ("C",) if mode == "continuous_01" else ("A", "B")
            active = [c for c in cells if mode in c["modes"]]
            null = [c["modes"][mode][key]["fleet_cp"] for c in active if c["law"] in nulls]
            e.check(len(null) == 2 * len(nulls), "null count")
            level = (
                "supported"
                if all(hi <= 0.05 for lo, hi in null)
                else ("investigate" if any(lo > 0.05 for lo, hi in null) else "unresolved")
            )
            by_law = {}
            for law in ("F", "U", "M"):
                bounds = [c["modes"][mode][key]["cp"] for c in active if c["law"] == law]
                if not bounds:
                    continue
                e.check(len(bounds) == 2, "alternative count")
                by_law[law] = (
                    "confirmed"
                    if all(lo >= 0.8 for lo, hi in bounds)
                    else ("refuted" if all(hi < 0.8 for lo, hi in bounds) else "unresolved")
                )
            primary = "F" if mode == "planned" else "U"
            result[mode][key] = {
                "level": level,
                "primary": primary,
                "sensitivity": by_law,
                "accepted": level == "supported" and by_law[primary] == "confirmed",
            }
    return result
