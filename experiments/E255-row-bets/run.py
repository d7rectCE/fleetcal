"""Prespecified repetition over complete histories and a monitored address."""

import argparse
import hashlib
import itertools
import json
from fractions import Fraction as F
from time import perf_counter

import numpy as np
from bets import HERE, LAWS, controls, draw, flags_for, run_bets
from scipy.stats import beta

TAIL = 0.05 / 64


def tiny():
    results = []
    for h, r, g in ((3, 1, 1), (3, 2, 2), (4, 1, 3)):
        atom = {}
        for bits in itertools.product((0, 1), repeat=h * (r + 1)):
            e = F(1)
            best = e
            mass = F(1)
            for j in range(h):
                row = bits[j * (r + 1) : (j + 1) * (r + 1)]
                y = row[0]
                k = sum(row)
                q = F(g * k, r + 1 - k + g * k)
                u = F(g, 3 + g)
                mass *= (u if y else 1 - u) * F(1, 4) ** (k - y) * F(3, 4) ** (r - k + y)
                e *= F(3**y, 1 + 2 * q)
                best = max(best, e)
            atom[1 / best] = atom.get(1 / best, F(0)) + mass
        total = F(0)
        for p in sorted(atom):
            total += atom[p]
            assert total <= p
        assert total == 1
        results.append({"h": h, "r": r, "gamma": g, "words": 2 ** (h * (r + 1)), "levels": len(atom)})
    return results


def ci(z, n):
    return {
        "count": int(z),
        "rate": float(z / n),
        "lo": float(beta.ppf(TAIL, z, n - z + 1)) if z else 0.0,
        "hi": float(beta.isf(TAIL, z + 1, n - z)) if z < n else 1.0,
    }


def scalar(path, bank, uu, u, s, law, flags, expected):
    a = [int(uu[0] < law[0])]
    for j in range(1, len(path)):
        a.append(int(uu[j] < law[1 + a[-1] + (2 if j >= 719 + s else 0)]))
    assert np.array_equal(a, path)
    tapes = [[], []]
    for v in u:
        last = int(v[0] < law[0])
        for draw0 in v[1:]:
            b = int(draw0 < law[1 + last])
            tapes[last].append(b)
            last = b
    for i, seq in enumerate(tapes):
        np.testing.assert_array_equal(np.cumsum(seq), bank[i, 1 : len(seq) + 1])
    p = []
    count = []
    for i in range(2):
        data = [v for z, v in itertools.pairwise(a[:720]) if z == i]
        p.append((sum(data) + 0.5) / (len(data) + 1))
        v = len(data) / 719
        count.append(max(1, int(0.95 * 99 * 719 * max(0.005, v - 0.05) / (720 * min(1, v + 0.28)))))
    active = []
    pos = [0, 0]
    first = [0, 0, 0, count[1]]
    for t in range(1, 721):
        z, v = a[t + 718 : t + 720]
        rr = count[z]
        block = tapes[z][pos[z] : pos[z] + rr]
        if len(block) < rr:
            first[2] = t
            break
        pos[z] += rr
        q = min(0.9 + 0.1 * p[z], p[z] + 0.3 * (1 - p[1] + p[0]))
        lam = q * (1 - p[z]) / (p[z] * (1 - q))
        factor = lam**v * (1 + rr) / (1 + rr + (lam - 1) * (sum(block) + v))
        if t <= 529:
            active.append(1.0)
        active = [f * factor for f in active]
        if sum(active) + max(0, 529 - t) >= 2000 * 529:
            if not first[1]:
                first[1] = t
            if flags[t - 1] and not first[0]:
                first[0] = t
    assert np.array_equal(first, expected)


def simulate(seed, index, n):
    r, d, b = [np.random.default_rng([seed, i]) for i in range(3)]
    s = d.integers(1, 530, n)
    law = LAWS[index]
    hist = hashlib.sha256()
    data = []
    for start in range(0, n, 200):
        onset = s[start : start + 200]
        u = r.integers(10000, size=(len(onset), 1440), dtype=np.uint16)
        uu = b.integers(10000, size=(len(onset), 99, 720), dtype=np.uint16)
        x = draw(u, onset, law)
        flags = flags_for(x, start == 0)
        tape, sizes = controls(uu, law)
        out, minimum, gap = run_bets(x, tape, sizes, flags)
        assert gap > 1e-10
        if start == 0:
            scalar(x[0], tape[0], u[0], uu[0], onset[0], law, flags[0], out[0])
        assert np.array_equal(minimum <= 0.0005, out[:, 1] > 0)
        hist.update(out)
        data.append(out)
    z = np.vstack(data)
    outcome = {
        "law": ["A", "U", "B_change", "F_change"][index],
        "n": n,
        "hash": hist.hexdigest(),
        "shortage": int((z[:, 2] > 0).sum()),
    }
    for l, name in enumerate(("OR", "without_flag")):
        t = z[:, l]
        hits = (t >= s) & (t < s + 192) if index else t > 0
        outcome[name] = ci(hits.sum(), n)
        if index:
            outcome[name].update(
                early=int(((t > 0) & (t < s)).sum()), late=int((t >= s + 192).sum()), silent=int((t == 0).sum())
            )
    print(seed, outcome["law"], outcome["OR"]["rate"], outcome["shortage"], flush=True)
    return outcome


def save(name, d, verify):
    f = HERE / name
    if verify or f.exists():
        assert json.loads(f.read_text(encoding="utf-8")) == d
    else:
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    t = perf_counter()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    pilot = {
        "protocol": hashlib.sha256(protocol.encode()).hexdigest(),
        "tiny": tiny(),
        "tests": [simulate(25501, i, 2000) for i in range(3)],
    }
    save("results/pilot.json", pilot, args.verify)
    assert pilot["tests"][1]["OR"]["count"] > 0
    data = []
    for seed in [25511, 25512]:
        row = {"seed": seed, "series": [simulate(seed, i, 40000) for i in range(4)]}
        save(f"results/{seed}.json", row, args.verify)
        data.append(row)
    save("report/summary.json", {"pilot": pilot, "main": data, "tail": TAIL}, args.verify)
    print(perf_counter() - t)


if __name__ == "__main__":
    main()
