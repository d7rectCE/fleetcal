"""Синтетические парки и независимые проверки E165."""

import itertools
import math

import numpy as np
from numba import njit, prange
from prospective import self_test
from river import drift
from stream import RULES, FlagMonitor, evaluate, park_p, paths, ph_flags, tables

SEEDS = (165013, 165914)
T = 1024
K = 5
NAMES = ("null", "stress", "one25", "one45", "all25", "all45", "pulse", "late")
SCOPES = ("local100", "local5", "global5", "second5")
BLOCK = 1000


def scenario(name):
    if name not in NAMES:
        raise ValueError(name)
    return (
        40000 if name == "null" else 4000,
        769 if name == "late" else 513,
        24 if name == "pulse" else T,
        0.25 if name.endswith("25") else 0.45,
        0 if name in ("null", "stress") else (5 if name.startswith("all") else 1),
    )


@njit
def generate(u, onset, duration, a, changed, stress):
    bits = np.empty((K, T), np.uint8)
    high = False
    for t in range(T):
        if stress and t > 0 and u[t, 7] < 0.01:
            high = not high
        for k in range(K):
            p = 0.10
            if stress:
                p = 0.45 if high else 0.04
            elif t:
                x = bits[k, t - 1]
                p = 0.075 + 0.25 * x
                if k < changed and onset <= t + 1 < onset + duration:
                    p = a + 0.25 * (1 - a) * x
            bits[k, t] = (u[t, 1] if u[t, 0] < 0.5 else u[t, k + 2]) < p
    return bits


@njit(inline="always")
def _first(x, cutoff):
    for t in range(len(x)):
        if x[t] >= cutoff:
            return t + 1
    return 0


@njit(parallel=True)
def experiment(u, onset, duration, a, changed, stress, left, right):
    # Первые времена local100, local5 по всем 5, global5.
    times = np.zeros((len(u), 7, K + 2), np.int16)
    for i in prange(len(u)):
        bits = generate(u[i], onset, duration, a, changed, stress)
        sums = np.zeros((7, T))
        for k in range(K):
            scores = evaluate(bits[k], ph_flags(bits[k]), left, right)
            for m in range(7):
                if k == 0:
                    times[i, m, 0] = _first(scores[m], 1 if m < 2 else 2000)
                times[i, m, k + 1] = _first(scores[m], 1 if m < 2 else 100)
                sums[m] += scores[m]
        for m in range(7):
            times[i, m, K + 1] = _first(sums[m], 1 if m < 2 else 100)
    return times


def sample(seed, name, block, n):
    _, start, span, a, changed = scenario(name)
    rng = np.random.default_rng([seed, NAMES.index(name), block])
    u = rng.random((n, T, 8))
    return experiment(u, start, span, a, changed, name == "stress", *tables(T))


def direct(bits, markov):
    """Медленный пересчёт по всем возможным моментам изменения, без рекурсии."""
    steps = list(itertools.pairwise(bits))
    counts = [[0, 0], [0, 0]]
    pre = [1.0]
    for x, y in steps:
        row = counts[x if markov else 0]
        pre.append(pre[-1] * (row[y] + 0.5) / (sum(row) + 1))
        row[y] += 1
    den = math.prod((j / sum(row)) ** j for row in counts for j in row if j)
    num = pre[-1] * 256 / (256 + len(steps))
    for j in range(len(steps)):
        for a in (0.25, 0.45, 0.65):
            value = pre[j] * 256 / ((256 + j) * (257 + j) * 3)
            for x, y in steps[j:]:
                prob = a + 0.25 * (1 - a) * x if markov else a
                value *= prob if y else (1 - prob)
            num += value
    return num / den


def smoke():
    self_test()
    rng = np.random.default_rng(413)
    checked = 0
    flags_total = 0
    for name in NAMES:
        _, start, span, a, changed = scenario(name)
        for _ in range(3):
            panel = generate(rng.random((T, 8)), start, span, a, changed, name == "stress")
            for x in panel:
                ph = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
                ref = []
                for bit in x:
                    ph.update(int(bit))
                    ref.append(ph.drift_detected)
                f = ph_flags(x)
                np.testing.assert_array_equal(f, ref)
                flags_total += int(f.sum())
                checked += len(x)
            monitor = FlagMonitor()
            instant = FlagMonitor(0)
            x = panel[0]
            f = ph_flags(x)
            fast = paths(x, f)
            for t, bit in enumerate(x):
                for m, target in [(monitor, 3), (instant, 2)]:
                    m.update(bit, f[t])
                    np.testing.assert_allclose(m.evidence, fast[target, t], rtol=2e-10)
            assert park_p([monitor]) == 1 / max(1, monitor.evidence)
            np.testing.assert_allclose(monitor.running_p, 1 / max(1, fast[3].max()), rtol=2e-10)
        unit = sample(8, name, 0, 3)
        assert unit.shape == (3, len(RULES), K + 2) and unit.min() >= 0 and unit.max() <= T
        if changed:
            noise = rng.random((T, 8))
            null = generate(noise, start, span, a, 0, False)
            alt = generate(noise, start, span, a, changed, False)
            np.testing.assert_array_equal(null[changed:], alt[changed:])
            np.testing.assert_array_equal(null[:, : start - 1], alt[:, : start - 1])
    for n in (80, 175, 256):
        x = (rng.random(n) < 0.07).astype(np.uint8)
        x[-50:] = rng.random(50) < 0.6
        f = np.ones(n, np.uint8)
        fast = paths(x, f)
        for j, markov in [(3, True), (6, False)]:
            np.testing.assert_allclose(fast[j, -1], direct(x.tolist(), markov), rtol=1e-10)
        np.testing.assert_array_equal(paths(x, np.zeros_like(f))[[2, 3, 5, 6]], 0)
    # Поэлементная сверка номеров первых пересечений, в том числе парковой суммы.
    noise = rng.random((5, T, 8))
    first = experiment(noise, 513, T, 0.45, 1, False, *tables(T))
    for i, u in enumerate(noise):
        panel = generate(u, 513, T, 0.45, 1, False)
        scores = np.array([paths(x, ph_flags(x)) for x in panel])
        for m in range(len(RULES)):
            check = [scores[0, m], *scores[:, m], scores[:, m].sum(axis=0)]
            for j, z in enumerate(check):
                crossing = np.flatnonzero(z >= (1 if m < 2 else (2000 if j == 0 else 100)))
                assert first[i, m, j] == (1 + crossing[0] if crossing.size else 0)
    assert flags_total > 0
    return {"river_updates": checked, "river_flags": flags_total, "scenarios": len(NAMES), "direct_ratios": 6}
