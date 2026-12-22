"""Integer proof operations for E247. No sampling, floating point or search routines."""

from dataclasses import dataclass
from fractions import Fraction as F
from math import prod

from record import guard, require

UNIT = 10**18
THRESHOLD = 2000 * UNIT
MAX_CELLS = 65536
MAX_TUPLES = 5544
FIRST = 145
LAST = 336
SCALES = ("first_gap", "one_MW")
BITS = 200
ONE = 1 << BITS
STEPS = 96


def ceil_div(a, b):
    return -(-a // b)


def exp_pos(x):
    """Integer brackets for 2**BITS * exp(x), x rational in [0, 2048].

    For M=2**96 start with 1+x/M and 1/(1-x/M), then perform 96
    squarings. Each fixed point operation rounds in its own direction.
    """
    require(isinstance(x, F) and 0 <= x <= 2048, "exp range")
    if not x:
        return ONE, ONE
    n, m = x.numerator, x.denominator << STEPS
    lo = ONE + n * ONE // m
    hi = ceil_div(m * ONE, m - n)
    for _ in range(STEPS):
        lo = (lo * lo) >> BITS
        hi = ceil_div(hi * hi, ONE)
    return lo, hi


@dataclass(frozen=True)
class Curve:
    terms: tuple
    scale: int
    d: int
    v: int

    @property
    def tail(self):
        return F(3 * self.scale * self.d, self.v) if self.v else F(0)

    def at(self, lam):
        """Enclose UNIT*W at a common rational lambda. Convert only inside this curve."""
        require(isinstance(lam, F) and lam >= 0, "lambda")
        if not self.terms or not lam:
            return UNIT, UNIT
        rate = lam / self.scale
        x = self.v * rate**2 / 3
        if x > 2048:
            require(lam >= self.tail, "tail shortcut")
            return 0, UNIT
        a, b = rate.as_integer_ratio()
        k = 3 * b * b
        p = prod(k + 3 * a * b * z + (a * g) ** 2 for z, g in self.terms)
        q = k ** len(self.terms)
        lo, hi = exp_pos(x)
        num = UNIT * p * ONE
        return num // (q * hi), ceil_div(num, q * lo)


def curve(pairs, units):
    require(units in SCALES, "unit choice")
    terms = tuple((z, d) for z, d in pairs if d or z)
    require(all(type(z) is int and type(d) is int and abs(z) <= d for z, d in terms), "MW values")
    scale = terms[0][1] if terms and units == "first_gap" else 1
    return Curve(terms, scale, sum(d for _, d in terms), sum(d * d for _, d in terms))


def rational(value):
    require(type(value) is str, "expected rational string")
    f = F(value)
    require(str(f) == value, "noncanonical fraction")
    return f


def weights(mapping):
    probs = {k: rational(v) for k, v in mapping.items()}
    require(sum(probs.values()) == 1 and min(probs.values()) >= 0, "weights must be a probability")
    return probs


def measure(mapping):
    atoms = [(rational(k), v) for k, v in weights(mapping).items()]
    require(all(l >= 0 for l, _ in atoms), "negative node")
    return atoms


def integral(target, atoms):
    lo = hi = F(0)
    for lam, p in atoms:
        low, high = target.at(lam)
        lo += p * low
        hi += p * high
    return lo.numerator // lo.denominator, ceil_div(hi.numerator, hi.denominator)


def classify(lo, hi):
    require(0 <= lo <= hi, "invalid enclosure")
    if hi < THRESHOLD:
        return False
    if lo >= THRESHOLD:
        return True
    raise ArithmeticError("undecided first crossing")


def first_hit(flagged, atoms):
    """Inputs map only current-OR ticks to full prefixes, ordered here by tick."""
    seen = []
    for tick in sorted(flagged):
        lo, hi = integral(flagged[tick], atoms)
        seen.append([tick, lo, hi])
        if classify(lo, hi):
            return tick, seen
    return None, seen


def success(original, switched):
    return original is None and switched is not None and FIRST <= switched <= LAST


def positive(paths, targets, weights_by_node):
    """Check all 16 branches until first issue or T, irrespective of growth."""
    atoms = measure(weights_by_node)
    decisions = {}
    for day, arms in paths.items():
        guard()
        result = {}
        for arm in ("current", "switched"):
            flagged = arms[arm]
            require(all(1 <= t <= LAST for t in flagged), "tick beyond T")
            t, evidence = first_hit(flagged, atoms)
            result[arm] = {"first": t, "checks": evidence}
        result["both_conditions"] = success(result["current"]["first"], result["switched"]["first"])
        if day in targets:
            require(result["both_conditions"] and result["switched"]["first"] in targets[day], "forbidden or missed")
        decisions[day] = result
    require(targets and targets.keys() <= paths.keys(), "missing target")
    return decisions


def active_block(targets, proof):
    w = weights(proof["date_weights"])
    require(w.keys() <= targets.keys() and all(targets[k] for k in w), "unknown or empty target")
    curves = {d: tuple(targets[d].values()) for d in w}
    tail = max(p.tail for group in curves.values() for p in group)
    require(tail > 0, "empty interval")
    return w, curves, tail


class CellBounds:
    """Upper bound for a convex sum of the per-date maxima over ALL eligible ticks."""

    def __init__(self, w, curves):
        self.w = w
        self.curves = curves
        self.cache = {}

    def endpoint(self, c, x):
        key = (id(c), x)
        if key not in self.cache:
            if len(self.cache) >= 100_000:
                self.cache.clear()
            self.cache[key] = c.at(x)[1]
        return self.cache[key]

    def bound(self, c, l, r):
        if l >= c.tail:
            return UNIT
        right = min(r, c.tail)
        bonus = c.v * ((right - l) / c.scale) ** 2 / 8
        _, margin = exp_pos(bonus)
        y = max(self.endpoint(c, l), self.endpoint(c, right))
        top = ceil_div(y * margin, ONE)
        return max(top, UNIT) if right < r else top

    def upper(self, l, r):
        require(0 <= l < r, "empty cell")
        z = sum(self.w[d] * max(self.bound(c, l, r) for c in group) for d, group in self.curves.items())
        return ceil_div(z.numerator, z.denominator)


def negative(targets, proof):
    """Check an explicit left-to-right dyadic partition and the entire tail."""
    w, curves, tail = active_block(targets, proof)
    require(rational(proof["cutoff"]) == tail, "wrong tail")
    count = prod(map(len, targets.values()))
    require(0 < count <= MAX_TUPLES, "tuple budget")
    cells = proof["cells"]
    require(0 < len(cells) <= MAX_CELLS, "cell budget")
    checker = CellBounds(w, curves)
    last = F(0)
    worst = UNIT
    for level, i, claimed in cells:
        guard()
        require(
            type(level) is int
            and type(i) is int
            and type(claimed) is int
            and 0 <= level <= 64
            and 0 <= i < (1 << level),
            "cell format",
        )
        step = tail / (1 << level)
        l, r = i * step, (i + 1) * step
        require(l == last, "gap or overlap")
        actual = checker.upper(l, r)
        require(actual <= claimed < THRESHOLD, "not a strict separating bound")
        last = r
        worst = max(worst, claimed)
    require(last == tail, "uncovered continuum")
    return {"upper_units": worst, "tail_upper_units": UNIT, "cells": len(cells), "tuples": count}
