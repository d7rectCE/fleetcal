"""E264. Shared code with the API, checked against a separate likelihood calculation."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit
from numba.extending import register_jitable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E262-small-stress"))
from stress import banks, cp, draw, flags_for, nullpath

from fleetcal import block_evidence as be

for func in (be._ll, be._add, be._cost, be._initial, be._advance, be._center, be._evidence):
    register_jitable(func)
from fleetcal.block_evidence import _advance, _center, _evidence, _initial

N = 80000
SEEDS = (26411, 26412)
TAIL = 0.05 / 128


def save(name, value, verify, root=HERE):
    target = root / "results" / name
    if isinstance(value, np.ndarray):
        if verify:
            assert np.array_equal(np.load(target), value)
        else:
            target.parent.mkdir(exist_ok=True)
            with target.open("xb") as f:
                np.save(f, value)
    else:
        raw = (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
        if verify:
            assert target.read_bytes() == raw, name
        else:
            target.parent.mkdir(exist_ok=True)
            with target.open("xb") as f:
                f.write(raw)


@njit
def tally(x):
    arr = np.zeros((len(x), 2, 4), np.int64)
    for i in range(len(x)):
        for t in range(1, 720):
            arr[i, int(t > 120), 2 * x[i, t - 1] + x[i, t]] += 1
    return arr


@njit
def peers(u, mode, low, count):
    arr = np.zeros((len(u), 2, 4), np.int64)
    for i in range(len(u)):
        for k in range(count):
            p, q = 120, 1320
            if (mode == 4 and k == 0) or (mode == 5 and k < 2):
                p, q = 360, 1560
            if mode >= 6:
                m = mode - 5
                p, q = (120 + 5 * m, 1320 + 20 * m) if k < 9 + low else (120 - 5 * m, 1320 - 22 * m)
            a = int(u[i, k, 0] < 300)
            for t in range(1, 720):
                b = int(u[i, k, t] < (q if a else p))
                arr[i, int(t > 120), 2 * a + b] += 1
                a = b
    return arr


@njit
def first(x, flags, own, other, gamma):
    out = np.zeros(len(x), np.int16)
    for i in range(len(x)):
        a, b = _center(own[i, 0], other[i, 0])
        before = _initial(own[i, 1], a, b)
        active = ind = -math.inf
        counts = own[i, 0] + own[i, 1]
        for j in range(720):
            edge = 2 * x[i, 719 + j] + x[i, 720 + j]
            counts[edge] += 1
            before, active, ind = _advance(j + 1, edge, a, b, before, active, ind)
            if flags[i, j]:
                v = _evidence(j + 1, counts, other[i, 1], a, b, gamma, before, active, ind)
                if v >= math.log(2000.0):
                    out[i] = j + 1
                    break
    return out


def simulate(seed, n):
    rng, day, bank = [np.random.default_rng([seed, j]) for j in range(3)]
    result = []
    sha = hashlib.sha256()
    for start in range(0, n, 1000):
        if (HERE / "STOP").exists():
            raise InterruptedError
        size = min(1000, n - start)
        v = rng.integers(2000, size=(size, 1440), dtype=np.uint16)
        u = bank.integers(2000, size=(size, 19, 720), dtype=np.uint16)
        s = day.integers(1, 530, size)
        for obj in (v, u, s):
            sha.update(obj.tobytes())
        y = draw(v // 5, s, 2)
        a = draw(v // 5, s, 0)
        fy, fa = flags_for(y, not start), flags_for(a, not start)
        ty, ta = tally(y), tally(a)
        empty = np.zeros_like(ty)
        d = {"date": s, "local/U": first(y, fy, ty, empty, 1.0), "local/A": first(a, fa, ta, empty, 1.0)}
        for mode, tag in [(0, "A"), (4, "oneQ"), (5, "twoQ"), (6, "halfHL"), (7, "HL"), (8, "copies4")]:
            z = peers(u, 0 if mode == 8 else mode, 0, 4 if mode == 8 else 19)
            if not start and mode != 8:
                assert np.array_equal(z.sum(axis=1), banks(u, v, np.full_like(v, 99), mode, 0))
            if mode == 0:
                d["homogeneous/U"] = first(y, fy, ty, z, 1.0)
                d["homogeneous/A"] = first(a, fa, ta, z, 1.0)
            name = "blocks" if mode == 8 else "protected"
            d[f"{name}/{tag}/U"] = first(y, fy, ty, z, 1.25)
            if mode in (6, 7):
                for low in (0, 1):
                    alt = nullpath(v, mode, low)
                    b = z if not low else peers(u, mode, 1, 19)
                    if not start:
                        assert np.array_equal(b.sum(axis=1), banks(u, v, np.full_like(v, 99), mode, low))
                    d[f"{name}/{tag}/{low}"] = first(alt, flags_for(alt, not start), tally(alt), b, 1.25)
            else:
                d[f"{name}/{tag}/A"] = first(a, fa, ta, z, 1.25)
        result.append(np.column_stack(list(d.values())).astype(np.int16))
        if (start + size) % 20000 == 0:
            print(seed, start + size, flush=True)
    return np.concatenate(result), {"columns": list(d), "sha256": sha.hexdigest()}


def groups():
    return [[str(i + j * 20) for i in range(20)] for j in range(5)]


def compare_api(x, flags, policy):
    names = groups()
    model = be.BlockMonitor({str(i): row[:720] for i, row in enumerate(x)}, names, policy)
    counts = tally(x)
    others = np.zeros_like(counts, dtype=float)
    block = {"local": 20, "blocks": 4}.get(policy, 1)
    for i in range(100):
        g = i // 20 * 20
        b = i // block * block
        others[i] = (counts[g : g + 20].sum(axis=0) - counts[b : b + block].sum(axis=0)) / block
    scores = first(x, flags, counts, others, model.gamma)
    for i in range(20):
        log = [model.update(str(i), j + 1, int(bit)) for j, bit in enumerate(x[i, 720:])]
        assert np.array_equal([bool(z.flags) for z in log], flags[i])
        assert [z.tick for z in log if z.alert] == ([scores[i]] if scores[i] else [])
    return scores


def pilot(verify=False):
    from check_math import check

    result = {"math": check()}
    rng = np.random.default_rng(26401)
    x = draw(rng.integers(400, size=(100, 1440), dtype=np.uint16), np.full(100, 145), 2)
    f = flags_for(x, True)
    for k in ["local", "homogeneous", "protected", "blocks"]:
        result[k] = int(np.count_nonzero(compare_api(x, f, k)))
    mat, meta = simulate(26401, 120)
    result["input"] = meta["sha256"]
    result["hits"] = (mat[:, 1:] > 0).sum(axis=0).tolist()
    print(result, flush=True)
    save("pilot.json", result, verify)


def series(i, verify):
    mat, meta = simulate(SEEDS[i], N)
    save(f"{i}.npy", mat, verify)
    save(f"{i}.json", meta, verify)


def count(x):
    k = int(x.sum())
    return np.array([k / len(x), *cp(k, len(x), TAIL)])


def summarize(verify=False):
    rows = []
    for i in range(2):
        names = json.loads((HERE / f"results/{i}.json").read_bytes())["columns"]
        d = dict(zip(names, np.load(HERE / f"results/{i}.npy").T, strict=True))
        res = {}
        for name, value in d.items():
            if not name.endswith("/U"):
                continue
            base = name[:-2]
            delta = value - d["date"]
            hit = (delta >= 0) & (delta < 192)
            power = count(hit)
            if base.endswith("HL"):
                null = [d[base + "/" + str(j)] > 0 for j in range(2)]
            else:
                null = [d[base + "/A"] > 0]
            m = 95 if base.endswith("oneQ") else 90 if base.endswith("twoQ") else 100
            ev = m * np.mean([count(z) for z in null], axis=0)
            if ev[1] > 0.05:
                raise ValueError(("check level", base, ev))
            res[base] = {
                "power": power.tolist(),
                "EV": ev.tolist(),
                "null_counts": [int(z.sum()) for z in null],
                "timely": int(hit.sum()),
                "early": int(((value > 0) & (delta < 0)).sum()),
                "late": int((delta >= 192).sum()),
                "none": int((value == 0).sum()),
                "delay_inclusive": float(delta[hit].mean() + 1) if hit.any() else None,
                "penalized": float(np.where(hit, delta + 1, 192).mean()),
            }
            print(i, base, power.round(5), ev.round(5))
        rows.append(res)
    verdict = {}
    for k in rows[0]:
        verdict[k] = (
            "pass"
            if min(z[k]["power"][1] for z in rows) >= 0.8
            else "fail"
            if max(z[k]["power"][2] for z in rows) < 0.8
            else "open"
        )
    save(
        "summary.json",
        {
            "series": rows,
            "power_verdict": verdict,
            "n": N,
            "common_innovations": "local/A and local/U identical for 0,10,50,100 percent",
        },
        verify,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    for tag in ("main", "verify", "summary", "pilot", "audit"):
        g.add_argument("--" + tag, action="store_true")
    g.add_argument("--series", type=int, choices=(0, 1))
    args = p.parse_args()
    if args.main or args.verify or args.pilot:
        pilot(args.verify)
    for i in range(2):
        if args.main or args.verify or args.series == i:
            series(i, args.verify)
    if args.main or args.verify or args.summary or args.audit:
        summarize(args.verify or args.audit)
