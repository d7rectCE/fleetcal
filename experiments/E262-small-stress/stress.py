"""One marginal target, fixed E260 and paired perturbations of its reference bank."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
sys.path.insert(0, str(ROOT.parent / "E260-small-deadline"))
from calibration import N, cp, index, matrix, ranks
from kernel import batches, draw, e, histories, mask, select
from locked import LOG, PARAM, WEIGHTS, direct

CASES = ("A", "shared10", "shared50", "copies", "oneQ", "twoQ", "halfHL", "HL")
TAIL = 0.05 / 80


def save(name, obj, verify):
    OUT.mkdir(exist_ok=True)
    file = OUT / name
    if isinstance(obj, np.ndarray):
        if verify:
            assert np.array_equal(np.load(file), obj), name
        else:
            with file.open("xb") as f:
                np.save(f, obj)
    else:
        blob = (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()
        if verify:
            assert blob == file.read_bytes(), name
        else:
            with file.open("xb") as f:
                f.write(blob)


def calibration(i, verify):
    seed = 26221 + i
    chunks = []
    for x, _, bank, flags in batches(seed, 2, N):
        chunks.append(select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0])
    rows = np.concatenate(chunks)
    obj = {
        "design": "E260",
        "seed": seed,
        "n": N,
        "tail": ranks(matrix(rows)).tolist(),
        "sha256": hashlib.sha256(rows.tobytes()).hexdigest(),
    }
    save(f"cal-{i}.json", obj, verify)
    print(seed, obj["tail"][0], flush=True)


@njit
def banks(u, common, share, mode, low):
    out = np.zeros((len(u), 4), np.int64)
    rate = 10 if mode == 1 else 50 if mode == 2 else 100 if mode == 3 else 0
    for i in range(len(u)):
        for k in range(19):
            a, b = 120, 1320
            if (mode == 4 and k == 0) or (mode == 5 and k < 2):
                a, b = 360, 1560
            if mode >= 6:
                m = mode - 5
                a, b = (120 + 5 * m, 1320 + 20 * m) if k < 9 + low else (120 - 5 * m, 1320 - 22 * m)
            prev = int((common[i, 0] if share[i, 0] < rate else u[i, k, 0]) < 300)
            for t in range(1, 720):
                z = common[i, t] if share[i, t] < rate else u[i, k, t]
                val = int(z < (b if prev else a))
                out[i, 2 * prev + val] += 1
                prev = val
    return out


@njit
def nullpath(u, mode, low):
    m = mode - 5
    a, b = (120 - 5 * m, 1320 - 22 * m) if low else (120 + 5 * m, 1320 + 20 * m)
    x = np.zeros(u.shape, np.uint8)
    for i in range(len(u)):
        x[i, 0] = u[i, 0] < 300
        for t in range(1, 1440):
            x[i, t] = u[i, t] < (b if x[i, t - 1] else a)
    return x


def flags_for(x, first):
    off, t = e.histories(x)
    if first:
        e.check_reference(x, off, t, 2)
    return mask(off, t)


def block(seed, n, alternative, pilot=False):
    rng, days, peers, shares = [np.random.default_rng([seed, int(alternative), j]) for j in range(4)]
    out = []
    for start in range(0, n, 1000):
        if (ROOT / "STOP").exists():
            raise InterruptedError
        m = min(1000, n - start)
        v = rng.integers(2000, size=(m, 1440), dtype=np.uint16)
        u = peers.integers(2000, size=(m, 19, 720), dtype=np.uint16)
        share = shares.integers(100, size=(m, 720), dtype=np.uint8)
        dates = days.integers(1, 530, m)
        cols = []
        if alternative:
            x = draw(v // 5, dates, 2)
            flags = flags_for(x, not start)
            cols.append(dates[:, None])
        for mode, low in [(j, 0) for j in range(8)] if alternative else [(j, l) for j in (6, 7) for l in (0, 1)]:
            if not alternative:
                x = nullpath(v, mode, low)
                flags = flags_for(x, not start)
            bank = banks(u, v, share, mode, low)
            r = select(x, flags, bank, WEIGHTS, PARAM, LOG)[:, 0]
            if not start:
                assert np.all(bank.sum(axis=1) == 19 * 719)
                direct((x[:10], dates[:10], bank[:10], flags[:10]), r[:10])
                if mode == 0:
                    assert np.array_equal(bank, histories(u // 5, 0))
                if mode == 3:
                    for h, row in zip(x, bank, strict=True):
                        assert np.array_equal(row, 19 * np.bincount(h[:719] * 2 + h[1:720], minlength=4))
                if pilot and mode >= 6:
                    high = np.arange(19) < 9 + low
                    mult = 1 if mode == 6 else 2
                    p0 = np.where(high, 120 + 5 * mult, 120 - 5 * mult)
                    p1 = np.where(high, 1320 + 20 * mult, 1320 - 22 * mult)
                    bits = np.empty_like(u, dtype=np.uint8)
                    bits[:, :, 0] = u[:, :, 0] < 300
                    for t in range(1, 720):
                        bits[:, :, t] = u[:, :, t] < np.where(bits[:, :, t - 1], p1, p0)
                    assert np.array_equal(
                        bank, np.array([np.bincount((b[:, :-1] * 2 + b[:, 1:]).ravel(), minlength=4) for b in bits])
                    )
            assert np.max(r[:, 2]) <= 0.080000001
            cols.append(r[:, :3])
        out.append(np.column_stack(cols))
        if (start + m) % 40000 == 0:
            print(seed, alternative, start + m, flush=True)
    return np.concatenate(out)


def pilot(verify=False):
    d = {}
    for alt in (True, False):
        rows = block(26201, 60, alt, True)
        d[str(alt)] = {
            "sha": hashlib.sha256(rows.tobytes()).hexdigest(),
            "counts": (rows[:, int(alt) :: 3] > 0).sum(axis=0).tolist(),
        }
    print(d, flush=True)
    save("pilot.json", d, verify)


def series(i, verify):
    for alt, n in [(True, 120000), (False, 160000)]:
        save(f"{i}-{int(alt)}.npy", block(26211 + i, n, alt), verify)


def ev(y):
    h = math.log(2 / TAIL)
    err = math.sqrt(2 * y.var(ddof=1) * h / len(y)) + 7 * 0.08 * h / (3 * (len(y) - 1)) + 1e-10
    return np.array([y.mean(), max(0, y.mean() - err), y.mean() + err])


def read(i):
    pv = np.array(json.loads((OUT / f"cal-{i}.json").read_bytes())["tail"])
    a = np.load(OUT / f"{i}-1.npy")
    b = np.load(OUT / f"{i}-0.npy")
    result = {}

    def allowed(r):
        return (r[:, 0] > 0) & (pv[index(r)] <= 0.0005)

    for j, key in enumerate(CASES):
        r = a[:, 1 + 3 * j : 4 + 3 * j]
        ok = allowed(r)
        dt = r[:, 0] - a[:, 0]
        hit = ok & (dt >= 0) & (dt < 192)
        k = int(hit.sum())
        power = [k / len(a), *cp(k, len(a), TAIL)]
        null = []
        if j < 6:
            size = 100 if j < 4 else (95 if j == 4 else 90)
            risk = ev(ok * r[:, 2]) * size
        else:
            for l in (0, 1):
                off = 6 * (j - 6) + 3 * l
                count = int(allowed(b[:, off : off + 3]).sum())
                null.append([count, *cp(count, len(b), TAIL)])
            risk = 50 * np.sum([[c / len(b), lo, hi] for c, lo, hi in null], axis=0)
        verdict = (
            "fail" if risk[1] > 0.05 or power[2] < 0.8 else "pass" if risk[2] <= 0.05 and power[1] >= 0.8 else "open"
        )
        result[key] = {
            "power": power,
            "EV": risk.tolist(),
            "null_HL": null,
            "timely": k,
            "early": int(sum(ok & (dt < 0))),
            "late": int(sum(ok & (dt >= 192))),
            "none": int(sum(~ok)),
            "mean_inclusive": float(dt[hit].mean() + 1) if k else None,
            "verdict": verdict,
        }
    return result


def summary(verify):
    rows = [read(i) for i in range(2)]
    report = {"coverage_min": 0.95, "conditional_on_calibration": True, "series": rows, "verdict": {}}
    for key in CASES:
        vs = {r[key]["verdict"] for r in rows}
        report["verdict"][key] = vs.pop() if len(vs) == 1 else "open"
        print(key, report["verdict"][key], [(r[key]["power"], r[key]["EV"]) for r in rows])
    save("summary.json", report, verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    for tag in ("main", "verify", "summary", "pilot", "audit"):
        g.add_argument("--" + tag, action="store_true")
    for tag in ("cal", "series"):
        g.add_argument("--" + tag, type=int, choices=(0, 1))
    args = p.parse_args()
    if args.main or args.verify or args.pilot:
        pilot(args.verify)
    for i in range(2):
        if args.main or args.verify or args.cal == i:
            calibration(i, args.verify)
        if args.main or args.verify or args.series == i:
            series(i, args.verify)
    if args.main or args.verify or args.summary or args.audit:
        summary(args.verify or args.audit)
