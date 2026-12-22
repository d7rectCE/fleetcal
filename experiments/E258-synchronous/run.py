"""E258. Conditional evidence in synchronous Markov strata."""

import argparse
import hashlib
import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import numpy as np
from numba import njit
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E255-row-bets"))
from bets import LAWS, draw, flags_for, plan

CASES = ("A", "U", "wave", "A_bad", "U_bad", "U_history")
TAIL = 0.05 / 24


def small():
    checked = 0
    for m, c, g in product(range(1, 5), range(3), (1, 2)):
        for peers in product([F(1, 4), F(1, 2)], repeat=m - 1):
            means = (F(g, g + 3),) + peers
            expectation = 0
            for bits in product([0, 1], repeat=m):
                mass = F(1)
                for x, p in zip(bits, means, strict=True):
                    mass *= p if x else 1 - p
                factors = []
                for rogue in product([0, 1], repeat=c):
                    k = sum(bits) + sum(rogue)
                    upper = F(g * k, g * k + max(0, m - k))
                    factors.append(3 ** bits[0] / (1 + 2 * upper))
                    checked += 1
                expectation += mass * max(factors)
            assert expectation <= 1
    return checked


def neighbors(gen, x, s, case):
    bad = 2 if case.endswith("_bad") else 0
    n = len(x)
    prev = np.full(n, 99) if case == "U_history" else gen.binomial(99 - bad, 0.15, n)
    size = np.empty((n, 720), np.int16)
    total = np.empty_like(size)
    for t in range(720):
        step = 0.12 * (s <= t + 1) if case == "wave" else 0.0
        a = gen.binomial(99 - bad - prev, 0.06 + step)
        b = gen.binomial(prev, 0.66 + step)
        i = x[:, 719 + t]
        size[:, t] = 1 + np.where(i, prev, 99 - prev)
        total[:, t] = x[:, 720 + t] + np.where(i, b, a)
        prev = a + b
    return size, total, bad


@njit
def detect(paths, flags, size, total, c):
    out = np.zeros(len(paths), np.int16)
    trace = np.empty(720)
    gap = 1e10
    for i, x in enumerate(paths):
        _, lam = plan(x, 0)
        z = 0.0
        for j in range(720):
            y = x[720 + j]
            v = lam[x[719 + j]]
            k = total[i, j]
            d = max(size[i, j] - c, k)
            u = k / d if d else 1.0
            z = (z + int(j < 529)) * (v if y else 1.0) / (1 + (v - 1) * u)
            e = (z + max(0, 528 - j)) / 529
            if i == 0:
                trace[j] = e
            gap = min(gap, abs(e / 2000 - 1))
            if flags[i, j] and not out[i] and e >= 2000:
                out[i] = j + 1
    return out, trace, gap


def direct(x, size, total, c, trace):
    _, lam = plan(x, 0)
    active = []
    for j in range(720):
        if j < 529:
            active.append(1.0)
        k = int(total[j])
        d = max(k, int(size[j]) - c)
        u = F(k, d) if d else F(1)
        v = lam[x[719 + j]]
        factor = v ** int(x[720 + j]) / (1 + (v - 1) * float(u))
        active = [a * factor for a in active]
        np.testing.assert_allclose((sum(active) + 529 - len(active)) / 529, trace[j], rtol=1e-11, atol=1e-13)


def sample(seed, n, case):
    gen, dates, neigh = [np.random.default_rng([seed, i]) for i in range(3)]
    s = dates.integers(1, 530, n)
    alerts = []
    for start in range(0, n, 1000):
        onset = s[start : start + 1000]
        x = draw(
            gen.integers(10000, size=(len(onset), 1440), dtype=np.uint16), onset, LAWS[int(not case.startswith("A"))]
        )
        flags = flags_for(x, start == 0)
        size, total, c = neighbors(neigh, x, onset, case)
        assert np.all((size >= 1) & (total >= 0) & (total <= size) & (size <= 100))
        out, trace, gap = detect(x, flags, size, total, c)
        assert gap > 1e-10
        if start == 0:
            direct(x[0], size[0], total[0], c, trace)
        alerts.append(out)
    t = np.concatenate(alerts)
    changed = case.startswith("U")
    hits = int(((t >= s) & (t < s + 192)).sum() if changed else (t > 0).sum())
    d = {
        "case": case,
        "n": n,
        "hits": hits,
        "rate": hits / n,
        "lo": float(beta.ppf(TAIL, hits, n - hits + 1)) if hits else 0.0,
        "hi": float(beta.isf(TAIL, hits + 1, n - hits)) if hits < n else 1.0,
        "digest": hashlib.sha256(t).hexdigest(),
    }
    if changed:
        d.update(early=int(((t > 0) & (t < s)).sum()), late=int((t >= s + 192).sum()), silent=int((t == 0).sum()))
        assert hits + d["early"] + d["late"] + d["silent"] == n
    print(seed, case, hits, flush=True)
    return d


def save(name, data, verify):
    f = HERE / name
    if verify or f.exists():
        assert json.loads(f.read_text(encoding="utf-8")) == data
    else:
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    v = parser.parse_args().verify
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    pilot = {
        "protocol": hashlib.sha256(protocol.encode()).hexdigest(),
        "checked": small(),
        "tests": [sample(25801, 1000, c) for c in CASES],
    }
    save("results/pilot.json", pilot, v)
    assert pilot["tests"][1]["hits"] > 0
    main = []
    for seed in [25811, 25812]:
        row = {"seed": seed, "series": [sample(seed, 40000, c) for c in CASES]}
        save(f"results/{seed}.json", row, v)
        main.append(row)
    save("report/summary.json", {"pilot": pilot, "main": main, "tail": TAIL}, v)


if __name__ == "__main__":
    main()
