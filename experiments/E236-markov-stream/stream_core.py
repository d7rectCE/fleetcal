"""E236: path generation, exact-order planned cutoffs and scaled likelihood ratios."""

import hashlib
import math
import sys
from fractions import Fraction as F
from functools import cache
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
NIGHT = CODE / "docs/research/markov-selective/night"
sys.path.insert(0, str(HERE.parent / "E234-flag-ceiling"))
import engine as e

from fleetcal.markov import MarkovMonitor
from tools.markov_terminal import terminal_rank
from tools.markov_terminal_bounds import P, Q, _head, _ordered, _size, _table, _upper

LAWS = ("A", "B", "F", "U", "M", "C")
MODES = (
    ("continuous", "planned"),
    ("continuous", "planned"),
    ("continuous", "planned"),
    ("continuous", "continuous_01"),
    ("continuous",),
    ("continuous", "continuous_01"),
)
FILTERS = ("standalone", "OR", *e.DETECTORS)
LEVEL = F(1, 2000)
BAND = 1e-9


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP requested")


@njit
def _draw(u, law, onset):
    out = np.empty(u.shape, np.uint8)
    for i in range(len(u)):
        out[i, 0] = u[i, 0] < 60
        for j in range(1, 1440):
            a = out[i, j - 1]
            if law in (2, 3, 4) and j >= 719 + onset[i]:
                cut = (325 if a else 75) if law == 4 else (312 if a else 72)
            elif law == 1 or law == 4:
                cut = 280 if a else 30
            else:
                cut = 264 if a else 24
                if law == 5 and j >= 2:
                    cut += 2 if out[i, j - 2] else -2
            out[i, j] = u[i, j] < cut
    return out


def generate(seed, law, n):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law, 0])))
    dates_hash = None
    if law in (3, 4):
        dates = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law, 1])))
        s = dates.integers(1, 530, n, dtype=np.int64)
        dates_hash = hashlib.sha256(s.astype("<i8", copy=False)).hexdigest()
    else:
        s = np.full(n, 145 if law == 2 else 0, dtype=np.int64)
    h = hashlib.sha256()
    x = np.empty((n, 1440), np.uint8)
    for i in range(0, n, 1000):
        draws = rng.integers(0, 400, (min(1000, n - i), 1440), dtype=np.int64)
        h.update(draws.astype("<i8", copy=False))
        x[i : i + 1000] = _draw(draws, law, s[i : i + 1000])
    return x, s.astype(np.uint16), h.hexdigest(), dates_hash


def check_generator(seed, law, x, s):
    """Independent scalar thresholds, separate date stream, strict edge indexing."""
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law, 0])))
    dates = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law, 1])))
    label = LAWS[law]
    for row, start in zip(x, s, strict=True):
        expected = dates.integers(1, 530) if label in ("U", "M") else 145 if label == "F" else 0
        e.check(start == expected, "onset stream")
        e.check(row[0] == (rng.integers(400) < 60), "initial draw")
        for j in range(1, 1440):
            prior = int(row[j - 1])
            base = (30, 280) if label in ("B", "M") else (24, 264)
            if expected and j - 719 >= expected:
                base = (75, 325) if label == "M" else (72, 312)
            adjust = (4 * int(row[j - 2]) - 2) if label == "C" and j > 1 else 0
            e.check(row[j] == (rng.integers(400) < base[prior] + adjust), f"draw {j}")


@njit
def _power(value, n):
    """Normalized binary64 mantissa, explicit exponent. No logarithms."""
    factor, k = math.frexp(value)
    product, j = 1.0, 0
    while n:
        if n & 1:
            product, shift = math.frexp(product * factor)
            j += k + shift
        n >>= 1
        if n:
            factor, shift = math.frexp(factor * factor)
            k = 2 * k + shift
    return product, j


@njit
def _make_ratios(delta):
    # Store max row likelihood / P row likelihood, delta measured in hundredths.
    a = np.empty((2, 1440, 1440), np.float64)
    exp = np.empty((2, 1440, 1440), np.int16)
    for i in range(2):
        prob = 33 if i else 3
        for z in range(1440):
            for u in range(1440 - z):
                n = z + u
                if n == 0:
                    a[i, z, u], exp[i, z, u] = 1.0, 0
                    continue
                left = min((100 - delta) * n, max(0, 100 * u - delta * z))
                zero = (100 * n - left) * 50 / (100 * n * (50 - prob))
                one = (left + delta * n) * 50 / (100 * n * prob)
                m1, e1 = _power(zero, z)
                m2, e2 = _power(one, u)
                a[i, z, u] = m1 * m2
                exp[i, z, u] = e1 + e2
    return a, exp


ratios = cache(_make_ratios)


@njit
def _continuous(paths, a, exp, rows):
    """Receives neither law nor onset. Each prefix depends only on edges already seen."""
    hits = np.empty((len(paths), 720), np.bool_)
    near = np.zeros(len(paths), np.bool_)
    probe = np.empty((rows, 720))
    closest = 1.0
    borderline = 0
    for i in range(len(paths)):
        counts = np.zeros(4, np.int64)
        for j in range(1, 720):
            counts[2 * paths[i, j - 1] + paths[i, j]] += 1
        odds = 0.0
        for t in range(1, 721):
            edge = 2 * paths[i, 718 + t] + paths[i, 719 + t]
            counts[edge] += 1
            r = (41 / 47, 3.0, 11 / 17, 13 / 11)[edge]
            odds = (odds + 1.0) * r
            z0, u0, z1, u1 = counts
            shift = exp[0, z0, u0] + exp[1, z1, u1]
            if shift > 500:
                p = 1.0
            else:
                scaled = math.ldexp(a[0, z0, u0] * a[1, z1, u1], shift)
                p = min(1.0, scaled * 720 / (odds + (720 - t)))
            if not (0.0 < p <= 1.0):
                raise ArithmeticError("invalid p_now")
            if i < rows:
                probe[i, t - 1] = p
            value = 2000 * p
            gap = abs(value - 1.0)
            closest = min(closest, gap)
            if gap <= BAND:
                near[i] = True
                borderline += 1
            hits[i, t - 1] = value <= 1.0
    return hits, near, probe, borderline, closest


def api(references, mode, gate=False):
    planned = mode == "planned"
    return MarkovMonitor(
        references,
        horizon=720,
        alpha=len(references) * LEVEL,
        p=P,
        q=Q,
        mode="planned" if planned else "continuous",
        c=145 if planned else None,
        T=336 if planned else None,
        delta=F(1, 100) if mode == "continuous_01" else 0,
        sources=e.DETECTORS,
        require_flag=gate,
    )


def continuous(x, mode, rows):
    hits, near, probe, border, closest = _continuous(x, *ratios(int(mode == "continuous_01")), rows)
    for i in np.flatnonzero(near):
        exact = api({"x": x[i, :720]}, mode)
        for t, bit in enumerate(x[i, 720:], 1):
            hits[i, t - 1] = exact.update("x", t, str(t), bit).p_now <= LEVEL
        exact.close()
    return hits, probe, {"near_ticks": border, "exact_paths": int(near.sum()), "closest_gap_capped": closest}


@cache
def plan_tables():
    # Rectangular cache only. Outside it use full integers, never omit a path.
    prefix = np.zeros((2, 2, 129, 433, 2), np.int64)
    for first in range(2):
        for bit in range(2):
            for u in range(129):
                for v in range(433):
                    size = _size(first, bit, _table(863, first, bit, u, v))
                    if size:
                        prefix[first, bit, u, v] = _head(size, 30)
    labels = np.full((2, 2, 97, 193), -1, np.int32)
    order = []
    for end in (0, 1):
        a, _, _ = _ordered(end, 192)
        for j, (b, u, v, *_) in enumerate(a):
            labels[end, b, u, v] = j
        order.append(a[:, :5].copy())
    return prefix, np.stack(order), labels


@njit
def _queries(paths, labels):
    key = np.empty(len(paths), np.int64)
    pos = np.empty(len(paths), np.int32)
    for i in range(len(paths)):
        u = v = y = z = 0
        for j in range(1, 1056):
            if paths[i, j]:
                if paths[i, j - 1]:
                    v += 1
                    if j >= 864:
                        z += 1
                else:
                    u += 1
                    if j >= 864:
                        y += 1
        last = paths[i, 1055]
        key[i] = ((2 * paths[i, 0] + last) << 22) + (u << 11) + v
        pos[i] = labels[last, paths[i, 863], y, z]
        if pos[i] < 0:
            raise ArithmeticError("missing suffix table")
    return key, pos


@njit
def _cut(prefix, order, first, last, u, v, m, k):
    total = 0
    budget = m // 2000
    for j in range(len(order[last])):
        bit, up, ones, head, shift = order[last, j]
        if up > u or ones > v:
            continue
        mantissa, exponent = prefix[first, bit, u - up, v - ones]
        if not mantissa:
            continue
        gap = k - exponent - shift
        if gap < -1:
            raise ArithmeticError("exponent range")
        if gap < 60:
            prod = mantissa * head
            total += prod >> gap if gap >= 0 else prod << (-gap)
        if total > budget:
            return j
        if _upper(total, j + 1) > budget:
            return -1
    raise ArithmeticError("no crossing block")


def planned(x):
    prefix, order, labels = plan_tables()
    keys, pos = _queries(x, labels)
    unique, inverse = np.unique(keys, return_inverse=True)
    cuts = np.full(len(unique), -1, np.int32)
    for j, key in enumerate(map(int, unique)):
        first, last, u, v = key >> 23, (key >> 22) & 1, (key >> 11) & 2047, key & 2047
        if u <= 128 and v <= 432:
            m, k = _head(_size(first, last, _table(1055, first, last, u, v)), 60)
            cuts[j] = _cut(prefix, order, first, last, u, v, m, k)
    threshold = cuts[inverse]
    hits = np.zeros((len(x), 720), np.bool_)
    hits[:, 335] = pos < threshold
    for i in np.flatnonzero(threshold < 0):
        hits[i, 335] = terminal_rank(x[i, :1056], 192, P, Q).p <= LEVEL
    return hits, None, {"classes": len(unique), "exact_paths": int((threshold < 0).sum())}


@njit
def _decide(offsets, ticks, hits, planned_mode):
    """First qualifying release per gate. Read all independent native histories."""
    out = np.zeros((len(hits), 7), np.uint16)
    for i in range(len(hits)):
        for t in range(720):
            if hits[i, t]:
                out[i, 0] = t + 1
                break
        for d in range(5):
            for p in range(offsets[i * 5 + d], offsets[i * 5 + d + 1]):
                t = ticks[p]
                if planned_mode:
                    if t < 145 or t > 336:
                        continue
                    t = 336
                if hits[i, t - 1]:
                    out[i, d + 2] = t
                    if out[i, 1] == 0 or t < out[i, 1]:
                        out[i, 1] = t
                    break
    return out


def event_flags(offsets, ticks, i):
    flags = [[] for _ in range(720)]
    for d, name in enumerate(e.DETECTORS):
        a, b = offsets[i * 5 + d : i * 5 + d + 2]
        for t in ticks[a:b]:
            flags[int(t) - 1].append(name)
    return flags
