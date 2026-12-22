"""CUSUM and Zmax at a River flag, or as the source of a flag.

The target is a fixed design value chosen before either part of the path.
It need not be the unknown null error rate. No Gaussian tail is used.
See docs/research/markov-selective/charts.md. Run from code with
python -m tools.markov_charts to reproduce the five Step 02 cases.
"""

import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from functools import total_ordering
from math import sqrt

from tools.markov_fiber import Fiber, _fiber
from tools.markov_followup import _bits
from tools.markov_oracle import _fraction


def _positive(a: int, b: int, v: int) -> bool:
    """Sign of a - b*sqrt(v), retaining equality for a square radicand."""
    if b < 0:
        return a >= 0 or a * a < b * b * v
    return a > 0 and a * a > b * b * v


@total_ordering
@dataclass(frozen=True, eq=False)
class _Cusum:
    # Under a single plan, compare a / (den * sqrt(v)) - b / den.
    a: int
    b: int
    v: int
    den: int
    __hash__ = None

    def __lt__(self, other):
        if not isinstance(other, _Cusum):
            return NotImplemented
        if (self.v, self.den) != (other.v, other.den):
            raise ValueError("use scores from one plan")
        return _positive(other.a - self.a, other.b - self.b, self.v)

    def __eq__(self, other):
        if not isinstance(other, _Cusum):
            return NotImplemented
        return not (self < other or other < self)

    def __float__(self):
        return (self.a / sqrt(self.v) - self.b) / self.den


@dataclass(frozen=True)
class Chart:
    """With a threshold, reset AFTER every crossing, including unconfirmed ones.

    Without a threshold this is a score at another detector's flag and has
    no flag resets of its own. Zmax considers every nonempty suffix since
    the last reset. CUSUM uses the project's standardized allowance 1/4.
    """

    name: str
    target: Fraction
    threshold: Fraction | None = None

    def __post_init__(self):
        if self.name not in ("cusum", "zmax"):
            raise ValueError("choose cusum or zmax")
        r = _fraction(self.target)
        if not 0 < r < 1:
            raise ValueError("target must be strictly between zero and one")
        object.__setattr__(self, "target", r)
        if self.threshold is not None:
            h = _fraction(self.threshold)
            if h <= 0:
                raise ValueError("threshold must be positive")
            object.__setattr__(self, "threshold", h)

    def _walk(self, x):
        """Return the exact final score key before resetting, plus all flag ticks."""
        p, d = self.target.numerator, self.target.denominator
        v = p * (d - p)
        h = self.threshold
        flags = []
        if self.name == "cusum":
            a = b = 0
            for t, bit in enumerate(x, 1):
                a += 4 * (d * bit - p)
                b += 1
                if not _positive(a, b, v):
                    a = b = 0
                # C >= h iff h.denominator * a >= (b*h.denominator + 4*h.numerator) sqrt(v).
                hit = h is not None and not _positive(-a * h.denominator, -b * h.denominator - 4 * h.numerator, v)
                if hit:
                    flags.append(t)
                if t == len(x):
                    return _Cusum(a, b, v, 4), tuple(flags)
                if hit:
                    a = b = 0
        else:
            start = 0
            # Monotone signed square of Z keeps integer comparisons exact.
            for t in range(1, len(x) + 1) if h is not None else (len(x),):
                a = 0
                best, length = None, 1
                for w in range(1, t - start + 1):
                    a += d * x[t - w] - p
                    num = a * abs(a)
                    if best is None or num * length > best * w:
                        best, length = num, w
                key = Fraction(best, length * v)
                if h is not None and key >= h * h:
                    flags.append(t)
                    start = t
            return key, tuple(flags)
        raise ValueError("empty control")

    def key(self, control):
        """Exact ordering key. For Zmax this is Zmax * abs(Zmax)."""
        return self._walk(_bits(control, "control"))[0]

    def value(self, control) -> float:
        """Display only. All selection and calibration comparisons use exact keys."""
        k = self.key(control)
        if self.name == "cusum":
            return float(k)
        return sqrt(float(abs(k))) * (-1 if k < 0 else 1)

    def flags(self, control) -> tuple[int, ...]:
        if self.threshold is None:
            raise ValueError("flag generation requires a predeclared threshold")
        return self._walk(_bits(control, "control"))[1]

    def ordinal(self, control) -> int:
        x = _bits(control, "control")
        times = self.flags(x)
        return len(times) if times and times[-1] == len(x) else 0

    def fiber(self, reference, control) -> Fiber:
        """Exact small-class enumeration with this chart as the selecting detector."""
        return _fiber(_bits(reference, "reference"), _bits(control, "control"), self.ordinal)


@dataclass(frozen=True)
class ChartRank:
    p: Fraction
    minimum: Fraction
    top_ties: int
    paths: int


def chart_rank(fiber: Fiber, chart: Chart) -> ChartRank:
    """Inclusive rank on an already selected class, no alternative needed."""
    m = fiber.reference_size
    observed = chart.key(fiber.observed[m:])
    top, ties, tail = observed, 0, 0
    for path in fiber.paths:
        score = chart.key(path[m:])
        tail += score >= observed
        if score > top:
            top, ties = score, 1
        elif score == top:
            ties += 1
    n = len(fiber.paths)
    return ChartRank(Fraction(tail, n), Fraction(ties, n), ties, n)


def main():
    from tools.markov_scores import examples

    rows = []
    for fiber, detector, tick, _ in examples():
        row = {"detector": detector, "flag": fiber.ordinal, "t": fiber.tick, "change_tick": tick}
        for name in ("cusum", "zmax"):
            row[name] = asdict(chart_rank(fiber, Chart(name, Fraction(3, 20))))
        rows.append(row)
    print(
        json.dumps(
            {"target": "3/20", "scope": "separate scores at River flags", "examples": rows}, default=str, indent=2
        )
    )


if __name__ == "__main__":
    main()
