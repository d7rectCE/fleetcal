"""Exact post-flag confirmation for a binary, time-homogeneous Markov chain."""

from collections.abc import Iterable, Mapping
from collections.abc import Set as AbstractSet
from fractions import Fraction
from itertools import pairwise
from math import comb
from numbers import Integral
from operator import index
from typing import NamedTuple


class ConditionalRank(NamedTuple):
    p: Fraction
    minimum: Fraction
    scores: int


def _bit(value: int, name: str) -> int:
    if not isinstance(value, Integral) or value not in (0, 1):
        raise ValueError(f"{name} must contain only integer bits 0 or 1")
    return index(value)


def _bits(values: Iterable[int], name: str) -> tuple[int, ...]:
    if isinstance(values, (str, Mapping, AbstractSet)) or hasattr(values, "mask") or not isinstance(values, Iterable):
        raise TypeError(f"{name} must be an ordered sequence of bits")
    bits = tuple(_bit(value, name) for value in values)
    if not bits:
        raise ValueError(f"{name} must be nonempty")
    return bits


def _ways(loops: int, runs: int) -> int:
    """Distribute self-transitions among the nonempty runs of one state."""
    return comb(loops + runs - 1, runs - 1) if runs else int(loops == 0)


def followup_rank(reference: Iterable[int], flag_bit: int, future: Iterable[int]) -> ConditionalRank:
    """Return a one-sided conditional p-value for excess errors AFTER a flag.

    The nonempty reference contains both endpoints. The flag bit is the last
    observation at the signal. Pass exactly h >= 1 consecutive NEW bits in
    future, excluding the flag itself. This is a delayed test, issued at t+h.

    Under the null the entire timeline is a homogeneous first-order binary
    Markov chain. Reserve the reference before monitoring. Choose the flag and
    h using only the monitored prefix through t, never the reference interior,
    later observations or other correlated streams. Observe the planned window
    in full. Repeated tests require separate multiplicity control.

    Condition on the reference endpoints, the monitored prefix, the future
    endpoint and the four pooled transition counts. Pool the reference's
    INTERNAL edges and the h edges starting from flag_bit. The intervening
    edges are fixed. Every compatible pair of paths then has identical null
    probability regardless of unknown transition rates. The inclusive upper
    tail counts paths, not distinct transition tables. Validity averages over
    the reference interior; it is not conditional on an entire fixed reference.
    """
    ref = _bits(reference, "reference")
    flag = _bit(flag_bit, "flag_bit")
    new = _bits(future, "future")
    observed = sum(new)

    counts = [0] * 4
    for path in (ref, (flag, *new)):
        for a, b in pairwise(path):
            counts[2 * a + b] += 1
    n00, n01, n10, n11 = counts

    # In the future segment, #10 - #01 = start - end. The same relation
    # automatically holds for the residual reference counts. Once #01 and
    # #11 are known, the other counts follow from balance and length.
    difference = flag - new[-1]
    h = len(new)
    mass = [0] * (h + 1)
    max_up = min(n01, n10 - difference, (h - difference) // 2)
    for up in range(max(0, -difference), max_up + 1):
        down = up + difference
        loops = h - up - down
        future_zeros, future_ones = down + 1 - flag, up + flag
        ref_zeros, ref_ones = n10 - down + 1 - ref[0], n01 - up + ref[0]
        for ones in range(max(0, loops - n00), min(loops, n11) + 1):
            zeros = loops - ones
            ways = (
                _ways(zeros, future_zeros)
                * _ways(ones, future_ones)
                * _ways(n00 - zeros, ref_zeros)
                * _ways(n11 - ones, ref_ones)
            )
            mass[up + ones] += ways
    total = sum(mass)
    positive = [n for n in mass if n]
    return ConditionalRank(Fraction(sum(mass[observed:]), total), Fraction(positive[-1], total), len(positive))


def followup_tail(reference: Iterable[int], flag_bit: int, future: Iterable[int]) -> Fraction:
    """Only the p-value. See followup_rank for the conditioning and required inputs."""
    return followup_rank(reference, flag_bit, future).p
