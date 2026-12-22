"""Exact path mixtures and inclusive planned ranks for binary Markov chains."""

from fractions import Fraction
from math import comb, isqrt

from ._markov_exact import _ways

Counts = tuple[int, int, int, int]


def _divide(top: int, bottom: int) -> int:
    result, remainder = divmod(top, bottom)
    if remainder:
        raise ArithmeticError("nonintegral scaled path mass")
    return result


def _row(u: int, v: int) -> int:
    """4**(u+v) times the Jeffreys probability of a particular order."""
    return _divide(comb(2 * u, u) * comb(2 * v, v), comb(u + v, u))


def weight(counts: Counts) -> int:
    return _row(counts[0], counts[1]) * _row(counts[2], counts[3])


def advance(counts: Counts, full: int, prefixes: list[Counts], active: list[int], edge: int) -> tuple[int, list[int]]:
    """Append one transition to the common path and to every active split.

    Before the edge, split s has suffix counts counts - prefixes[s-1].
    The entering edge of the newly activated split has predictive mass 1/2.
    All returned weights use the same denominator 4**(number of edges).
    """
    base = edge & 2
    numerator = 4 * counts[edge] + 2
    denominator = counts[base] + counts[base + 1] + 1
    updated = [
        _divide(w * (numerator - 4 * prefix[edge]), denominator - prefix[base] - prefix[base + 1])
        for prefix, w in zip(prefixes, active, strict=True)
    ]
    updated.append(2 * full)
    return _divide(full * numerator, denominator), updated


def _options(changes: int, runs: int, low: int, high: int) -> list[tuple[int, int]]:
    """C(loop count, changes) and number of loop allocations in this row.

    Hold changes fixed across one diagonal of the suffix table. Empty
    rows have one allocation for zero loops and none for positive loops.
    """
    score = _row(low, changes)
    ways = _ways(low, runs)
    values = [(score, ways)]
    for loops in range(low, high):
        score = _divide(score * (4 * loops + 2), loops + changes + 1)
        ways = ways * (loops + runs) // (loops + 1)
        values.append((score, ways))
    return values


def rank(first: int, last: int, total: Counts, suffix: Counts) -> Fraction:
    """Exact inclusive upper tail at fixed initial bit and pooled transitions."""
    n00, n01, n10, n11 = total
    prefix = tuple(a - b for a, b in zip(total, suffix, strict=True))
    observed = weight(prefix) * weight(suffix)
    d = sum(suffix)
    size = _ways(n00, n10 + 1 - first) * _ways(n11, n01 + first)
    upper = mass = 0
    for bit in (0, 1):
        diff = bit - last
        for up in range(max(0, -diff), min(n01, n10 - diff, (d - diff) // 2) + 1):
            down = up + diff
            loops = d - up - down
            low = max(0, loops - n00)
            high = min(loops, n11)
            if low > high:
                continue
            # As the number of suffix 11 loops increases, both the
            # suffix 00 and prefix 11 loop counts decrease.
            pre0 = _options(n01 - up, n10 - down + 1 - first, n00 - loops + low, n00 - loops + high)
            pre1 = _options(n10 - down, n01 - up + first, n11 - high, n11 - low)
            post0 = _options(up, down + 1 - bit, loops - high, loops - low)
            post1 = _options(down, up + bit, low, high)
            for (a, i), (b, j), (c, k), (f, l) in zip(pre0, reversed(pre1), reversed(post0), post1, strict=True):
                count = i * j * k * l
                mass += count
                if count and a * b * c * f >= observed:
                    upper += count
    if mass != size or not 0 < upper <= size:
        raise ArithmeticError("incomplete terminal class")
    return Fraction(upper, size)


def planned(first: int, last: int, total: Counts, before: Counts) -> Fraction:
    """Reallocate level only in B (at most three exits from the initial state)."""
    n = sum(before)
    suffix = tuple(a - b for a, b in zip(total, before, strict=True))
    if n < 2 or total[1 + first] > 3:
        return rank(first, last, total, suffix)
    denominator = n + 2 * isqrt(comb(n, 2))
    # Exactly one exit and no return fixes the order. The loop counts
    # then determine whether that exit was precisely at the planned cut.
    straight = (n, 1, 0, sum(suffix) - 1)
    if total == (straight[::-1] if first else straight):
        return Fraction(1, denominator)
    r = rank(first, last, total, suffix)
    return (1 + (denominator - 1) * r) / denominator
