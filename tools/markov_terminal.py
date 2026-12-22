"""Exact terminal rank on a fixed split of a binary Markov path.

Pass positive, preassigned rational (P01, P11) pairs. The suffix length is
in edges, including the first changed transition. Only the initial state
and pooled counts are conditioned on. This is not a rank conditional on a
detector firing, nor a correction for choosing the split from the path.
"""

from collections import defaultdict
from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from fractions import Fraction
from itertools import pairwise
from math import lcm, prod
from numbers import Integral
from operator import index
from typing import NamedTuple

from tools.markov_followup import _bit, _bits, _ways
from tools.markov_oracle import _fraction


class TerminalRank(NamedTuple):
    p: Fraction
    score: Fraction
    paths: int
    upper_paths: int
    tied_paths: int
    by_boundary: tuple[int, int]


class Block(NamedTuple):
    score: Fraction
    paths: int


class ClassPowers(NamedTuple):
    """Probabilities conditional on the terminal class under the alternative."""

    inclusive: Fraction
    randomized: Fraction


def _ordered(values, length, name):
    if isinstance(values, (str, bytes, Mapping, AbstractSet)) or hasattr(values, "mask"):
        raise TypeError(f"{name} must be an ordered sequence")
    row = tuple(values)
    if len(row) != length:
        raise ValueError(f"{name} requires {length} entries")
    return row


def _counts(values):
    row = _ordered(values, 4, "counts")
    if any(isinstance(v, bool) or not isinstance(v, Integral) or v < 0 for v in row):
        raise ValueError("counts must be nonnegative integers in 00,01,10,11 order")
    return tuple(map(index, row))


def _matrix(pair):
    up, stay = map(_fraction, _ordered(pair, 2, "matrix"))
    if not (0 < up < 1 and 0 < stay < 1):
        raise ValueError("both transition probabilities must be strictly between zero and one")
    return 1 - up, up, 1 - stay, stay


def _size(start, end, counts):
    a, u, v, z = counts
    if min(counts) < 0 or start + u - v != end:
        return 0
    return _ways(a, v + 1 - start) * _ways(z, u + start)


def _table(n, start, end, up, loops):
    down = up + start - end
    return n - up - down - loops, up, down, loops


def _difference(total, suffix):
    return tuple(x - y for x, y in zip(total, suffix, strict=True))


def _check_class(first, total, d):
    first = _bit(first, "start")
    total = _counts(total)
    last = first + total[1] - total[2]
    if last not in (0, 1) or not _size(first, last, total):
        raise ValueError("unrealizable pooled path")
    if isinstance(d, bool) or not isinstance(d, Integral) or not 1 <= d <= sum(total):
        raise ValueError("the suffix must contain 1..n transitions")
    return first, last, total, index(d)


def _scores(p, q, d):
    ratios = [b / a for a, b in zip(_matrix(p), _matrix(q), strict=True)]
    scale = lcm(*(r.denominator for r in ratios))
    # A single common denominator avoids all inexact tie/sort decisions.
    return [[int(scale * r) ** j for j in range(d + 1)] for r in ratios], scale**d


def _product(powers, counts):
    return prod(a[j] for a, j in zip(powers, counts, strict=True))


def _suffixes(d, last):
    for b in (0, 1):
        for up in range(max(0, last - b), (d + last - b) // 2 + 1):
            for ones in range(d - 2 * up - b + last + 1):
                suffix = _table(d, b, last, up, ones)
                ways = _size(b, last, suffix)
                if ways:
                    yield b, suffix, ways


def _parts(first, last, total, d, powers):
    for b, suffix, ways in _suffixes(d, last):
        weight = ways * _size(first, b, _difference(total, suffix))
        if weight:
            yield b, _product(powers, suffix), weight


def terminal_rank_counts(first, total, suffix, p, q) -> TerminalRank:
    """Rank using only the initial bit and total and suffix 00,01,10,11 counts.

    Both endpoints and the observed cut bit follow by flow balance. Validate
    existence of the two observed pieces before considering other cut bits.
    """
    suffix = _counts(suffix)
    first, last, total, d = _check_class(first, total, sum(suffix))
    b = last - suffix[1] + suffix[2]
    if b not in (0, 1) or not _size(b, last, suffix) or not _size(first, b, _difference(total, suffix)):
        raise ValueError("incompatible suffix")
    powers, scale = _scores(p, q, d)
    observed = _product(powers, suffix)
    by_boundary = [0, 0]
    upper = ties = 0
    for bit, score, weight in _parts(first, last, total, d, powers):
        by_boundary[bit] += weight
        if score >= observed:
            upper += weight
        if score == observed:
            ties += weight
    size = _size(first, last, total)
    if sum(by_boundary) != size or not ties:
        raise ArithmeticError("lost conditional mass")
    return TerminalRank(Fraction(upper, size), Fraction(observed, scale), size, upper, ties, tuple(by_boundary))


def terminal_rank(path, d, p, q) -> TerminalRank:
    """Inclusive p-value and counts from a nonempty binary path with n edges."""
    x = _bits(path, "path")
    if isinstance(d, bool) or not isinstance(d, Integral) or not 1 <= d < len(x):
        raise ValueError("the suffix must contain 1..n transitions")
    split = len(x) - index(d)
    total, suffix = [0] * 4, [0] * 4
    for j, (a, b) in enumerate(pairwise(x), 1):
        total[2 * a + b] += 1
        if j >= split:
            suffix[2 * a + b] += 1
    return terminal_rank_counts(x[0], total, suffix, p, q)


def terminal_blocks(first, total, d, p, q) -> tuple[Block, ...]:
    """Descending exact likelihood ratio blocks, merging ties across tables."""
    first, last, total, d = _check_class(first, total, d)
    powers, scale = _scores(p, q, d)
    weights = defaultdict(int)
    for _, score, size in _parts(first, last, total, d, powers):
        weights[score] += size
    if sum(weights.values()) != _size(first, last, total):
        raise ArithmeticError("lost conditional mass")
    return tuple(Block(Fraction(score, scale), weights[score]) for score in sorted(weights, reverse=True))


def class_powers(first, total, d, p, q, levels) -> tuple[ClassPowers, ...]:
    """Conditional power when p and q are the actual pre/post-change matrices."""
    blocks = terminal_blocks(first, total, d, p, q)
    size = sum(w for _, w in blocks)
    mass = sum(r * w for r, w in blocks)
    result = []
    for level in levels:
        limit = _fraction(level) * size
        if not 0 <= limit <= size:
            raise ValueError("invalid level")
        before = 0
        accepted = partial = Fraction(0)
        for r, w in blocks:
            if before + w > limit:
                partial = r * (limit - before)
                break
            before += w
            accepted += r * w
        result.append(ClassPowers(accepted / mass, (accepted + partial) / mass))
    return tuple(result)
