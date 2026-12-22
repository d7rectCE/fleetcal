"""Exact full-rate selective rank for a short suffix of a binary Markov path.

This is a research reference implementation, independent of the installed
fleetcal.monitor command. No randomization, plug-in transition estimates or
asymptotic approximations. The observation grid and the width must be fixed
before monitoring. See docs/research/markov-selective/method.md.
"""

from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise, product

from fleetcal.native import _river_detector
from tools.markov_followup import _bits, _ways

MAX_WIDTH = 16  # Resource limit of this exhaustive implementation, not a statistical assumption.


@dataclass(frozen=True)
class SelectedRank:
    p: Fraction
    minimum: Fraction
    scores: int
    suffixes: int
    paths: int
    width: int


def _counts(bits):
    result = [0] * 4
    for a, b in pairwise(bits):
        result[2 * a + b] += 1
    return result


def _rank(
    reference: tuple[int, ...], control: tuple[int, ...], width: int, selected: Callable[[tuple[int, ...]], bool]
) -> SelectedRank:
    """Condition on prefix, boundary bits, pooled transitions and the selection.

    selected is a fixed deterministic event depending only on the control.
    It must be evaluated also on every hypothetical control. Do not select
    the suffix width using hidden outcomes or the observed p-value.
    """
    if type(width) is not int or not 1 <= width <= MAX_WIDTH:
        raise ValueError(f"width must be an integer in 1..{MAX_WIDTH}")
    if not selected(control):
        raise ValueError("the observed control does not satisfy the selection event")
    w = min(width, len(control))
    early, recent = control[:-w], control[-w:]
    start = early[-1] if early else reference[-1]
    pooled = [a + b for a, b in zip(_counts(reference), _counts((start, *recent)))]
    hist = Counter()
    suffixes = 0

    # Last control bit is forced by the total transition imbalance. Each
    # suffix represents as many full paths as compatible reference strings.
    for middle in product((0, 1), repeat=w - 1):
        segment = (*middle, recent[-1])
        edge = _counts((start, *segment))
        residual = [a - b for a, b in zip(pooled, edge)]
        if min(residual) < 0:
            continue
        n00, n01, n10, n11 = residual
        ways = _ways(n00, n10 + 1 - reference[0]) * _ways(n11, n01 + reference[0])
        if ways and selected(early + segment):
            hist[sum(segment)] += ways
            suffixes += 1

    total = sum(hist.values())
    observed = sum(recent)
    tail = sum(mass for score, mass in hist.items() if score >= observed)
    return SelectedRank(Fraction(tail, total), Fraction(hist[max(hist)], total), len(hist), suffixes, total, w)


def _ordinal(bits: tuple[int, ...], detector: str) -> int:
    state = _river_detector(detector)
    count = 0
    for bit in bits:
        state.update(bit)
        count += int(state.drift_detected)
    return count if state.drift_detected else 0


def flag_number(bits: Iterable[int], detector: str) -> int:
    """One-based ordinal at the last tick, or zero when it is not a flag."""
    return _ordinal(_bits(bits, "control"), detector)


def selected_rank(reference: Iterable[int], control: Iterable[int], *, detector: str, width: int) -> SelectedRank:
    """Rank the suffix count at this River flag, conditional on its time and ordinal.

    The concatenated trace must be homogeneous first-order binary Markov
    under H0. The detector starts fresh immediately after the reference and
    sees every control bit, including flags and resets. Supply the prefix ONLY
    through the flag being rated. No fleet or repeat correction is applied.
    """
    ref = _bits(reference, "reference")
    ctl = _bits(control, "control")
    k = _ordinal(ctl, detector)
    if not k:
        raise ValueError("the last control bit must be a detector flag")
    return _rank(ref, ctl, width, lambda path: _ordinal(path, detector) == k)
