"""Exact one-sided Markov scan and run scores for the short-path reference.

See docs/research/markov-selective/score-theory.md. The ordinary likelihood
scan is a score. Its calibration redoes the entire fit on EVERY path of C1.
The simple alternative is used for evaluation and the oracle only.
Run with -m tools.markov_scores to reproduce the five step-01 cases.
"""

import json
from collections.abc import Iterable
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from functools import lru_cache
from math import prod
from numbers import Rational
from typing import Literal, NamedTuple

from tools.markov_fiber import Bits, Change, Fiber, Rank, _rank, _type_paths, analyze, flag_fiber
from tools.markov_followup import _bits
from tools.markov_selected import _counts


def _mle(a: int, b: int) -> Fraction:
    """Maximum row likelihood with a zeros and b ones, including 0**0 = 1."""
    return Fraction(a**a * b**b, (a + b) ** (a + b))


@lru_cache(maxsize=16384)
def _gain(n0: int, n1: int, d0: int, d1: int) -> Fraction:
    """One row, pooled counts n and post-cut counts d. Require Q_i1 >= P_i1."""
    a, b = n0 - d0, n1 - d1
    if a * d1 <= b * d0:  # Pool on a decrease, tie, or either segment empty.
        return Fraction(1)
    return _mle(a, b) * _mle(d0, d1) / _mle(n0, n1)


def _scan(path: Bits, m: int, counts: tuple[int, ...], cuts: frozenset[int]) -> Fraction:
    n00, n01, n10, n11 = counts
    post = [0] * 4
    best = Fraction(1)
    # Move the first changed edge to the left, down to the reference boundary.
    for i in range(len(path) - 1, m - 1, -1):
        post[2 * path[i - 1] + path[i]] += 1
        if i - m + 1 in cuts:
            d00, d01, d10, d11 = post
            gain = _gain(n00, n01, d00, d01) * _gain(n10, n11, d10, d11)
            best = max(best, gain)
    return best


def _cuts(cuts: Iterable[int], tick: int) -> frozenset[int]:
    values = tuple(cuts)
    if not values or any(type(v) is not int or not 1 <= v <= tick for v in values):
        raise ValueError("cuts must be a nonempty collection of integer control ticks in 1..t")
    return frozenset(values)


def exp_glr(reference: Iterable[int], control: Iterable[int], *, cuts: Iterable[int]) -> Fraction:
    """Maximized likelihood ratio, exact even for ties between different cuts.

    A cut is the one-based ARRIVAL tick of the first changed transition.
    Fix the candidate set before inspecting the path. Both rows are fitted
    separately at the same cut. A decrease in one row cannot offset a rise
    in the other. This score has no conditional normalizing factor.
    """
    ref, ctl = _bits(reference, "reference"), _bits(control, "control")
    path = ref + ctl
    return _scan(path, len(ref), tuple(_counts(path)), _cuts(cuts, len(ctl)))


class RunScores(NamedTuple):
    starts: int
    continuations: int


def _width(width: int, tick: int) -> int:
    if type(width) is not int or width < 1:
        raise ValueError("width must be a positive integer")
    return min(width, tick)


def _runs(path: Bits, w: int) -> RunScores:
    _, starts, _, continuations = _counts(path[-w - 1 :])
    return RunScores(starts, continuations)


def run_scores(reference: Iterable[int], control: Iterable[int], *, width: int) -> RunScores:
    """Count 01 and 11 arrivals in a fixed suffix, retaining its predecessor."""
    ref, ctl = _bits(reference, "reference"), _bits(control, "control")
    return _runs(ref + ctl, _width(width, len(ctl)))


@dataclass(frozen=True)
class ScoreRank(Rank):
    """Also measure power with uniform boundary randomization to spend exactly q."""

    randomized_power: Fraction


@dataclass(frozen=True)
class Comparison:
    paths: int
    post_tables: int  # Distinct tables after the specified change, not the fitted cut.
    level: Fraction
    errors: ScoreRank
    starts: ScoreRank
    continuations: ScoreRank
    glr: ScoreRank
    likelihood: Rank
    np_power: Fraction  # Randomized power of the specified likelihood ratio.


def _at_level(rank: Rank, scores, weights, q: Fraction) -> ScoreRank:
    """Fill unused size at the first excluded tie, with equal probability per path."""
    power = rank.power
    if rank.size < q:
        n = len(scores)
        boundary = sorted(scores, reverse=True)[int(rank.size * n)]
        mass = sum(w for s, w in zip(scores, weights, strict=True) if s == boundary)
        power += (q - rank.size) * n / scores.count(boundary) * mass / sum(weights)
    return ScoreRank(**asdict(rank), randomized_power=power)


def compare(
    fiber: Fiber,
    *,
    change: Change,
    width: int,
    cuts: Iterable[int],
    condition: Literal["C0", "C1", "C2"] = "C1",
    level: Rational | None = None,
) -> Comparison:
    """Compare separate tests in ONE class. Only C1 is the target flag class.

    C0 removes selection for diagnosis (no valid post-flag claim). C2 adds
    the reference endpoint and the early control as in selected. The final
    bit is forced by the first bit and N. Use the same q for comparison.
    C1 keeps only the start, pooled table and tau_k=t, including all resets.

    On the last min(width,t) arrivals D01 counts starts of error runs and
    D11 their continuation steps, including across the left boundary.
    Their sum is the error count. The planned scan cuts are independent of
    this window and of the true change used to evaluate power.
    """
    w, m = _width(width, fiber.tick), fiber.reference_size
    grid = _cuts(cuts, fiber.tick)  # Materialize once, even for one-shot iterators.
    if condition == "C0":
        paths = tuple(_type_paths(fiber.observed[0], fiber.transitions))
    elif condition == "C1":
        paths = fiber.paths
    elif condition == "C2":
        fixed = fiber.observed[m - 1 : -w]
        paths = tuple(x for x in fiber.paths if x[m - 1 : -w] == fixed)
    else:
        raise ValueError("condition must be C0, C1 or C2")

    baseline = analyze(replace(fiber, paths=paths), change=change, width=w, level=level)
    q, obs = baseline.level, paths.index(fiber.observed)
    ratios = change.ratios()
    tables = [tuple(_counts(x[m + change.tick - 2 :])) for x in paths]
    weights = [prod(r**n for r, n in zip(ratios, d, strict=True)) for d in tables]
    suffixes = [_runs(x, w) for x in paths]
    glr = [_scan(x, m, fiber.transitions, grid) for x in paths]

    def evaluate(scores):
        return _at_level(_rank(scores, scores[obs], weights, q), scores, weights, q)

    return Comparison(
        len(paths),
        len(set(tables)),
        q,
        _at_level(baseline.errors, [s.starts + s.continuations for s in suffixes], weights, q),
        evaluate([s.starts for s in suffixes]),
        evaluate([s.continuations for s in suffixes]),
        evaluate(glr),
        baseline.likelihood,
        baseline.np_power,
    )


def examples():
    """Step-01 inputs, original quotas, all available control cuts on each path."""
    for detector, t in (("ph", 105), ("adwin", 128), ("ddm", 97)):
        yield flag_fiber((0, 1, 0), (0,) * 96 + (1,) * (t - 96), detector=detector), detector, 97, 8
    repeated = flag_fiber((0,), (0,) * 31 + (1,) + (0,) * 32 + (1,), detector="ddm")
    for tick in (35, 33):
        yield repeated, "ddm", tick, repeated.tick - tick + 1


def main():
    rows = []
    for fiber, detector, tick, width in examples():
        change = Change.stationary(tick, Fraction(3, 20), Fraction(9, 20), Fraction(3, 5))
        rows.append(
            {
                "detector": detector,
                "k": fiber.ordinal,
                "t": fiber.tick,
                "change": asdict(change),
                "width": width,
                "cuts": "1..t",
                "classes": {
                    c: asdict(compare(fiber, change=change, width=width, cuts=range(1, fiber.tick + 1), condition=c))
                    for c in ("C0", "C1", "C2")
                },
            }
        )
    print(json.dumps(rows, indent=2, default=str))


if __name__ == "__main__":
    main()
