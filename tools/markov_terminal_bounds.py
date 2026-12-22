"""Deterministic integer enclosures for the four fixed terminal budgets.

SCALE units per unit alternative probability. Count mantissas and lower
probability masses are integers, including in the compiled inner loop.
Neither a floating-point threshold nor an approximate sort is used.
"""

import itertools
from fractions import Fraction as F
from time import perf_counter

import numpy as np
from numba import njit

from tools.markov_terminal import (
    _difference,
    _product,
    _scores,
    _size,
    _suffixes,
    _table,
)

P = (F(3, 50), F(33, 50))
Q = (F(9, 50), F(39, 50))
OLD = (47, 3, 17, 33)
NEW = (41, 9, 11, 39)
INITIAL = (17, 3)
INV = (16000, 8000, 4000, 2000)
SCALE = 1 << 60
MASK = (1 << 30) - 1


def _head(count, bits):
    shift = count.bit_length() - bits
    return (count >> shift if shift >= 0 else count << -shift), shift


def _products(row, n):
    return [[x**i for i in range(n + 1)] for x in row]


def _prefix(first, m, umax, vmax):
    a = np.zeros((2, umax + 1, vmax + 1, 3), np.int64)
    powers = _products(OLD, m)
    den = 20 * 50**m
    for b in (0, 1):
        for u in range(umax + 1):
            for v in range(vmax + 1):
                counts = _table(m, first, b, u, v)
                ways = _size(first, b, counts)
                if ways:
                    prob = (SCALE * INITIAL[first] * ways * _product(powers, counts)) // den
                    a[b, u, v] = (*_head(ways, 30), prob)
    return a


def _ordered(last, d):
    scores, scale = _scores(P, Q, d)
    new = _products(NEW, d)
    ordered = []
    for b, counts, w in _suffixes(d, last):
        score = _product(scores, counts)
        prob = SCALE * w * _product(new, counts) // (50**d)
        ordered.append((score, b, counts, w, prob))
    ordered.sort(reverse=True)
    # Only for the frozen alternative: primes 41,17,13 independently
    # identify D00,D10,D11. Paths within a table stay tied.
    if any(left[0] == right[0] for left, right in itertools.pairwise(ordered)):
        raise ArithmeticError("this accelerator requires distinct table scores")
    a = np.array([(b, c[1], c[3], *_head(w, 30), p) for _, b, c, w, p in ordered], np.int64)
    return a, ordered, scale


@njit(inline="always")
def _lower_product(a, b):
    # For L=2^30, floor((a_hi*b_lo+a_lo*b_hi)/L)+a_hi*b_hi
    # discards a nonnegative remainder <2. Cross sum <2^61.
    x, y = a >> 30, b >> 30
    return x * y + ((x * (b & MASK) + y * (a & MASK)) >> 30)


@njit(inline="always")
def _upper(value, terms):
    # Each head has relative deficit <2^-29. Undo both truncations
    # after adding one unit per right-shifted product.
    t = value + terms
    return t + 1 + (t >> 27)


@njit
def _scan(prefix, suffix, states, inverses):
    """For each state store conservative counts on the four boundary tables."""
    k = len(inverses)
    out = np.zeros((len(states), k, 5), np.int64)
    covered = np.zeros(len(states), np.int64)
    unresolved = np.zeros(len(states), np.bool_)
    for j in range(len(states)):
        u, v, mantissa, exponent = states[j]
        size = mass = z = 0
        for r in range(len(suffix)):
            b = suffix[r, 0]
            uu = u - suffix[r, 1]
            vv = v - suffix[r, 2]
            if uu < 0 or vv < 0:
                continue
            head = prefix[b, uu, vv, 0]
            if head == 0:
                continue
            diff = exponent - prefix[b, uu, vv, 1] - suffix[r, 4]
            product = head * suffix[r, 3]
            # In exact arithmetic W <= M, so the scaled product is
            # below 2^60. Its mantissa product is at least 2^58.
            if diff < -1:
                raise ArithmeticError("invalid exponent")
            count = 0 if diff >= 60 else (product >> diff if diff >= 0 else product << -diff)
            alt = _lower_product(prefix[b, uu, vv, 2], suffix[r, 5])
            after = size + count
            while z < k:
                budget = mantissa // inverses[z]
                if _upper(after, r + 1) <= budget:
                    break
                if after <= budget:
                    unresolved[j] = True
                    z = k
                    break
                out[j, z, 0] = mass
                out[j, z, 1] = alt
                out[j, z, 2] = size
                out[j, z, 3] = count
                out[j, z, 4] = budget
                z += 1
            size = after
            mass += alt
        if size > mantissa or _upper(size, len(suffix)) <= mantissa or z < k:
            raise ArithmeticError("class size or quota not enclosed")
        covered[j] = mass
    return out, covered, unresolved


def _limits(records, covered, nterms):
    # For a quota boundary, b<=B<=b_hi, w<=W<=w_hi,
    # budget<=M/inverse<budget+1 in the same units. Products here are
    # Python integers. Never divide by an approximated zero block.
    rank, lower, upper = [], [], []
    for current in records:
        before, a, b, w, budget = map(int, current)
        high_b = int(_upper(b, nterms))
        high_w = int(_upper(w, 1))
        take = a * max(0, budget - high_b) // high_w
        leave = a * max(0, b + w - budget - 1) // high_w
        if not (0 <= take + leave <= a and before + a <= covered):
            raise ArithmeticError("invalid randomized boundary")
        rank.append(before)
        lower.append(before + take)
        upper.append(before + a - leave)
    return rank, lower, upper


def _exact(first, last, total, ordered, scale, old_powers, inverses):
    """Integer reconstruction with full counts and common denominators."""
    size = _size(first, last, total)
    base = INITIAL[first] * _product(old_powers, total)
    den = 20 * 50 ** sum(total) * scale
    before = mass = z = 0
    rank = []
    randomized = []
    split = [0, 0]
    for score, b, counts, w, _ in ordered:
        weight = w * _size(first, b, _difference(total, counts))
        if not weight:
            continue
        while z < len(inverses) and (before + weight) * inverses[z] > size:
            k = inverses[z]
            rank.append(mass * base)
            randomized.append((mass * k + (size - k * before) * score) * base)
            z += 1
        mass += score * weight
        split[b] += weight
        before += weight
    if sum(split) != size or z != len(inverses):
        raise ArithmeticError("exact decomposition")
    return mass * base, den, rank, randomized, split


def _fallback(exact, inverses):
    mass, den, rank, randomized, _ = exact
    # Sacrifice one unit for the independent rounding of each power.
    covered = max(0, SCALE * mass // den - 1)
    full = [min(covered, SCALE * r // den) for r in rank]
    oracle = [min(covered, SCALE * r // (den * k)) for r, k in zip(randomized, inverses, strict=True)]
    return covered, (full, oracle, oracle)


def _check_exact(exact, covered, limits, inverses):
    mass, den, rank, randomized, _ = exact
    full, low, high = limits
    for j, k in enumerate(inverses):
        if not (full[j] * den <= rank[j] * SCALE and (covered - full[j]) * den <= (mass - rank[j]) * SCALE):
            raise ArithmeticError("wrong rank boundary")
        if not (
            low[j] * den * k <= randomized[j] * SCALE
            and (covered - high[j]) * den * k <= (mass * k - randomized[j]) * SCALE
        ):
            raise ArithmeticError("wrong fractional boundary")


def _states(n, first, last, umax, vmax):
    for u in range(umax + 1):
        for v in range(vmax + 1):
            size = _size(first, last, _table(n, first, last, u, v))
            if size:
                yield u, v, *_head(size, 60)


def _bounds(m, d, umax, vmax, inverses=INV, *, audit=(), stop=lambda: None):
    """No normalized truncation. All missing probability remains in the upper end."""
    if not (
        m >= 0
        and d >= 1
        and umax >= 0
        and vmax >= 0
        and len(inverses)
        and all(1 < k < 2**60 for k in inverses)
        and tuple(sorted(inverses, reverse=True)) == tuple(inverses)
    ):
        raise ValueError("invalid lengths, rectangle or quotas")
    n = m + d
    old_powers = _products(OLD, n)
    suffixes = [_ordered(last, d) for last in (0, 1)]
    checked = []
    accepted = [0] * len(inverses)
    lower = accepted.copy()
    upper = accepted.copy()
    total = classes = exact_count = 0
    for first in (0, 1):
        stop()
        prefix = _prefix(first, m, umax, vmax)
        for last, (suffix, ordered, scale) in enumerate(suffixes):
            rows = np.array(list(_states(n, first, last, umax, vmax)), np.int64)
            for start in range(0, len(rows), 4096):
                stop()
                batch = rows[start : start + 4096]
                out, masses, uncertain = _scan(prefix, suffix, batch, np.array(inverses, np.int64))
                for i, row in enumerate(batch):
                    u, v = map(int, row[:2])
                    full_audit = (u, v) in audit
                    if full_audit or uncertain[i]:
                        counts = _table(n, first, last, u, v)
                        truth = _exact(first, last, counts, ordered, scale, old_powers, inverses)
                    if uncertain[i]:
                        exact_count += 1
                        covered, limits = _fallback(truth, inverses)
                    else:
                        covered = int(masses[i])
                        limits = _limits(out[i], covered, len(suffix))
                    if full_audit or uncertain[i]:
                        _check_exact(truth, covered, limits, inverses)
                        if full_audit:
                            checked.append([first, last, u, v, *map(str, truth[-1])])
                    total += covered
                    classes += 1
                    for j in range(len(inverses)):
                        accepted[j] += limits[0][j]
                        lower[j] += limits[1][j]
                        upper[j] += limits[2][j]
    residual = SCALE - total
    if residual < 0:
        raise ArithmeticError("alternative exceeds one")
    results = []
    for k, r, lo, hi in zip(inverses, accepted, lower, upper, strict=True):
        if not 0 <= r <= lo <= hi <= total:
            raise ArithmeticError("inconsistent enclosures")
        results.append({"inverse": k, "rank_units": [r, r + residual], "oracle_units": [lo, hi + residual]})
    return {
        "classes": classes,
        "coverage_units": total,
        "residual_units": residual,
        "scale": SCALE,
        "exact_fallback": exact_count,
        "exact_audit": checked,
        "suffix_types": [len(z[0]) for z in suffixes],
        "rows": results,
    }


def solve(stop=lambda: None):
    """Fixed design. The rectangle affects cost but never changes the estimand."""
    start = perf_counter()
    result = _bounds(863, 192, 128, 432, audit=((63, 146), (50, 104), (80, 200), (1, 0)), stop=stop)
    if max((row[k][1] - row[k][0]) * 10_000 for row in result["rows"] for k in ("rank_units", "oracle_units")) > SCALE:
        raise ArithmeticError("enclosure too wide")
    return result, perf_counter() - start
