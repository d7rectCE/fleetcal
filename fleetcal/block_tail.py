"""Exact permutation tail for a sum over an observed set of equal blocks."""

from collections import Counter
from collections.abc import Sequence
from fractions import Fraction
from math import comb
from operator import index


def _positive_counts(counts: Counter[int], width: int, cutoff: int, min_width: int) -> list[dict[int, int]]:
    """Coefficients of the truncated subset polynomial, before inserting zero blocks."""
    remaining = counts.total()
    states: list[dict[int, int]] = [{0: 1}]
    for value, multiplicity in sorted(counts.items(), key=lambda pair: pair[1]):
        if value == 0:
            continue
        remaining -= multiplicity
        limit = min(width, multiplicity, cutoff // value)
        choices = [comb(multiplicity, taken) for taken in range(limit + 1)]
        next_states: list[dict[int, int]] = [{} for _ in range(min(width + 1, len(states) + limit))]
        for used, subtotals in enumerate(states):
            least = max(0, min_width - used - remaining)
            for subtotal, ways in subtotals.items():
                most = min(limit, width - used, (cutoff - subtotal) // value)
                for taken in range(least, most + 1):
                    bucket = next_states[used + taken]
                    total = subtotal + taken * value
                    bucket[total] = bucket.get(total, 0) + ways * choices[taken]
        states = next_states

    return states


def _lower_count(
    states: list[dict[int, int]],
    zeros: list[int],
    width: int,
    cutoff: int,
) -> int:
    if cutoff < 0:
        return 0
    return sum(
        sum(ways for total, ways in states[used].items() if total <= cutoff) * zeros[width - used]
        for used in range(max(0, width - len(zeros) + 1), min(len(states), width + 1))
    )


def _fixed_lower_count(counts: Counter[int], width: int, cutoff: int) -> int:
    if cutoff < 0:
        return 0
    zeros = [comb(counts[0], k) for k in range(min(counts[0], width) + 1)]
    return _lower_count(_positive_counts(counts, width, cutoff, width), zeros, width, cutoff)


def _blocks_and_width(values: Sequence[int], width: int) -> tuple[list[int], int]:
    width = index(width)
    blocks = [index(value) for value in values]
    if not 1 <= width < len(blocks):
        raise ValueError("width must be at least one and smaller than the number of blocks")
    if min(blocks) < 0:
        raise ValueError("block sums must be nonnegative")
    return blocks, width


def tail(values: Sequence[int], width: int) -> Fraction:
    """Return the inclusive upper tail over uniform subsets of indexed blocks."""
    blocks, width = _blocks_and_width(values, width)
    n = len(blocks)

    target = sum(blocks[-width:])
    if width > n - width:
        ceiling = max(blocks)
        width = n - width
        target = width * ceiling - (sum(blocks) - target)
        blocks = [ceiling - value for value in blocks]

    counts = Counter(blocks)
    if len(counts) == 1:
        return Fraction(1)

    total = comb(n, width)
    low, high = min(counts), max(counts)
    if len(counts) == 2:
        step = high - low
        needed = (target - width * low + step - 1) // step
        return Fraction(
            sum(
                comb(counts[high], taken) * comb(counts[low], width - taken)
                for taken in range(max(needed, width - counts[low]), min(width, counts[high]) + 1)
            ),
            total,
        )

    # Pick the smaller numerical cutoff, reflecting subset sums when counting the upper tail.
    below = target - width * low - 1
    above = width * high - target
    if above < below:
        reflected = Counter({high - value: count for value, count in counts.items()})
        return Fraction(_fixed_lower_count(reflected, width, above), total)

    shifted = Counter({value - low: count for value, count in counts.items()})
    return Fraction(total - _fixed_lower_count(shifted, width, below), total)


def _best_two_values(blocks: list[int], max_width: int, high: int, high_count: int) -> tuple[Fraction, int]:
    n = len(blocks)
    low_count = n - high_count
    best = Fraction(1)
    best_width = 1
    hits = 0
    favorable = 1
    for drawn in range(max_width):
        width = drawn + 1
        # Count favorable ordered extensions, then divide by the number of
        # ways each width-subset can be reached from a smaller subset.
        extensions = favorable * (n - drawn)
        if blocks[-width] == high:
            extensions -= comb(high_count, hits) * comb(low_count, drawn - hits) * (low_count - drawn + hits)
            hits += 1
        elif hits:
            extensions += comb(high_count, hits - 1) * comb(low_count, drawn - hits + 1) * (high_count - hits + 1)
        favorable = extensions // width
        denominator = comb(n, width)
        if favorable * best.denominator < best.numerator * denominator:
            best, best_width = Fraction(favorable, denominator), width
    return best, best_width


def best_tail(values: Sequence[int], max_width: int) -> tuple[Fraction, int]:
    """Return the smallest suffix tail through max_width and its first width."""
    blocks, max_width = _blocks_and_width(values, max_width)
    n = len(blocks)
    counts = Counter(blocks)
    if len(counts) == 1:
        return Fraction(1), 1
    if len(counts) == 2:
        high = max(counts)
        return _best_two_values(blocks, max_width, high, counts[high])

    low = min(counts)
    shifted = Counter({value - low: count for value, count in counts.items()})
    full_sum = sum(blocks) - n * low
    suffix_sum = 0
    queries = []
    for width in range(1, max_width + 1):
        suffix_sum += blocks[-width] - low
        complement = width > n - width
        if complement:
            queries.append((n - width, full_sum - suffix_sum, True))
        else:
            queries.append((width, suffix_sum - 1, False))

    widest = min(max_width, n // 2)
    cutoff = max(0, max(limit for _, limit, _ in queries))
    states = _positive_counts(shifted, widest, cutoff, 1)
    zeros = [comb(shifted[0], k) for k in range(min(shifted[0], widest) + 1)]
    best = Fraction(1)
    best_width = 1
    for width, (subset_width, limit, complement) in enumerate(queries, 1):
        denominator = comb(n, subset_width)
        lower = _lower_count(states, zeros, subset_width, limit)
        favorable = lower if complement else denominator - lower
        if favorable * best.denominator < best.numerator * denominator:
            best, best_width = Fraction(favorable, denominator), width
    return best, best_width
