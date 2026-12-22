"""Independent, exact word enumeration. No generation of scientific samples."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product

import numpy as np
from bound import NULLS, classes, evaluate, generate, tables

A, B, R3, Q = (24, 264), (30, 280), (32, 280), (72, 312)


def prob(x, law, change=100):
    p = F(3 if x[0] else 17, 20)
    for i in range(1, len(x)):
        one = (law if i < change else Q)[x[i - 1]]
        p *= F(one if x[i] else 400 - one, 400)
    return p


def test_tables():
    for h in range(1, 10):
        for bit in (0, 1):
            counts = Counter()
            for word in product((0, 1), repeat=h):
                edges = Counter(zip((bit, *word[:-1]), word, strict=True))
                counts[tuple(edges[e] for e in product((0, 1), repeat=2))] += 1
            assert dict(counts) == dict(classes(h, bit))


def test_generator():
    u = np.resize(np.array([60, 59, 24, 23, 264, 263, 72, 71, 312, 311]), (3, 1440))
    dates = np.array([1, 145, 529])
    for y, row, s in zip(generate(u, dates), u, dates, strict=True):
        expected = [int(row[0] < 60)]
        for t in range(1, 1440):
            expected.append(int(row[t] < (Q if t - 719 >= s else A)[expected[-1]]))
        assert np.array_equal(expected, y)


@cache
def future(r, h, bit):
    # All words, ordered by exact rational Q/R.
    atoms = []
    for tail in product((0, 1), repeat=h):
        p, q = (prob((bit, *tail), law) / prob((bit,), law) for law in (r, Q))
        atoms.append((q / p, p, q))
    pr = pq = F(0)
    out = []
    for _, p, q in sorted(atoms):
        pr += p
        pq += q
        out.append((pr, pq))
    return out


def exact_w(word, s, null, price, ref, delay):
    dates = len(word) - ref - delay + 1
    change = s + ref - 1
    best = F(1)
    for end in range(change, change + delay):
        prefix = word[: end + 1]
        d = prob(prefix, A, change)
        cost = price * dates * prob(prefix, null) / d
        active = {r: prob(prefix, A, r) / d for r in range(max(ref, end - delay + 1), change)}
        x = sum(active.values(), F(0))
        v = max(0, cost - x)
        for h in range(1, change + delay - end):
            y = sum((p for r, p in active.items() if r + delay > end + h), F(0))
            for pr, pq in future(null, h, prefix[-1]):
                v = max(v, (cost * pr - (x - y)) / pq - y)
        best = min(v, best)
    return 1 - best


def snell(prefix, null, price, ref, delay, horizon):
    end = len(prefix) - 1
    dates = horizon - delay + 1
    now = F(0)
    if end >= ref:
        mass = sum(prob(prefix, A, r) for r in range(max(ref, end - delay + 1), min(end + 1, ref + dates)))
        now = mass / dates - price * prob(prefix, null)
    if end == ref + horizon - 1:
        return max(now, 0)
    return max(now, sum(snell((*prefix, bit), null, price, ref, delay, horizon) for bit in (0, 1)))


def test_tiny():
    for ref, delay, horizon in ((1, 2, 4), (2, 3, 5), (1, 4, 4)):
        dates = horizon - delay + 1
        steps = np.arange(1, delay)
        words = list(product((0, 1), repeat=ref + horizon))
        pairs = [(word, s) for word in words for s in range(1, dates + 1)]
        x = np.array([p[0] for p in pairs], dtype=np.uint8)
        s = np.array([p[1] for p in pairs])
        prices = [F(1, 5), F(1), F(3)]
        for null_array, null in zip(NULLS, (A, B, R3), strict=True):
            lookup = tables(null_array, steps)
            approx = evaluate(x, s, null_array, lookup, ref, delay, np.array(prices, float), steps)
            for column, price in enumerate(prices):
                exact = [exact_w(word, onset, null, price, ref, delay) for word, onset in pairs]
                u = (
                    sum(w * prob(word, A, ref + onset - 1) for w, (word, onset) in zip(exact, pairs, strict=True))
                    / dates
                )
                assert snell((), null, price, ref, delay, horizon) <= u <= 1
                gap = approx[:, column] - np.array(exact, float)
                assert gap.min() >= -1e-12 and gap.max() < 1e-5
