"""Independent enumeration of words, affine arrangement cells, knots and limiting rays."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from math import prod

from rank_floor import Point, check, corrected, describe, fourth, maximum_k, minima, reference, support


def key(x):
    return x[0], tuple(tuple(pairwise(x)).count(ij) for ij in product(range(2), repeat=2))


def point(x, d):
    suffix = x[-d - 1 :]
    return Point(sum(i != j for i, j in pairwise(suffix)), sum(i == j == 1 for i, j in pairwise(suffix)), suffix[0])


def original(x, d):
    ratio = ((F(41, 47), F(3)), (F(11, 17), F(13, 11)))
    return prod(ratio[a][b] for a, b in pairwise(x[-d - 1 :]))


def samples(roots):
    roots = sorted(roots)
    if not roots:
        return [F()]
    return [roots[0] - 2, *roots, *((a + 2 * b) / 3 for a, b in pairwise(roots)), roots[-1] + 2]


def slow(words, x, d, stats):
    """Check all open cells and knots by evaluating every word in the exact class."""
    _, o = describe(x, d)
    points = [point(y, d) for y in words]
    explicit = Counter(points)
    first, table = key(x)
    fast, size = support(first, x[-1], table, d)
    check(fast == explicit and size == len(words) and point(x, d) == o, "explicit fibers")
    stats[f"b={o.b}"] += 1
    stats["repeated_atoms"] += int(explicit[o] > 1)
    trace = {}
    values, proof = minima(fast, o, d, trace)
    top, tied = reference(fast, o, x[-1], d)
    own = original(x, d)
    all_scores = [original(y, d) for y in words]
    check((top, tied) == (sum(s >= own for s in all_scores), all_scores.count(own)), "reference ties")
    check(values["up"] <= top, "family membership")
    same = [y for y in points if y.b == o.b]
    stats["both_slices"] += int(len(same) != size)
    best = size
    for eps, name in [(1, "positive"), (-1, "negative")]:
        roots = {F(eps * (o.z - p.z), p.r - o.r) for p in same if p.r != o.r}

        def exact(a, sign=eps):
            return sum(a * (p.r - o.r) >= sign * (o.z - p.z) for p in same)

        check({a for a, _, kind in trace[name] if kind == "root"} == roots, "missing knot")
        for a, w, _ in trace[name]:
            check(w == exact(a), "affine sweep masses")
        candidates = [exact(a) for a in samples(roots)]
        candidates.extend([sum(p.r >= o.r for p in same), sum(p.r <= o.r for p in same)])
        best = min(best, *candidates)
        if eps == 1:
            up = min(exact(a) for a in samples(roots))
    check(best == values["convex"], "convex oracle")
    if o.b:

        def diff(p, a):
            return p.z - o.z + a * (p.r - o.r) + (max(0, -a, a - 1) if p.b == 0 else 0)

        def mass(a):
            return sum(diff(p, a) >= 0 for p in points)

        knots = {F(), F(1)}
        for left, right, name in [(-1, 0, "left"), (0, 1, "middle"), (1, 2, "right")]:
            roots = set()
            for p in set(points):
                # Interpolate two values directly, without the sweep's coefficient formulas.
                y = diff(p, left)
                slope = diff(p, right) - y
                if not slope:
                    stats["identically_zero_off_slice"] += int(y == 0 and p.b != o.b)
                    stats["constant_nonzero"] += int(y != 0)
                    continue
                a = left - F(y, slope)
                if (left < 0 or a > left) and (right > 1 or a < right):
                    roots.add(a)
            knots.update(roots)
            check({a for a, _, kind in trace[name] if kind == "root"} == roots, "directed knots")
            for a, w, kind in trace[name]:
                check(w == mass(a), "directed sweep masses")
                stats["breakpoint_visits"] += int(kind == "endpoint")
        up = min(map(mass, samples(knots)))
    stats["bidirectional_roots"] += sum(row["bidirectional_roots"] for row in proof["partition"].values())
    check((explicit[o], up) == (values["atom"], values["up"]), "atom or directed minimum")
    # Verify the attained LR by the four signed log ratios, before projection.
    u, v, w, s = map(F, proof["up"]["u_v_w_s"])
    check(min(u, v, w, s) > 0, "strict feasible witness")

    def raw(y):
        return sum(((-u, v), (-w, s))[i][j] for i, j in pairwise(y[-d - 1 :]))

    target = raw(x)
    check(sum(raw(y) >= target for y in words) == up, "strict LR mass")
    return {"size": size, "observed": list(o), "numerators": values, "reference_upper": top, "ties": tied}


def pilot(stop):
    stats = Counter()
    examples = []
    for text, d in [("0000000", 3), ("00110011001100", 7), ("11001100110011", 7)]:
        stop()
        x = tuple(map(int, text))
        words = [y for y in product((0, 1), repeat=len(x)) if key(y) == key(x)]
        examples.append({"word": text, "d": d, **slow(words, x, d, stats)})
    for n in range(2, 9):
        stop()
        groups = defaultdict(list)
        for word in product((0, 1), repeat=n):
            groups[key(word)].append(word)
            stats["words"] += 1
        for group in groups.values():
            for d in range(1, n):
                for x in group:
                    slow(group, x, d, stats)
                    stats["word_cut_cases"] += 1
    for k in (
        "b=0",
        "b=1",
        "repeated_atoms",
        "both_slices",
        "identically_zero_off_slice",
        "constant_nonzero",
        "bidirectional_roots",
        "breakpoint_visits",
    ):
        check(stats[k] > 0, f"missing pilot coverage {k}")
    check(stats["word_cut_cases"] == sum((n - 1) * 2**n for n in range(2, 9)), "exhaustive cuts")
    # Demonstrate why observed minima cannot be used as p-values.
    two = [(0, 0, 1, 0), (0, 1, 0, 0)]
    check(key(two[0]) == key(two[1]), "example class")
    for x in two:
        table, obs = describe(x, 1)
        w, size = support(x[0], x[-1], table, 1)
        check(size == 2 and set(minima(w, obs, 1)[0].values()) == {1}, "nonvalid pointwise minimum")
    for m in range(1, 8):
        fair = 2**m
        # Explicit ordering of every binary perturbation path.
        weights = sorted((prod((499, 501)[b] for b in y) for y in product((0, 1), repeat=m)), reverse=True)
        for i in range(2 * fair + 1):
            j, r = divmod(i, 2)
            half = weights[j] if r else 0
            expected = F(2 * sum(weights[:j]) + half, 2 * 1000**m)
            check(corrected(F(i, 2 * fair), m) == expected, "explicit G")
    check(maximum_k(F(1, 2000)) == 100 and maximum_k(F(1, 1999)) == 99, "integer endpoints")
    check(fourth([300, 200, 100]) == 0 and fourth([1, 4, 2, 2, 8]) == 2, "fourth order statistic")
    return {
        "passed": True,
        "technical": examples,
        "exhaustive": dict(stats),
        "n": [2, 8],
        "nonvalid_demo": {"class": ["0010", "0100"], "d": 1, "each_minimum": "1/2", "chance_at_half": "1"},
    }
