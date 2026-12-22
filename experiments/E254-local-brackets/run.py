"""One-command E254. All statistical decisions use prefixes only."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
import argparse
import hashlib
import json
import math
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

import numpy as np
from local import EPS, FIXED, GRID, HERE, TAIL, D, accumulate, certificate, max_rho, scan
from scipy.stats import beta

from bound import evaluate, tables  # isort: skip
from core import check_generator, e, mask  # isort: skip
from stream_core import _draw  # isort: skip
from test_bound import test_tiny  # isort: skip

PRICES = np.array([0.2, 0.5, 1.0, 120.0, 160.0, 200.0])
NAMES = ("known", "rho_fixed", "free")
LAWS = np.vstack((np.array([0.06, 0.66]), D)) * 400


def tiny():
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("tiny249", HERE.parent / "E249-deadline-mixture/checks.py")
    small = module_from_spec(spec)
    spec.loader.exec_module(small)
    out = small.tiny()
    test_tiny()
    for word in ((1, 1, 1, 0), (0, 0, 0, 0, 0), (0, 1, 0, 0, 1, 1, 0)):
        x = np.array(word)
        n = np.bincount(2 * x[:-1] + x[1:], minlength=4)

        def value(u, n=n):
            return np.prod(
                ((1 - u) / 0.94) ** n[0] * (u / 0.06) ** n[1] * ((0.4 - u) / 0.34) ** n[2] * ((0.6 + u) / 0.66) ** n[3]
            )

        for lo, hi in ((0.0, 0.025), (0.14, 0.4), (0.0, 0.4)):
            assert max(value(t) for t in np.linspace(lo, hi, 101)) <= math.exp(max_rho(n, lo, hi)) + 1e-10
        for a, b in zip(FIXED[:-1:40], FIXED[1::40], strict=True):
            assert value((a + b) / 2) <= max(value(a), value(b)) * math.exp(1439 * (b - a) ** 2 / (8 * a * a))
    return out


def simulate(seed, law, n):
    rng, dates = [np.random.default_rng(np.random.SeedSequence([seed, law, i])) for i in range(2)]
    s = dates.integers(1, 530, n, dtype=np.int64) if law == 3 else np.zeros(n, dtype=np.int64)
    h = hashlib.sha256()
    m = min(n, 150000)
    lookup = [tables(r) for r in LAWS] if law == 3 else []
    w = np.zeros((3, 6))
    grid = [np.zeros((2, len(FIXED))), np.zeros((2, len(GRID[0]), len(GRID[1])))]
    outer = np.zeros((2, 6))
    hits = np.zeros(2, np.int64)
    gap = 1.0e10
    for part in range(0, n, 5000):
        onset = s[part : part + 5000]
        u = rng.integers(400, size=(len(onset), 1440), dtype=np.int64)
        x = _draw(u, law, onset)
        h.update(np.packbits(x, axis=1))
        off, tick = e.histories(x)
        if part == 0:
            e.check_reference(x, off, tick, 3)
            check_generator(seed, law, x[:2], s[:2])
        counts, stops, weight, outside, near = scan(x, mask(off, tick))
        gap = min(gap, near)
        if law != 3:
            hits += (stops > 0).sum(axis=1)
            continue
        hits += ((stops >= onset) & (stops < onset + 192)).sum(axis=1)
        if part < m:
            for j, r in enumerate(LAWS):
                w[j] += evaluate(x, onset, r, lookup[j], prices=PRICES).sum(axis=0)
        assert np.all(outside <= 20 / 99 + 1.0e-10)
        outer += np.stack([outside.sum(axis=0), (outside * outside).sum(axis=0)])
        for k in range(2):
            grid[k] += accumulate(counts[k], weight[k], k)
        if part % 200000 == 0:
            print(seed, part, len(x), gap, flush=True)
    if gap < 1e-10:
        raise ArithmeticError("threshold rounding audit required")
    result = {
        "seed": seed,
        "law": law,
        "n": n,
        "bits_sha256": h.hexdigest(),
        "dates": hashlib.sha256(s).hexdigest(),
        "gap": gap,
        "hits": hits.tolist(),
    }
    if law != 3:
        return result
    radius = math.sqrt(math.log(1 / TAIL) / (2 * m)) + EPS
    for j, key in enumerate(NAMES):
        v = w[j] / m
        power = {
            "W": v.tolist(),
            "upper_one": min(1.0, float((v[:3] + 0.05 * PRICES[:3]).min() + radius)),
            "upper_fleet": min(1.0, float((v[3:] + 0.0005 * PRICES[3:]).min() + radius)),
        }
        if j:
            k = j - 1
            tail = outer[:, :2] if not k else outer[:, 2:]
            level = certificate(grid[k], tail, n, k)
            low = max(0.0, float(beta.ppf(TAIL, hits[k], n - hits[k] + 1)) - EPS)
            power.update(
                estimate=float(hits[k] / n),
                lower=low,
                level=level,
                valid=level["upper_EV"] <= 0.05,
                gap=power["upper_fleet"] - low,
            )
        result[key] = power
    return result


def put(name, data, verify):
    f = HERE / name
    if f.exists() or verify:
        assert json.loads(f.read_text(encoding="utf-8")) == data
    else:
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot-only", action="store_true")
    opt = parser.parse_args()
    start = perf_counter()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    pilot = {
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "tiny": tiny(),
        "tests": [simulate(25401, i, 2000) for i in (3, 0, 1)],
    }
    put("results/pilot.json", pilot, opt.verify)
    print("pilot", pilot["tests"][0]["hits"], perf_counter() - start, flush=True)
    assert min(pilot["tests"][0]["hits"]) >= 800
    if opt.pilot_only:
        return
    series = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, seed, 3, 1200000) for seed in (25411, 25412)]
        for job in jobs:
            s = job.result()
            put(f"results/{s['seed']}.json", s, opt.verify)
            print(s["seed"], s["free"]["level"], s["rho_fixed"]["level"], perf_counter() - start, flush=True)
            series.append(s)
    put("report/summary.json", {"tail": TAIL, "pilot": pilot, "series": series}, opt.verify)


if __name__ == "__main__":
    main()
