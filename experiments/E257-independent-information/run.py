"""Information bounds and constructive performance as independent data increase."""

import argparse
import hashlib
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
from numba import njit
from scipy.signal import fftconvolve
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
for name in ("E250-stopping-bound", "E255-row-bets"):
    sys.path.insert(0, str(HERE.parent / name))
from bets import LAWS, controls, draw, flags_for, run_bets
from bound import STEPS, A, Q, path_bound, tables, transition
from test_bound import test_tiny

TAIL = 0.01 / 128
CONFIG = [(g, 720) for g in (0, 1, 2, 3, 4, 9, 19, 99)] + [(9, 360), (9, 1440)]
PRICE = np.array([120.0, 160.0, 200.0])


def risk(g, h):
    return A + 400 * np.array([0.0137, 0.043]) / (1 + g * (h - 1) / 1100)


def admission():
    v = np.zeros((2, 720))
    v[:, 0] = [0.85, 0.15]
    for _ in range(719):
        v[1] = np.roll(v[1], 1)
        v = transition(A).T @ v
    mass = v.sum(axis=0)
    out = {}
    for g in range(91, 100):
        space = g * 719
        w = np.ones(1)
        for _ in range(g):
            w = fftconvolve(w, mass)
        assert abs(w.sum() - 1) < 1e-10 and np.abs(w[w < 0]).sum() < 1e-10
        out[str(g)] = float(w[9000 : space - 56500 + 1].sum()) if space >= 65500 else 0.0
    return out


@njit
def banks(uniforms):
    n = len(uniforms)
    tape = np.empty((n, 2, 99 * 719 + 1), np.int32)
    sizes = np.zeros((n, 100, 2), np.int32)
    for i in range(n):
        tape[i, :, 0] = 0
        for g in range(99):
            a = sizes[i, g, 0]
            b = sizes[i, g, 1]
            x = uniforms[i, g, 0] < 1500
            for j in range(1, 720):
                if x:
                    x = uniforms[i, g, j] < 6600
                    tape[i, 1, b + 1] = tape[i, 1, b] + x
                    b += 1
                else:
                    x = uniforms[i, g, j] < 600
                    tape[i, 0, a + 1] = tape[i, 0, a] + x
                    a += 1
            sizes[i, g + 1, 0] = a
            sizes[i, g + 1, 1] = b
    return tape, sizes


@njit
def dual(x, s, tape, sizes, qa, ra, rq, table, lens):
    w = np.zeros((len(x), 3))
    for i in range(len(x)):
        v = 0.0
        for b in range(2):
            n = sizes[i, b]
            y = tape[i, b, n]
            v += y * math.log(ra[b, 1]) + (n - y) * math.log(ra[b, 0])
        w[i] = path_bound(x[i], s[i], qa, ra, rq, PRICE * math.exp(min(100.0, v)), STEPS, table, lens, 720, 192)
    return w


def sample(seed, n):
    rng, dates, data = [np.random.default_rng([seed, i]) for i in range(3)]
    s = dates.integers(1, 530, n)
    cfg = []
    for g, h in CONFIG:
        null = risk(g, h)
        a, q, r = map(transition, (A, Q, null))
        cfg.append((q / a, r / a, r / q, *tables(null)))
    sums = np.zeros((len(CONFIG), 3))
    events = np.zeros((len(CONFIG), 3), int)
    digest = hashlib.sha256()
    for lo in range(0, n, 100):
        onset = s[lo : lo + 100]
        u = rng.integers(10000, size=(len(onset), 1440), dtype=np.uint16)
        x = draw(u, onset, LAWS[1])
        flags = flags_for(x, lo == 0)
        uu = data.integers(10000, size=(len(x), 108 * 720), dtype=np.uint16)
        first = uu[:, : 9 * 1440].reshape(len(x), 9, 1440)
        core = np.concatenate([first[:, :, :720], uu[:, 9 * 1440 :].reshape(len(x), 90, 720)], axis=1)
        all_tapes, rows = banks(core)
        for j, (g, h) in enumerate(CONFIG):
            if h != 720:
                tape, size = controls(first[:, :, :h], LAWS[0])
            else:
                size = rows[:, g]
                tape = all_tapes[:, :, : g * 719 + 1]
            if n == 100 and g in (1, 9, 99) and h == 720:
                t, v = controls(core[:3, :g], LAWS[0])
                assert np.array_equal(v, size[:3])
                for k in range(3):
                    for z in range(2):
                        until = v[k, z] + 1
                        assert np.array_equal(t[k, z, :until], tape[k, z, :until])
                    ratio = cfg[j][1]
                    check = 0.0
                    for bits in core[k, :g]:
                        path = np.empty(720, int)
                        path[0] = bits[0] < 1500
                        for idx in range(1, 720):
                            path[idx] = bits[idx] < (6600 if path[idx - 1] else 600)
                        check += np.log(ratio[path[:-1], path[1:]]).sum()
                    condensed = 0.0
                    for z in range(2):
                        used = size[k, z]
                        y = tape[k, z, used]
                        condensed += y * math.log(ratio[z, 1]) + (used - y) * math.log(ratio[z, 0])
                    assert abs(condensed - check) < 1.0e-9
            w = dual(x, onset, tape, size, *cfg[j])
            assert np.all((w >= 0) & (w <= 1))
            sums[j] += w.sum(axis=0)
            digest.update(w)
            if g:
                out, _, gap = run_bets(x, tape, size, flags)
                assert gap > 1e-10
                t = out[:, 0]
                events[j] += np.array([np.sum((t >= onset) & (t < onset + 192)), np.sum(out[:, 2] > 0), np.sum(t == 0)])
                digest.update(out)
        if lo % 10000 == 0:
            print(seed, lo, flush=True)
    stats = []
    radius = math.sqrt(math.log(1 / TAIL) / (2 * n)) + 1e-8
    for j, (g, h) in enumerate(CONFIG):
        mu = sums[j] / n
        best = float(min(1.0, np.min(mu + PRICE / 2000) + radius))
        hits, short, none = map(int, events[j])
        item = {"g": g, "h": h, "R": (risk(g, h) / 400).tolist(), "means": mu.tolist(), "upper": best}
        if g:
            item.update(
                hits=hits,
                short=short,
                silent=none,
                rate=hits / n,
                lo=float(beta.ppf(TAIL, hits, n - hits + 1)) if hits else 0.0,
                hi=float(beta.isf(TAIL, hits + 1, n - hits)) if hits < n else 1.0,
            )
        stats.append(item)
    return {"seed": seed, "n": n, "radius": radius, "sha256": digest.hexdigest(), "rows": stats}


def save(name, d, verify):
    f = HERE / name
    if f.exists() or verify:
        assert json.loads(f.read_text(encoding="utf-8")) == d
    else:
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    test_tiny()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    pilot = {
        "protocol": hashlib.sha256(protocol.encode()).hexdigest(),
        "bank": admission(),
        "pilot": sample(25701, 100),
    }
    print("pilot", pilot["bank"], perf_counter() - start, flush=True)
    save("results/pilot.json", pilot, args.verify)
    series = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for d in pool.map(sample, [25711, 25712], [60000, 60000]):
            save(f"results/{d['seed']}.json", d, args.verify)
            series.append(d)
    save("report/summary.json", {"pilot": pilot, "main": series}, args.verify)
    print(perf_counter() - start)


if __name__ == "__main__":
    main()
