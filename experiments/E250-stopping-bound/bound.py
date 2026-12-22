"""Necessary stopping conditions for the increments of the Bayes value."""

from functools import cache
from math import comb

import numpy as np
from numba import njit

NULLS = np.array([[24, 264], [30, 280], [32, 280]], dtype=np.int64)
A = NULLS[0]
Q = np.array([72, 312], dtype=np.int64)
PRICES = np.array([80, 120, 160, 200], dtype=np.float64)
STEPS = np.array([1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160, 191])
EPS = 1e-8


def transition(p):
    return np.column_stack((400 - p, p)) / 400.0


def allocations(loops, runs):
    return comb(loops + runs - 1, runs - 1) if runs else int(loops == 0)


def classes(h, bit):
    """Counts of transition tables on h future edges starting with bit."""
    for jumps in range(h + 1):
        up = (jumps + 1 - bit) // 2
        down = jumps - up
        for ones in range(h - jumps + 1):
            zeros = h - jumps - ones
            n = allocations(zeros, 1 - bit + down) * allocations(ones, bit + up)
            if n:
                yield (zeros, up, down, ones), n


@cache
def counts(h, bit):
    rows, sizes = zip(*classes(h, bit), strict=True)
    assert sum(sizes) == 2**h
    return np.array(rows), np.array(sizes, dtype=np.float64)


def likelihood_table(null, h, bit):
    rows, sizes = counts(h, bit)

    # Repeated multiplication avoids platform-dependent powers for the bounds.
    def mass(p):
        base = np.broadcast_to(transition(p).ravel(), (h, 4))
        powers = np.vstack((np.ones(4), np.cumprod(base, axis=0)))
        return sizes * np.prod(powers[rows, np.arange(4)], axis=1)

    pr = mass(null)
    pq = mass(Q)
    ratio = pq / pr
    order = np.argsort(ratio, kind="stable")
    r, q = np.cumsum(pr[order]), np.cumsum(pq[order])
    assert abs(r[-1] - 1) < 1e-10 and abs(q[-1] - 1) < 1e-10
    # Lower subsets with LR less than the current slope. Any selected subset
    # gives a valid inequality even on ties or rounding of this search key.
    change = np.maximum.accumulate(r - q / ratio[order])
    return np.column_stack((change, r, q))


def tables(null, steps=STEPS):
    max_size = (max(steps) + 1) * (max(steps) + 2) // 2
    table = np.zeros((2, len(steps), max_size, 3))
    lengths = np.zeros((2, len(steps)), dtype=np.int64)
    for bit in (0, 1):
        for j, h in enumerate(steps):
            entries = likelihood_table(null, int(h), bit)
            table[bit, j, : len(entries)] = entries
            lengths[bit, j] = len(entries)
    return table, lengths


@njit
def path_bound(path, s, q_a, r_a, r_q, prices, steps, table, lengths, ref, delay):
    """s is 1-based. The first changed edge ends at path[ref+s-1]."""
    start = ref + s - 1
    dates = len(path) - ref - delay + 1
    past = np.zeros(delay)
    prod = 1.0
    for i in range(1, delay):
        if i < s:
            prod *= q_a[path[start - i - 1], path[start - i]]
            past[i] = past[i - 1] + prod
        else:
            past[i] = past[i - 1]
    ratio = 1.0
    for j in range(1, start):
        ratio *= r_a[path[j - 1], path[j]]
    lower = np.ones(len(prices))
    for j in range(start, start + delay):
        k = start + delay - 1 - j
        bit = path[j]
        ratio *= r_q[path[j - 1], bit]
        x = past[k]
        # past[k] is the total mass in units of the newest date.
        for ci in range(len(prices)):
            if lower[ci] == 0:
                continue
            c = prices[ci] * dates * ratio
            current = max(0.0, c * (1 - EPS) - x * (1 + EPS))
            if current >= lower[ci]:
                continue
            for u in range(len(steps)):
                h = steps[u]
                if h > k:
                    break
                y = past[k - h]
                lost = (x - y) + EPS * x
                if lost >= c:
                    break
                row = table[bit, u]
                pos = np.searchsorted(row[: lengths[bit, u], 0], lost / c, side="right") - 1
                pos = max(0, pos)
                r = row[pos, 1]
                q = row[pos, 2]
                # Inflate the subtractions in the adverse direction, including
                # loss in small differences of large prefixes.
                top = (c * r) * (1 - EPS) - lost
                if top > 0:
                    current = max(current, top / (q * (1 + EPS)) - y * (1 + EPS))
                if current >= lower[ci]:
                    break
            lower[ci] = min(lower[ci], current)
        if lower[-1] == 0 and np.all(lower == 0):
            break
    return 1.0 - lower


@njit
def batch(paths, dates, q_a, r_a, r_q, prices, steps, table, lengths, ref, delay):
    out = np.empty((len(paths), len(prices)))
    for i in range(len(paths)):
        out[i] = path_bound(paths[i], dates[i], q_a, r_a, r_q, prices, steps, table, lengths, ref, delay)
    return out


def evaluate(paths, dates, null, lookup, ref=720, delay=192, prices=PRICES, steps=STEPS):
    a, q, r = map(transition, (A, Q, null))
    values = batch(paths, dates, q / a, r / a, r / q, prices, steps, *lookup, ref, delay)
    if not ((values >= 0) & (values <= 1)).all():
        raise ArithmeticError("W out of range")
    return values


@njit
def generate(uniforms, dates):
    out = np.empty(uniforms.shape, dtype=np.uint8)
    for i in range(len(dates)):
        out[i, 0] = uniforms[i, 0] < 60
        for j in range(1, uniforms.shape[1]):
            cutoff = 24 + 240 * out[i, j - 1] + 48 * int(j >= 719 + dates[i])
            out[i, j] = uniforms[i, j] < cutoff
    return out
