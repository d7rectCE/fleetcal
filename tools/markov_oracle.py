"""Exact Neyman–Pearson ceiling for a known binary Markov change.

The local test observes X0 and d transitions. X0 is Bernoulli(pi0) under
both laws. Only under H1, the first and all later transitions use P1.
The level is the marginal null rejection probability for this whole window.
Both transition matrices, the change time and the direction are known.
"""

import json
import sys
from bisect import bisect_right
from collections.abc import Iterable
from fractions import Fraction
from heapq import merge
from itertools import groupby, pairwise
from math import lcm
from numbers import Rational
from operator import index, itemgetter


def _fraction(value):
    if isinstance(value, bool) or not isinstance(value, Rational):
        raise TypeError("use exact rational inputs, such as Fraction(3, 20)")
    # Fraction(value) can retain fixed-width NumPy components and overflow.
    return Fraction(index(value.numerator), index(value.denominator))


def _matrix(pi, rho):
    p01 = pi * (1 - rho)
    p10 = (1 - pi) * (1 - rho)
    return 1 - p01, p01, p10, 1 - p10


def _ordered_types(steps, p0, p1):
    """Yield every (order, N01, N10, N11) in nonincreasing LR order.

    The LR up to a common factor is A^u B^v T^l. There are only O(d)
    possible (u,v) since |u-v| <= 1. Factor the row base as T^j f,
    1 <= f < T. Then (l+j, rank(f)) gives an exact integer sort key.
    No logarithms or floating-point tie decisions are needed.
    """
    lr = [b / a for a, b in zip(p0, p1)]
    a, b, t = (x / lr[0] for x in lr[1:])
    assert t > 1
    bases = []
    base = Fraction(1)
    for r in range(steps // 2 + 1):
        bases.append((base, r, r))
        if 2 * r < steps:
            bases.append((base * a, r + 1, r))
            bases.append((base * b, r, r + 1))
        base *= a * b
    bases.sort()
    grid = [t**j for j in range(steps + 2)]
    pivot, exponent = bases[0][0], 0
    rows = []
    for base, u, v in bases:
        shift = bisect_right(grid, base / pivot) - 1
        # A gap >= T^(d+1) puts this entire row past all previous rows.
        # Start a new scale there, even when T is extremely close to one.
        pivot = base if shift > steps else pivot * grid[shift]
        exponent += shift
        rows.append((exponent, base / pivot, u, v))
    ranks = {f: i for i, f in enumerate(sorted({row[1] for row in rows}))}

    def row_stream(j, f, u, v):
        rank = ranks[f]
        for loops in range(steps - u - v, -1, -1):
            yield (j + loops, rank), u, v, loops

    yield from merge(*(row_stream(*row) for row in rows), reverse=True)


def _weights(matrix, steps):
    denominator = lcm(*(p.denominator for p in matrix))
    cells = [int(p * denominator) for p in matrix]
    return denominator**steps, [[cell**k for k in range(steps + 1)] for cell in cells]


def _strata(steps, pi0, p0, p1):
    """Each yielded integer pair represents a full tied LR stratum."""
    d0, null = _weights(p0, steps)
    d1, alt = _weights(p1, steps)
    prior = pi0.denominator
    start1 = pi0.numerator
    start0 = prior - start1
    yield prior * d0, prior * d1

    # Distribute self-transitions over runs. For start i the number of
    # zero runs is v + 1 - i and of one runs is u + i. The endpoint must
    # equal i + u - v. A missing state may have no self-transitions.
    choose = [[1]]
    for _ in range(steps):
        row = choose[-1]
        choose.append([1, *(a + b for a, b in pairwise(row)), 1])

    def ways(loops, runs):
        return choose[loops + runs - 1][runs - 1] if runs else int(loops == 0)

    for _, tied in groupby(_ordered_types(steps, p0, p1), key=itemgetter(0)):
        mass0 = mass1 = 0
        for _, u, v, l11 in tied:
            l00 = steps - u - v - l11
            weight = 0
            if u >= v:
                weight += start0 * ways(l00, v + 1) * ways(l11, u)
            if u <= v:
                weight += start1 * ways(l00, v) * ways(l11, u + 1)
            if weight:
                mass0 += weight * null[0][l00] * null[1][u] * null[2][v] * null[3][l11]
                mass1 += weight * alt[0][l00] * alt[1][u] * alt[2][v] * alt[3][l11]
        if mass0:
            yield mass0, mass1


def powers(steps: int, pi0: Rational, pi1: Rational, rho: Rational, levels: Iterable[Rational]) -> tuple[Fraction, ...]:
    """Optimal randomized powers for multiple levels, preserving input order."""
    if type(steps) is not int or steps < 0:
        raise ValueError("steps must be a nonnegative integer")
    pi0, pi1, rho = map(_fraction, (pi0, pi1, rho))
    if not 0 < pi0 < pi1 < 1 or not 0 <= rho < 1:
        raise ValueError("require 0 < pi0 < pi1 < 1 and 0 <= rho < 1 common to both laws")
    levels = tuple(map(_fraction, levels))
    if not all(0 <= q <= 1 for q in levels):
        raise ValueError("levels must be probabilities")
    if not levels:
        return ()
    masses = _strata(steps, pi0, _matrix(pi0, rho), _matrix(pi1, rho))
    den0, den1 = next(masses)
    used = hits = 0
    result = {}
    pending = sorted(set(levels), reverse=True)
    for size, benefit in masses:
        while pending:
            q = pending[-1]
            remaining = q.numerator * den0 - q.denominator * used
            full = q.denominator * size
            if remaining > full:
                break
            # Use exactly remaining/full of the boundary stratum.
            result[pending.pop()] = Fraction(hits * full + benefit * remaining, den1 * full)
        used += size
        hits += benefit
        if not pending:
            return tuple(result[q] for q in levels)
    raise ArithmeticError("null mass did not reach the requested level")


def power(steps: int, pi0: Rational, pi1: Rational, rho: Rational, level: Rational) -> Fraction:
    """Optimal power at one local marginal size, with a known change time."""
    return powers(steps, pi0, pi1, rho, (level,))[0]


def _upper(value, places=10):
    scale = 10**places
    n = (value.numerator * scale + value.denominator - 1) // value.denominator
    return f"{n // scale}.{n % scale:0{places}d}"


def main():
    pi0 = Fraction(3, 20)
    levels = Fraction(1, 2000), Fraction(1, 4000)
    rows = []
    for d in (192, 576):
        for rho in (0, Fraction(3, 5)):
            for pi1 in (Fraction(1, 4), Fraction(9, 20)):
                scenario = {"steps": d, "pi0": str(pi0), "pi1": str(pi1), "rho": str(rho)}
                values = powers(d, pi0, pi1, rho, levels)
                for q, value in zip(levels, values):
                    rows.append(dict(scenario, level=str(q), power_upper=_upper(value)))
                print(json.dumps(dict(scenario, status="complete", rows=len(rows))), file=sys.stderr, flush=True)
    print(
        json.dumps(
            {
                "status": "complete",
                "scope": "Known change at X0 -> X1, X0 ~ Bernoulli(pi0) under both laws, full local window.",
                "level": "Marginal null rejection probability for the whole window.",
                "power_upper": "Randomized Neyman-Pearson power rounded upward to 10 decimal places.",
                "rows": rows,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
