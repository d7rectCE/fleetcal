"""E251 replication and uniform grid certificate."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

import numpy as np
from checks import direct, tiny
from core import check_generator, e, mask
from shared import CAP, EPS, FINE, HERE, LABELS, TAIL, TH, bank, certify, decisions, moments, tails, upper
from stream_core import _draw


def simulate(seed, law, n, pilot=False):
    weights = bank(FINE)
    mix = weights[:, 64, 64]
    outside, short = tails()
    rng, dates = [np.random.default_rng(np.random.SeedSequence([seed, law, i])) for i in range(2)]
    s = dates.integers(1, 530, n, dtype=np.int64) if law == 3 else np.zeros(n, dtype=np.int64)
    h = hashlib.sha256()
    total = np.zeros((2, len(TH), 33, 33))
    gap = 1.0e10
    success = loss2 = power2 = 0.0
    hist = np.zeros(len(TH), np.int64)
    size = 10000
    for start in range(0, n, size):
        dur = s[start : start + size]
        u = rng.integers(400, size=(len(dur), 1440), dtype=np.int64)
        x = _draw(u, law, dur)
        h.update(np.packbits(x, axis=1))
        off, tick = e.histories(x)
        if not start:
            e.check_reference(x, off, tick, 3)
            check_generator(seed, law, x[:2], s[:2])
        flags = mask(off, tick)
        counts, inv, stops, near = decisions(x, flags, dur, TH)
        gap = min(near, gap)
        hits = ((stops >= dur) & (stops < dur + 192)) if law == 3 else stops > 0
        power = mix @ hits
        hist += hits.sum(axis=1)
        success += float(power.sum())
        loss2 += float(((1 - power) ** 2).sum())
        power2 += float((power**2).sum())
        batch = moments(counts, inv)
        if pilot:
            direct(x, flags, counts, inv, stops, batch)
        total += batch
        if start % 200000 == 0:
            print(seed, law, start + len(dur), gap, flush=True)
    if gap < 1e-10:
        raise ArithmeticError("near threshold")
    info = {
        "seed": seed,
        "law": law,
        "n": n,
        "bits_sha256": h.hexdigest(),
        "onset_sha256": hashlib.sha256(s).hexdigest(),
        "min_relative_gap": float(gap),
        "bank_average": success / n,
        "by_threshold": hist.tolist(),
    }
    if law != 3:
        info["direct_upper_without_shortage"] = float(upper(success, power2, n, 1.0))
        return info
    coarse = upper(total[0], total[1], n, CAP)
    certificate = certify(coarse, weights)
    ev = 100 * max(certificate["upper"], max(outside) + EPS)
    low = float(1 - upper(n - success, loss2, n, 1.0) - short - EPS)
    info.update(
        A_EV_estimate=float(100 * mix @ total[0, :, 16, 16] / n),
        level=certificate,
        EV_upper=ev,
        power_lower=low,
        passed=bool(ev <= 0.05 and low >= 0.8),
    )
    return info


def put(path, obj, verify):
    f = HERE / path
    if f.exists() or verify:
        old = json.loads(f.read_text(encoding="utf-8"))
        if old != obj:
            raise ValueError(f"{path} differs")
        return
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot-only", action="store_true")
    opt = parser.parse_args()
    start = perf_counter()
    protocol = (HERE / "README.md").read_text(encoding="utf-8").split("## Результат")[0].strip()
    outside, short = tails()
    check = {
        "tiny": tiny(),
        "outside": outside,
        "short": short,
        "k": LABELS.tolist(),
        "tail": TAIL,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
    }
    for law in (3, 0, 1):
        check[str(law)] = simulate(25101, law, 4000, True)
    p = check["3"]
    print("pilot", p["bank_average"], p["A_EV_estimate"], perf_counter() - start, flush=True)
    put("results/pilot.json", check, opt.verify)
    if p["bank_average"] < 0.75 or p["A_EV_estimate"] > 0.065:
        raise ArithmeticError("pilot")
    if opt.pilot_only:
        return
    series = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(simulate, seed, 3, 800000) for seed in (25111, 25112)]
        for job in jobs:
            y = job.result()
            put(f"results/{y['seed']}.json", y, opt.verify)
            print(y["seed"], y["EV_upper"], y["power_lower"], perf_counter() - start, flush=True)
            series.append(y)
    put("report/summary.json", {"pilot": check, "main": series}, opt.verify)


if __name__ == "__main__":
    main()
