"""Pointwise attainable lower ranks, never a calibrated rule chosen from an observation."""

from collections import defaultdict
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import pairwise
from math import comb, lcm
from typing import NamedTuple


class Point(NamedTuple):
    r: int
    z: int
    b: int


def check(ok, why):
    if not ok:
        raise ValueError(why)


def counts(x):
    out = [0] * 4
    for i, j in pairwise(x):
        out[2 * i + j] += 1
    return tuple(out)


@lru_cache(maxsize=16384)
def bins(loops, runs):
    if loops < 0 or runs < 0:
        return 0
    return comb(loops + runs - 1, runs - 1) if runs else int(loops == 0)


def ways(first, last, table):
    a, u, v, z = table
    if min(table) < 0 or first + u - v != last:
        return 0
    return bins(a, v + 1 - first) * bins(z, u + first)


def describe(word, d):
    check(len(word) >= 2 and all(type(x) is int and x in (0, 1) for x in word), "binary word required")
    check(type(d) is int and 1 <= d < len(word), "invalid suffix length")
    total = counts(word)
    suffix = counts(word[-d - 1 :])
    obs = Point(suffix[1] + suffix[2], suffix[3], word[-d - 1])
    return total, obs


def support(first, last, total, d):
    """Integer multiplicities of all admissible tables, including the other boundary bit."""
    a, n01, n10, z = total
    size = ways(first, last, total)
    check(size > 0 and 1 <= d <= sum(total), "infeasible class")
    weights = {}
    for b in (0, 1):
        for up in range(max(0, last - b), min(n01, n10 + last - b, (d + last - b) // 2) + 1):
            down = up + b - last
            r = up + down
            for ones in range(max(0, d - r - a), min(z, d - r) + 1):
                zeros = d - r - ones
                left = ways(first, b, (a - zeros, n01 - up, n10 - down, z - ones))
                if not left:
                    continue
                right = ways(b, last, (zeros, up, down, ones))
                if right:
                    weights[Point(r, ones, b)] = left * right
    check(sum(weights.values()) == size, "class mass lost")
    return weights, size


@cache
def powers(d):
    # Positive common scale for the four exact E243 transition likelihood ratios.
    ratios = (F(41, 47), F(9, 3), F(11, 17), F(39, 33))
    common = lcm(*(x.denominator for x in ratios))
    return tuple(tuple(int(q * common) ** i for i in range(d + 1)) for q in ratios)


def reference(weights, o, last, d):
    a, u, v, z = powers(d)

    def score(p):
        up = (p.r + last - p.b) // 2
        return a[d - p.r - p.z] * u[up] * v[p.r - up] * z[p.z]

    target = score(o)
    top = tied = 0
    for p, w in weights.items():
        value = score(p)
        if value >= target:
            top += w
            if value == target:
                tied += w
    return top, tied


def distance(a):
    return max(F(0), -a, a - 1)


def interior(left, right):
    if left is None:
        return F(0) if right is None else F(right) - 1
    return F(left) + 1 if right is None else (F(left) + right) / 2


def sweep(lines, left=None, right=None, trace=None):
    """Minimize the mass of s*A+t >= 0 in one open interval, inspecting all ties.

    The first mass is the right limit at left (or the value near minus
    infinity). At a root both entering and exiting masses count. Endpoints
    are checked separately, including changes in the distance formula.
    """
    events = defaultdict(lambda: [0, 0])
    current = at_left = at_right = 0
    for s, t, w in lines:
        if left is not None and s * left + t >= 0:
            at_left += w
        if right is not None and s * right + t >= 0:
            at_right += w
        if not s:
            current += w if t >= 0 else 0
            continue
        if left is None:
            present = s < 0
        else:
            initial = s * left + t
            present = initial > 0 or (initial == 0 and s > 0)
        if present:
            current += w
        root = F(-t, s)
        if (left is None or left < root) and (right is None or root < right):
            events[root][int(s < 0)] += w
    best = None
    start = left
    if trace is not None and left is not None:
        trace.append((F(left), at_left, "endpoint"))
    closed = None
    shared = 0
    for root in sorted(events):
        if best is None or current < best[0]:
            best = (current, interior(start, root))
        enter, exit_mass = events[root]
        shared += int(bool(enter and exit_mass))
        on_root = current + enter
        closed = on_root if closed is None else min(closed, on_root)
        if trace is not None:
            trace.extend(((interior(start, root), current, "open"), (root, on_root, "root")))
        current = on_root - exit_mass
        start = root
    if best is None or current < best[0]:
        best = (current, interior(start, right))
    if trace is not None:
        trace.append((interior(start, right), current, "open"))
        if right is not None:
            trace.append((F(right), at_right, "endpoint"))
    check(
        (closed is None or closed >= best[0])
        and (left is None or at_left >= best[0])
        and (right is None or at_right >= best[0]),
        "a closed boundary improved the minimum",
    )
    return best, {"distinct_roots": len(events), "bidirectional_roots": shared, "open_pieces": len(events) + 1}


def affine_tail(weights, o, a, eps, bcoef):
    """One direct evaluation on the original full support, with ties."""
    scale = lcm(a.denominator, bcoef.denominator)
    u, v = int(scale * a), int(scale * bcoef)
    return sum(w for x, w in weights.items() if u * (x.r - o.r) + eps * scale * (x.z - o.z) + v * (x.b - o.b) >= 0)


def direction(a, c):
    """Strict log-ratio magnitudes as a mathematical feasibility witness, u+s=1."""
    check(c > distance(a), "non-strict C")
    u = (max(F(0), a - c) + min(F(1), a + c)) / 2
    v, w, s = c + a - u, c - a + u, 1 - u
    check(min(u, v, w, s) > 0 and u + s == 1 and u + (v - w) / 2 == a and (v + w) / 2 == c, "strictly increasing rows")
    return u, v, w, s


def minima(weights, o, d, trace=None):
    """Return exact numerators and rational certificates. No normalizing by slice size."""
    check(o in weights and weights[o] > 0, "missing observation")
    same = [(x.r - o.r, x.z - o.z, w) for x, w in weights.items() if x.b == o.b]
    stats = {}
    both = {}
    for eps in (1, -1):
        key = "positive" if eps == 1 else "negative"
        lines = ((dr, eps * dz, w) for dr, dz, w in same)
        both[eps], stats[key] = sweep(lines, trace=None if trace is None else trace.setdefault(key, []))
    eps = min(both, key=lambda sign: both[sign][0])
    convex, a = both[eps]
    penalty = 1 + d * (1 + abs(a))
    bcoef = (2 * o.b - 1) * penalty
    check(affine_tail(weights, o, a, eps, bcoef) == convex, "convex witness")
    # Include the horizontal directions with all equality masses. A slight
    # rotation to either unbounded open ray can only remove ties.
    horizontal = [sum(w for dr, _, w in same if sign * dr >= 0) for sign in (-1, 1)]
    check(min(horizontal) >= convex, "horizontal direction")
    if o.b == 0:
        up, t = both[1]
        c = 1 + d * (1 + abs(t))
    else:
        parts = []
        for key, left, right, slope, constant in [
            ("left", None, 0, -1, 0),
            ("middle", 0, 1, 0, 0),
            ("right", 1, None, 1, -1),
        ]:
            # At C=dist(A,[0,1]) the other slice contributes +C.
            lines = ((x.r - o.r + slope * (1 - x.b), x.z - o.z + constant * (1 - x.b), w) for x, w in weights.items())
            part, stats[key] = sweep(lines, left, right, None if trace is None else trace.setdefault(key, []))
            parts.append(part)
        up, t = min(parts, key=lambda p: p[0])
        base = distance(t)
        check(affine_tail(weights, o, t, 1, -base) == up, "boundary value")
        # Every nonzero difference at the boundary is at least 1/den(t)
        # in absolute value. A positive half-step retains ties and all signs.
        c = base + F(1, 2 * t.denominator)
    magnitudes = direction(t, c)
    check(affine_tail(weights, o, t, 1, -c) == up, "strict witness")
    atom = weights[o]
    check(sum(w for x, w in weights.items() if x == o) == atom, "indicator witness")
    check(0 < atom <= convex <= up <= sum(weights.values()), "nested minima")
    return {"atom": atom, "convex": convex, "up": up}, {
        "atom": {"indicator_at": list(o)},
        "convex": {"A": str(a), "epsilon": eps, "b_coefficient": str(bcoef)},
        "up": {"A": str(t), "C": str(c), "u_v_w_s": list(map(str, magnitudes))},
        "partition": stats,
        "horizontal_inclusive": list(map(str, horizontal)),
    }


@cache
def rates(m):
    return [(comb(m, j), 501**j * 499 ** (m - j)) for j in range(m, -1, -1)]


def corrected(x, m=1055):
    """Exact G for h=1/500. Fill descending fair-binomial atoms up to x."""
    left = x.numerator * 2**m
    denom = x.denominator
    accum = 0
    for mult, rate in rates(m):
        take = min(left, mult * denom)
        accum += take * rate
        left -= take
        if not left:
            return F(accum, denom * 1000**m)
    raise ValueError("invalid probability")


def maximum_k(x):
    check(0 < x <= 1, "positive lower mass required")
    result = x.denominator // (20 * x.numerator)
    check(result * x <= F(1, 20) < (result + 1) * x, "integer fleet boundary")
    return result


def fourth(limits):
    return sorted(limits, reverse=True)[3] if len(limits) >= 4 else 0
