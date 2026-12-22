"""First candidate and null likelihood for all observed transitions."""

import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
for sub in ("E249-deadline-mixture", "E250-stopping-bound"):
    sys.path.insert(0, str(HERE.parent / sub))
from bound import STEPS, A, Q, path_bound, tables, transition
from core import e, mask, scores

sys.path.insert(0, str(HERE))
__all__ = [
    "STEPS",
    "A",
    "Q",
    "batches",
    "candidates",
    "histories",
    "masses",
    "path_bound",
    "risk",
    "select",
    "tables",
    "transition",
]


def risk(g):
    return A + 400 * np.array([0.0137, 0.043]) / (1 + g * 719 / 1100)


@njit
def draw(u, dates, law):
    x = np.zeros(u.shape, np.uint8)
    for i in range(len(x)):
        x[i, 0] = u[i, 0] < 60
        for j in range(1, 1440):
            a = x[i, j - 1]
            if law == 1:
                p = 30 + 250 * a
            else:
                p = 24 + 240 * a + 48 * int(law == 2 and j >= 719 + dates[i])
            x[i, j] = u[i, j] < p
    return x


@njit
def histories(u, law):
    y = np.zeros((len(u), 4), np.int64)
    for i in range(len(u)):
        for k in range(u.shape[1]):
            a = int(u[i, k, 0] < 60)
            for j in range(1, 720):
                p = 30 + 250 * a if law == 1 else 24 + 240 * a
                b = int(u[i, k, j] < p)
                y[i, 2 * a + b] += 1
                a = b
    return y


def batches(seed, law, n, g=19):
    rng, days, peers = [np.random.default_rng([seed, law, i]) for i in range(3)]
    for start in range(0, n, 2000):
        if (HERE / "STOP").exists():
            raise InterruptedError
        m = min(n - start, 2000)
        dates = days.integers(1, 530, m)
        x = draw(rng.integers(400, size=(m, 1440), dtype=np.uint16), dates, law)
        u = peers.integers(400, size=(m, g, 720), dtype=np.uint16)
        bank = histories(u, law)
        off, t = e.histories(x)
        if not start:
            e.check_reference(x, off, t, 2)
            for i in range(2):
                b = np.zeros((g, 720), int)
                b[:, 0] = u[i, :, 0] < 60
                for j in range(1, 720):
                    b[:, j] = u[i, :, j] < ((30 + 250 * b[:, j - 1]) if law == 1 else (24 + 240 * b[:, j - 1]))
                assert np.array_equal(bank[i], np.bincount((b[:, :-1] * 2 + b[:, 1:]).ravel(), minlength=4))
        yield x, dates, bank, mask(off, t)


@njit
def mle(a, b, p):
    n = a + b
    return (a * math.log(a / (n * (1 - p))) if a else 0.0) + (b * math.log(b / (n * p)) if b else 0.0)


@njit
def select(x, flags, bank, weights, config, lograt):
    # config: decay id, price scale, regularizer, threshold, max weight
    out = np.zeros((len(x), len(config), 7))
    for i, path in enumerate(x):
        z = np.empty((len(weights), 720, 3))
        for l in range(len(weights)):
            z[l] = scores(path, 720, 192, weights[l])
        v = bank[i].copy()
        todo = len(config)
        for j in range(1, 1440):
            v[2 * path[j - 1] + path[j]] += 1
            t = j - 720
            if t < 0 or not flags[i, t]:
                continue
            prof = mle(v[0], v[1], 0.06) + mle(v[2], v[3], 0.66)
            mix = z[0, t, 0]
            if prof - math.log(mix) > 3:
                continue
            a = v[1] / (v[0] + v[1])
            b = v[3] / (v[2] + v[3]) if v[2] + v[3] else 0.0
            if a < 0.03 or a > 0.10 or b < 0.50 or b > 0.80 or v[2] + v[3] > 0.3 * (j + bank[i].sum()):
                continue
            cost = math.exp(prof) / mix
            linear = 0.0
            for r in range(4):
                linear += lograt[r] * v[r]
            for l in range(len(config)):
                if out[i, l, 0] or cost > config[l, 4]:
                    continue
                level = z[int(config[l, 0]), t, 2] * math.exp(-config[l, 1] * linear - config[l, 2] * prof)
                if level >= config[l, 3]:
                    out[i, l, 0] = t + 1
                    out[i, l, 1] = level / config[l, 3]
                    out[i, l, 2] = 1 / mix
                    out[i, l, 3:] = v
                    todo -= 1
            if todo == 0:
                break
    return out


def candidates(data, decays, params, g=19):
    x, _, bank, flags = data
    rat = np.log(transition(risk(g)) / transition(A)).ravel()
    return select(x, flags, bank, np.exp(-np.arange(721) / np.array(decays)[:, None]), np.array(params, float), rat)


def masses(records, ax, ay):
    v = records[:, 3:]

    def side(axis, idx, p):
        return np.exp(np.outer(v[:, idx], np.log((1 - axis) / (1 - p))) + np.outer(v[:, idx + 1], np.log(axis / p)))

    return (side(ax, 0, 0.06) * records[:, 2, None]).T @ side(ay, 2, 0.66)
