"""Frozen E260 simulation. Writes immutable records, never randomizes on replay."""

import hashlib
import math

import numpy as np
from kernel import HERE, STEPS, A, Q, batches, path_bound, risk, select, tables, transition
from numba import njit

PRICE = np.arange(100.0, 201.0, 20.0)
WEIGHTS = np.exp(-np.arange(721)[None, :] / 13)
PARAM = np.array([[0, 1, 0.045, 106.5, 0.08]])
LOG = np.log(transition(np.array([0.061, 0.664]) * 400) / transition(A)).ravel()


@njit
def limits(x, dates, hist, qa, ra, rq, tab, lens):
    v = np.empty((len(x), 6))
    for i in range(len(x)):
        cost = 0.0
        for j in range(4):
            cost += hist[i, j] * math.log(ra[j // 2, j % 2])
        v[i] = path_bound(x[i], dates[i], qa, ra, rq, PRICE * math.exp(min(100.0, cost)), STEPS, tab, lens, 720, 192)
    return v


def direct(data, events, ten=False):
    x, _dates, bank, flags = data
    rat = np.array([0.939 / 0.94, 0.061 / 0.06, 0.336 / 0.34, 0.664 / 0.66])
    if ten:
        rat = np.array([0.9382 / 0.94, 0.0618 / 0.06, 0.333 / 0.34, 0.667 / 0.66])
    penalty, threshold = (0.04, 108) if ten else (0.045, 106.5)
    for i, path in enumerate(x):
        v = bank[i] + np.bincount(2 * path[:719] + path[1:720], minlength=4)
        lr = np.array([41 / 47, 3, 11 / 17, 39 / 33])[2 * path[719:-1] + path[720:]]
        first = 0
        for t in np.flatnonzero(flags[i]) + 1:
            vs = v + np.bincount(2 * path[719 : 719 + t] + path[720 : 720 + t], minlength=4)
            back = np.cumprod(lr[:t][::-1])[::-1][:529]
            mix = (back.sum() + 529 - len(back)) / 529
            j = max(0, t - 192)
            d = back[j:] @ np.exp(-(np.arange(j, len(back)) + 192 - t) / 13) / 529
            nr = vs.reshape(2, 2)
            p = nr / nr.sum(axis=1, keepdims=True)
            if not (0.03 <= p[0, 1] <= 0.10 and 0.5 <= p[1, 1] <= 0.8 and nr[1].sum() <= 0.3 * nr.sum()):
                continue
            prof = (nr * np.log(p / transition(A))).sum()
            score = d * math.exp(-vs @ np.log(rat) - penalty * prof)
            if score >= threshold and math.exp(prof) / mix <= 0.08:
                first = t
                np.testing.assert_allclose(events[i, 1:], [score / threshold, 1 / mix, *vs], rtol=1e-10)
                break
        assert first == events[i, 0]


def simulate(seed, law, n, lookup=None, verify=False, small=False, root=HERE, ten=False):
    g = 9 if ten else 19
    param = np.array([[0, 1, 0.04, 108.0, 0.08]]) if ten else PARAM
    log = np.log(transition(np.array([0.0618, 0.667]) * 400) / transition(A)).ravel() if ten else LOG
    out = []
    h = hashlib.sha256()
    for data in batches(seed, law, n, g):
        if (root / "STOP").exists():
            raise InterruptedError
        x, dates, bank, flags = data
        for a in data:
            h.update(a.tobytes())
        events = select(x, flags, bank, WEIGHTS, param, log)[:, 0]
        if not out:
            direct(tuple(a[:40] for a in data), events[:40], ten)
        cols = [events, dates[:, None]]
        if lookup is not None:
            a, r, q = map(transition, (A, risk(g), Q))
            val = limits(x, dates, bank, q / a, r / a, r / q, *lookup)
            assert np.all((val >= 0) & (val <= 1))
            cols.append(val)
        out.append(np.column_stack(cols))
        if len(out) % 100 == 0:
            print(seed, law, len(out) * 2000, flush=True)
    a = np.concatenate(out)
    if small:
        return [int(sum(a[:, 0] > 0)), h.hexdigest()]
    fn = root / "results" / f"{seed}-{law}.npy"
    if verify:
        assert np.array_equal(a, np.load(fn))
        assert h.hexdigest() == fn.with_suffix(".sha256").read_text(encoding="ascii")
    else:
        with fn.open("xb") as f:
            np.save(f, a)
        with fn.with_suffix(".sha256").open("x", encoding="ascii") as f:
            f.write(h.hexdigest())
    print(seed, law, n, h.hexdigest(), flush=True)


def series(i, verify):
    simulate(26021 + i, 2, 800000, verify=verify)
    tab = tables(risk(19))
    for law in [2, 0, 1]:
        simulate(26011 + i, law, 400000 if law == 2 else 40000, tab if law == 2 else None, verify)


def check():
    from test_bound import test_tables, test_tiny

    test_tables()
    test_tiny()
    tab = tables(risk(19))
    return [simulate(26001, law, 120, tab if law == 2 else None, small=True) for law in range(3)]


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "check":
        print(check())
    else:
        series(int(sys.argv[1]), "--verify" in sys.argv)
