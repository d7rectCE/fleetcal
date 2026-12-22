"""Replay the two E251 designs with the original generator and audit against the frozen data."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
import hashlib
import json
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E251-shared-null"
sys.path.insert(0, str(BASE))
spec = spec_from_file_location("ref251", BASE / "run.py")
ref = module_from_spec(spec)
spec.loader.exec_module(ref)
import shared as bank  # isort: skip

ORIGINAL = json.loads((BASE / "report/summary.json").read_text(encoding="utf-8"))
TAIL = 0.01 / 100_000
EPS = 1e-8


def pilot():
    for law in (3, 0, 1):
        row = ref.simulate(25101, law, 4000, True)
        if row != ORIGINAL["pilot"][str(law)]:
            raise ValueError(f"E251 pilot mismatch on {law}")
    return True


def replay(seed):
    old = next(row for row in ORIGINAL["main"] if row["seed"] == seed)
    n = old["n"]
    rng, dates = [np.random.default_rng([seed, 3, i]) for i in range(2)]
    s = dates.integers(1, 530, n, dtype=np.int64)
    digest = hashlib.sha256()
    total = np.zeros((2, len(bank.TH), 33, 33))
    hist = np.zeros(len(bank.TH), np.int64)
    gap = 1e10
    for start in range(0, n, 10000):
        dur = s[start : start + 10000]
        u = rng.integers(400, size=(len(dur), 1440), dtype=np.int64)
        x = ref._draw(u, 3, dur)
        digest.update(np.packbits(x, axis=1))
        off, tick = ref.e.histories(x)
        if not start:
            ref.e.check_reference(x, off, tick, 3)
            ref.check_generator(seed, 3, x[:2], s[:2])
        flags = ref.mask(off, tick)
        counts, inv, stops, near = bank.decisions(x, flags, dur, bank.TH)
        gap = min(near, gap)
        hist += ((stops >= dur) & (stops < dur + 192)).sum(axis=1)
        total += bank.moments(counts, inv)
        if (start + len(dur)) % 200000 == 0:
            print(seed, start + len(dur), flush=True)
    identity = {
        "seed": seed,
        "n": n,
        "bits_sha256": digest.hexdigest(),
        "onset_sha256": hashlib.sha256(s).hexdigest(),
        "min_relative_gap": float(gap),
        "by_threshold": hist.tolist(),
        "level": bank.certify(bank.upper(*total, n, bank.CAP), bank.bank(bank.FINE)),
    }
    for k, v in identity.items():
        if old[k] != v:
            raise ValueError(f"{seed} differs from E251: {k}")
    x, y = total
    variance = np.maximum(0, (y - x**2 / n) / (n - 1))
    log = np.log(2 / TAIL)
    high = x / n + np.sqrt(2 * variance * log / n) + 7 * bank.CAP * log / (3 * (n - 1)) + EPS
    identity["moments_sha256"] = hashlib.sha256(total).hexdigest()
    return identity, high, hist / n
