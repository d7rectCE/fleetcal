"""Harrison's corrected normalized rank at a selected binary Markov flag.

The fixed proposal is uniform over attainable suffix counts, then over
full paths with that count. See docs/research/markov-selective/weighted-design.md
and Harrison, arXiv:1004.2910v2, Theorem 2. Run -m tools.markov_weighted
for one fixed, seeded engineering check with shared proposals.
"""

import json
import random
import secrets
from bisect import bisect_right
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from fractions import Fraction
from operator import attrgetter
from time import perf_counter, process_time
from typing import NamedTuple

from tools.markov_charts import Chart
from tools.markov_fiber import Bits
from tools.markov_followup import _bits, _ways
from tools.markov_scores import _cuts, _scan
from tools.markov_selected import _counts, _ordinal

Table = tuple[int, int, int, int]
Draw = Callable[[int], int]


@dataclass(frozen=True)
class WeightedPlan:
    """Choose one flag source and score before observing either segment.

    width is ONLY the proposal window, 1..t. For GLR the default scan uses
    all arrival ticks. For own-chart resets pass the same thresholded Chart
    as both detector and score. A threshold-free Chart scores the entire
    control without resets, including when a River detector flags again.
    """

    detector: str | Chart
    score: str | Chart
    B: int
    width: int
    cuts: tuple[int, ...] | None = None

    def __post_init__(self):
        if isinstance(self.detector, Chart):
            if self.detector.threshold is None:
                raise ValueError("a chart source needs a predeclared threshold")
        elif self.detector not in ("ph", "adwin", "ddm"):
            raise ValueError("detector must be ph, adwin, ddm or a thresholded Chart")
        if isinstance(self.score, Chart):
            if self.score.threshold is not None and self.score != self.detector:
                raise ValueError("only the selecting chart can reset a thresholded score")
        elif self.score != "glr":
            raise ValueError("score must be glr or a Chart")
        if any(type(n) is not int or n < 1 for n in (self.B, self.width)):
            raise ValueError("B and width must be positive integers")
        if self.cuts is not None:
            if self.score != "glr" or type(self.cuts) is not tuple or not self.cuts:
                raise ValueError("explicit cuts require GLR and a nonempty tuple")
            if any(type(v) is not int or v < 1 for v in self.cuts):
                raise ValueError("cuts must be positive integer ticks")


def _size(start: int, end: int, table: Table) -> int:
    n00, n01, n10, n11 = table
    if min(table) < 0 or n01 - n10 != end - start:
        return 0
    return _ways(n00, n10 + 1 - start) * _ways(n11, n01 + start)


def _lengths(loops: int, runs: int, ticket: int) -> list[int]:
    """Unrank positive run lengths by reading bars before stars."""
    lengths = [1] * runs
    size = _ways(loops, runs)
    i = 0
    while loops and i + 1 < runs:
        bars = runs - i - 1
        first_bar = size * bars // (loops + bars)
        if ticket < first_bar:
            size = first_bar
            i += 1
        else:
            size -= first_bar
            ticket -= first_bar
            lengths[i] += 1
            loops -= 1
    if loops:
        lengths[i] += loops
    return lengths


def _segment(start: int, table: Table, ticket: int) -> Bits:
    n00, n01, n10, n11 = table
    r0, r1 = n10 + 1 - start, n01 + start
    i, j = divmod(ticket, _ways(n11, r1))
    runs = _lengths(n00, r0, i), _lengths(n11, r1, j)
    out = []
    for k in range(r0 + r1):
        bit = (start + k) % 2
        out.extend([bit] * runs[bit][k // 2])
    return tuple(out)


class _Block(NamedTuple):
    stop: int  # Exclusive cumulative count within s.
    boundary: int
    left: Table
    right: Table
    right_size: int


class _Proposal:
    """The same law on C0 for every observation in the selected class."""

    def __init__(self, path: Bits, width: int):
        self.start = path[0]
        self.counts = tuple(_counts(path))
        end = path[-1]
        self.blocks = [[] for _ in range(width + 1)]
        sizes = []
        for s in range(width + 1):
            size = 0
            for a in (0, 1):
                for up in range(s + 1):
                    down = up + a - end
                    right = (width - s - down, up, down, s - up)
                    nr = _size(a, end, right)
                    if not nr:
                        continue
                    left = tuple(n - d for n, d in zip(self.counts, right, strict=True))
                    nl = _size(self.start, a, left)
                    if nl:
                        size += nl * nr
                        self.blocks[s].append(_Block(size, a, left, right, nr))
            sizes.append(size)
        self.sizes = tuple(sizes)
        self.support = tuple(s for s, n in enumerate(sizes) if n)

    def unrank(self, s: int, ticket: int) -> Bits:
        if not 0 <= s < len(self.sizes) or not 0 <= ticket < self.sizes[s]:
            raise ValueError("ticket outside suffix group")
        blocks = self.blocks[s]
        i = bisect_right(blocks, ticket, key=attrgetter("stop"))
        block = blocks[i]
        offset = blocks[i - 1].stop if i else 0
        left, right = divmod(ticket - offset, block.right_size)
        return _segment(self.start, block.left, left) + _segment(block.boundary, block.right, right)[1:]

    def draw(self, randbelow: Draw) -> tuple[int, Bits]:
        s = self.support[randbelow(len(self.support))]
        return s, self.unrank(s, randbelow(self.sizes[s]))


@dataclass(frozen=True)
class Diagnostics:
    tick: int
    ordinal: int
    level: Fraction
    proposals: int
    matched: int  # Excludes the original observation.
    sizes: tuple[int, ...]
    proposed_by_count: tuple[int, ...]
    matched_by_count: tuple[int, ...]
    observed_count: int
    observed_weight: int
    total_weight: int
    observed_share: Fraction
    largest_share: Fraction
    effective_size: Fraction  # Includes the observation, for diagnosis only.
    test_seed: int | None


@dataclass(frozen=True)
class WeightedRank:
    sample: Diagnostics
    tail_weight: int
    tied_weight: int  # Includes the observation itself.
    p_h: Fraction
    reject: bool


def _run(
    reference: Iterable[int],
    control: Iterable[int],
    plans: tuple[WeightedPlan, ...],
    draw: Draw,
    test_seed: int | None,
) -> tuple[WeightedRank, ...]:
    """Share proposals only for a fixed set of separate diagnostic comparisons."""
    ref, ctl = _bits(reference, "reference"), _bits(control, "control")
    m, t = len(ref), len(ctl)
    source, B, width = plans[0].detector, plans[0].B, plans[0].width
    if any((p.detector, p.B, p.width) != (source, B, width) for p in plans):
        raise ValueError("shared proposals require the same detector, B and width")
    if width > t:
        raise ValueError("proposal width exceeds the available control")
    ordinal = source.ordinal if isinstance(source, Chart) else lambda x: _ordinal(x, source)
    k = ordinal(ctl)
    if not k:
        raise ValueError("the last control bit must be a detector flag")
    level = Fraction(1, 2000 * k * (k + 1))
    observed = ref + ctl
    proposal = _Proposal(observed, width)

    def scorer(plan):
        if isinstance(plan.score, Chart):
            return lambda path: plan.score.key(path[m:])
        grid = _cuts(plan.cuts or range(1, t + 1), t)
        return lambda path: _scan(path, m, proposal.counts, grid)

    scores = [scorer(p) for p in plans]
    original = [score(observed) for score in scores]
    s0 = sum(ctl[-width:])
    w0 = proposal.sizes[s0]
    # P/Q is proportional to 1_F M_s. The observation always belongs to F.
    total = largest = w0
    squares = w0 * w0
    tails = [w0] * len(scores)
    ties = [w0] * len(scores)
    proposed = [0] * (width + 1)
    matched = [0] * (width + 1)
    for _ in range(B):
        s, path = proposal.draw(draw)
        proposed[s] += 1
        if ordinal(path[m:]) != k:
            continue  # Zero weight. This consumes one of the B proposals.
        matched[s] += 1
        w = proposal.sizes[s]
        total += w
        squares += w * w
        largest = max(largest, w)
        for i, score in enumerate(scores):
            value = score(path)
            if value >= original[i]:
                tails[i] += w
                if value == original[i]:
                    ties[i] += w
    sample = Diagnostics(
        tick=t,
        ordinal=k,
        level=level,
        proposals=B,
        matched=sum(matched),
        sizes=proposal.sizes,
        proposed_by_count=tuple(proposed),
        matched_by_count=tuple(matched),
        observed_count=s0,
        observed_weight=w0,
        total_weight=total,
        observed_share=Fraction(w0, total),
        largest_share=Fraction(largest, total),
        effective_size=Fraction(total * total, squares),
        test_seed=test_seed,
    )
    return tuple(
        WeightedRank(sample, tail, tied, Fraction(tail, total), tail <= level * total)
        for tail, tied in zip(tails, ties, strict=True)
    )


def weighted_rank(reference: Iterable[int], control: Iterable[int], *, plan: WeightedPlan) -> WeightedRank:
    """One randomized conditional test for K=100. No retries or choice among results."""
    return _run(reference, control, (plan,), secrets.randbelow, None)[0]


def replay_for_test(reference: Iterable[int], control: Iterable[int], *, plan: WeightedPlan, seed: int) -> WeightedRank:
    """Reproducible fixture only. Validity does not condition on this seed."""
    if type(seed) is not int:
        raise ValueError("test seed must be an integer")
    return _run(reference, control, (plan,), random.Random(seed).randrange, seed)[0]


def main():
    ref = (0, 0, 0, 1, 0, 0, 0, 0) * 90
    ctl = (0,) * 96 + (1,) * 9
    seed = 20261216
    target = Fraction(3, 20)
    scores = ("glr", Chart("cusum", target), Chart("zmax", target))
    plans = tuple(WeightedPlan("ph", score, B=3999, width=8) for score in scores)
    start, cpu = perf_counter(), process_time()
    ranks = _run(ref, ctl, plans, random.Random(seed).randrange, seed)
    wall, elapsed = perf_counter() - start, process_time() - cpu
    print(
        json.dumps(
            {
                "scope": "one_fixed_path_shared_proposals_separate_scores",
                "reference": "00010000 x 90",
                "control": "0 x 96, 1 x 9",
                "detector": "ph",
                "width": 8,
                "cuts": "1..105",
                "target": target,
                "sample": asdict(ranks[0].sample),
                "scores": {
                    name: {key: value for key, value in asdict(rank).items() if key != "sample"}
                    for name, rank in zip(("glr", "cusum", "zmax"), ranks, strict=True)
                },
                "wall_seconds": wall,
                "cpu_seconds": elapsed,
            },
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
