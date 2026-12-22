"""Exhaustive reference for one full-rate flag on a short binary Markov path.

Run from code with -m tools.markov_fiber for two exact DDM examples.
See docs/research/markov-selective/score-theory.md, §§1–2. The reference
and control lengths, detector, score and alternative are fixed in advance.
Only the prefix through the flag is supplied. Under a homogeneous first-order
null, every member of the selected class has the same probability.
"""

import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import combinations, pairwise
from math import prod
from numbers import Rational

from tools.markov_followup import _bits, _ways
from tools.markov_oracle import _fraction, _matrix
from tools.markov_selected import _counts, _ordinal

Bits = tuple[int, ...]
MAX_ENUMERATED_BITS = 10_000_000  # Work guard on the entire type before detector replay.


@dataclass(frozen=True)
class Fiber:
    """Members are full paths, including the reference. The split is fixed."""

    observed: Bits
    reference_size: int
    ordinal: int
    transitions: tuple[int, ...]
    type_size: int  # Before selection
    paths: tuple[Bits, ...]  # After selection

    @property
    def tick(self) -> int:
        return len(self.observed) - self.reference_size


def _runs(loops: int, runs: int) -> Iterator[tuple[int, ...]]:
    """Each choice of cuts gives one positive composition of loops + runs."""
    if not runs:
        if not loops:
            yield ()
        return
    length = loops + runs
    for cuts in combinations(range(1, length), runs - 1):
        yield tuple(b - a for a, b in pairwise((0, *cuts, length)))


def _type_paths(start: int, counts: tuple[int, ...]) -> Iterator[Bits]:
    """Enumerate C0 for a realizable table. Run order is forced by start."""
    n00, n01, n10, n11 = counts
    for zeros in _runs(n00, n10 + 1 - start):
        for ones in _runs(n11, n01 + start):
            lengths = (zeros, ones)
            path = []
            for i in range(len(zeros) + len(ones)):
                bit = (start + i) % 2
                path.extend([bit] * lengths[bit][i // 2])
            yield tuple(path)


def _fiber(ref: Bits, ctl: Bits, ordinal: Callable[[Bits], int]) -> Fiber:
    """ordinal replays from scratch and returns zero unless the final tick flags."""
    k = ordinal(ctl)
    if not k:
        raise ValueError("the last control bit must be a detector flag")
    observed = ref + ctl
    counts = tuple(_counts(observed))  # Includes the reference-to-control edge.
    n00, n01, n10, n11 = counts
    size = _ways(n00, n10 + 1 - ref[0]) * _ways(n11, n01 + ref[0])
    if size * len(observed) > MAX_ENUMERATED_BITS:
        raise ValueError(f"type too large for exhaustive replay ({size} paths of length {len(observed)})")
    paths = tuple(x for x in _type_paths(ref[0], counts) if ordinal(x[len(ref) :]) == k)
    return Fiber(observed, len(ref), k, counts, size, paths)


def flag_fiber(reference: Iterable[int], control: Iterable[int], *, detector: str) -> Fiber:
    """Condition only on the first bit, pooled transitions and tau_k = t.

    The River instance starts at control tick 1 on every candidate. It sees
    every control bit and performs its own resets. Earlier flag times, the
    reference endpoint and the early control can all change.
    """
    ref = _bits(reference, "reference")
    ctl = _bits(control, "control")
    return _fiber(ref, ctl, lambda bits: _ordinal(bits, detector))


@dataclass(frozen=True)
class Change:
    """Simple alternative. Each pair is (probability of 1 after 0, after 1).

    The first changed edge ENDS at one-based control tick 'tick'. A flag
    before the change sees no changed edges. All probabilities are exact.
    """

    tick: int
    before: tuple[Rational, Rational]
    after: tuple[Rational, Rational]

    @classmethod
    def stationary(cls, tick: int, pi0: Rational, pi1: Rational, rho: Rational) -> "Change":
        """Common persistence and two stationary targets, with no restart."""
        pi0, pi1, rho = map(_fraction, (pi0, pi1, rho))
        if not 0 < pi0 < pi1 < 1 or not 0 <= rho < 1:
            raise ValueError("require 0 < pi0 < pi1 < 1 and 0 <= rho < 1")
        return cls(tick, _matrix(pi0, rho)[1::2], _matrix(pi1, rho)[1::2])

    def ratios(self) -> tuple[Fraction, ...]:
        if type(self.tick) is not int or self.tick < 1:
            raise ValueError("change tick must be a positive integer")
        p, r = map(_fraction, self.before)
        q, s = map(_fraction, self.after)
        if not all(0 < x < 1 for x in (p, r, q, s)):
            raise ValueError("transition probabilities must be strictly between zero and one")
        return (1 - q) / (1 - p), q / p, (1 - s) / (1 - r), s / r


@dataclass(frozen=True)
class Rank:
    """Inclusive p and its attainable minimum. Size and power are conditional."""

    p: Fraction
    minimum: Fraction
    top_ties: int
    scores: int
    size: Fraction
    power: Fraction


@dataclass(frozen=True)
class Analysis:
    level: Fraction
    width: int
    errors: Rank
    likelihood: Rank
    np_power: Fraction


def _rank(scores, observed, weights, level):
    hist = Counter(scores)
    total = len(scores)
    tail = 0
    rejected = set()
    for value in sorted(hist, reverse=True):
        tail += hist[value]
        if tail <= level * total:
            rejected.add(value)
        if value == observed:
            p = Fraction(tail, total)
    ties = hist[max(hist)]
    size = Fraction(sum(hist[value] for value in rejected), total)
    power = sum(w for value, w in zip(scores, weights, strict=True) if value in rejected) / sum(weights)
    return Rank(p, Fraction(ties, total), ties, len(hist), size, power)


def analyze(fiber: Fiber, *, change: Change, width: int, level: Rational | None = None) -> Analysis:
    """Compare two inclusive ranks to the randomized conditional NP ceiling.

    Default q = 0.05 / (100 k(k+1)) for one predeclared detector and score.
    The two ranks are separate diagnostics, not a joint decision rule.
    Given the type, the common null path mass cancels. Under the alternative
    each path has weight prod((Q_ij/P_ij)**D_ij) divided by the sum over
    the selected paths. No probability of receiving a flag is included.
    """
    if type(width) is not int or width < 1:
        raise ValueError("width must be a positive integer")
    width = min(width, fiber.tick)
    k = fiber.ordinal
    q = Fraction(1, 2000 * k * (k + 1)) if level is None else _fraction(level)
    if not 0 <= q <= 1:
        raise ValueError("level must be in [0, 1]")
    ratios = change.ratios()
    left = fiber.reference_size + change.tick - 2

    def weight(path):
        counts = _counts(path[left:])
        return prod(r**n for r, n in zip(ratios, counts, strict=True))

    weights = [weight(x) for x in fiber.paths]
    errors = [sum(x[-width:]) for x in fiber.paths]
    obs = fiber.paths.index(fiber.observed)
    # Each path costs 1/M under H0. Take the largest weights first, with
    # any remaining fraction spent at the next weight. Equal weights yield
    # the same power as uniform randomization over the entire boundary tie.
    ordered = sorted(weights, reverse=True)
    budget = q * len(ordered)
    full = int(budget)
    benefit = sum(ordered[:full])
    if budget > full:
        benefit += (budget - full) * ordered[full]
    return Analysis(
        q,
        width,
        _rank(errors, errors[obs], weights, q),
        _rank(weights, weights[obs], weights, q),
        benefit / sum(ordered),
    )


def main():
    """Two predetermined changes at the same second DDM flag."""
    control = (0,) * 31 + (1,) + (0,) * 32 + (1,)
    fiber = flag_fiber((0,), control, detector="ddm")
    rows = []
    for tick in (35, 33):
        change = Change.stationary(tick, Fraction(3, 20), Fraction(9, 20), Fraction(3, 5))
        result = analyze(fiber, change=change, width=fiber.tick - tick + 1)
        rows.append(dict(change=asdict(change), **asdict(result)))
    print(
        json.dumps(
            {
                "scope": "conditional_on_this_flag_and_type",
                "detector": "ddm",
                "reference": "0",
                "control": "".join(map(str, control)),
                "tick": fiber.tick,
                "ordinal": fiber.ordinal,
                "transitions": fiber.transitions,
                "type_size": fiber.type_size,
                "selected_paths": len(fiber.paths),
                "rows": rows,
            },
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
