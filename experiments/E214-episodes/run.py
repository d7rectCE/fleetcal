"""Paired screening and fresh-seed acceptance. Output is machine-readable only."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path[:0] = [str(CODE), str(HERE.parent / "E208-paired-replication")]
import numpy as np
import reproduce as base
from numba import njit
from scipy.stats import beta

from fleetcal.episodes import PROFILES, EpisodeMonitor

H = 720
K = 100
Q = 0.05 / K
NAMES = tuple(f"m{i}" for i in range(K))
TAIL = 0.05 / 20
SIZES = (400000, 8000)
OUT = HERE / "results"


@njit
def kernel(y, c, extra, bets, weights, ph):
    out = np.zeros((len(y), 4), np.int32)
    for i in range(len(y)):
        wealth = np.zeros(len(bets))
        frozen = np.zeros(len(bets))
        flags = base.ph_flags(y[i]) if ph else np.zeros(1, np.bool_)
        last = -1000
        ready = True
        active = False
        delay = 0
        total = 0
        for t in range(H):
            d = int(y[i, t]) - int(c[i, t])
            if not ready:
                total += d
                delay += 1
                if delay == 96:
                    ready = total <= 0
                    delay = 0
                    total = 0
                continue
            if t % 24 == 0:
                active = True
                mass = (1 - extra) / 30 + (extra if t == 0 else 0)
                for j in range(len(bets)):
                    wealth[j] += mass * weights[j]
            if not active:
                continue
            flag = ph and flags[t]
            if flag:
                last = t
            if not d and not flag and t % 24:
                continue
            score = 0.0
            for j in range(len(bets)):
                f = 1.0 + bets[j] * d
                wealth[j] *= f
                if ph:
                    frozen[j] = wealth[j] if flag else frozen[j] * f
                    score += frozen[j]
                else:
                    score += wealth[j]
            if (not ph or t - last <= 192) and score >= 2000:
                count = out[i, 0] + 1
                out[i, 0] = count
                if count < 4:
                    out[i, count] = t + 1
                if ph:
                    # Only the first PH release is a protocol endpoint.
                    break
                ready = active = False
                wealth[:] = 0.0
    return out


def evaluate(y, c, name, ph=False):
    a, r, w = PROFILES[name]
    return kernel(y, c, a, np.asarray(r), np.asarray(w), ph)


def generated(rng, n, d, g, case):
    u = rng.random((n, H))
    if case in ("sustained", "repeat"):
        step = np.arange(H)
        shifted = step >= 72
        if case == "repeat":
            shifted = (shifted & (step < 264)) | ((step >= 408) & (step < 600))
        gap = shifted * g
        end = 0.15 + d + gap
        return ((d <= u) & (u < end)).astype(np.int8), ((u < d) | ((2 * d + gap <= u) & (u < end))).astype(np.int8)
    return base.generate(u, case == "dependent", d, g)


def pilot():
    rng = np.random.default_rng(214004)
    a, b = generated(rng, 3, 0.01, 0.25, "repeat")
    g, h = generated(rng, 2, 0.04, 0.0, "dependent")
    a = np.vstack([np.zeros((1, H), np.int8), a, g])
    b = np.vstack([np.zeros((1, H), np.int8), b, h])
    checked = 0
    for name in PROFILES:
        for ph in (False, True):
            pred = evaluate(a, b, name, ph)
            for i, (y, c) in enumerate(zip(a, b, strict=True)):
                mon = EpisodeMonitor(
                    NAMES,
                    profile=name,
                    mode="flags" if ph else "standalone",
                    detectors=("ph",) if ph else (),
                    followup=192 if ph else 0,
                )
                times = []
                for tick, (x, z) in enumerate(zip(y, c, strict=True), 1):
                    r = mon.update("m0", x, z, tick=tick)
                    if r.alert:
                        times.append(tick)
                        if ph:
                            break
                assert len(times) == pred[i, 0] and times[:3] == list(pred[i, 1 : 1 + min(len(times), 3)]), (
                    name,
                    i,
                    ph,
                    times,
                    pred[i],
                )
                checked += 1
    return checked


def cp(x, n):
    x = int(x)
    return [
        float(beta.ppf(TAIL, x, n - x + 1)) if x else 0.0,
        float(beta.ppf(1 - TAIL, x + 1, n - x)) if x < n else 1.0,
    ]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hits(t, lo=145, hi=336):
    return (t >= lo) & (t <= hi)


def pair(old, new, deadline):
    a = hits(old, hi=144 + deadline)
    b = hits(new, hi=144 + deadline)
    n = len(old)
    wins = int((~a & b).sum())
    losses = int((a & ~b).sum())
    return {
        "before": float(a.mean()),
        "after": float(b.mean()),
        "bounds": cp(b.sum(), n),
        "wins": wins,
        "losses": losses,
        "gain_lower": cp(wins, n)[0] - cp(losses, n)[1],
        "penalized_delay": [float(np.where(ok, t - 144, deadline).mean()) for ok, t in [(a, old), (b, new)]],
    }


def run(verify):
    checked = pilot()
    print(json.dumps({"api_paths": checked}), flush=True)
    thresholds, _ = base.make_thresholds()
    rng = np.random.default_rng(214016)
    y, c = generated(rng, 4000, 0.01, 0.10, "tune")
    tuning = {"E208": float(hits(base.first_releases(y, c, thresholds, False)[:, 0]).mean())}
    tuning.update({name: float(hits(evaluate(y, c, name)[:, 1]).mean()) for name in PROFILES})
    best = max(PROFILES, key=tuning.get)
    print(json.dumps({"tune": tuning, "selected": best}), flush=True)
    summary = {"tuning": tuning, "selected": best, "pilot": checked, "seeds": {}, "sources": {}, "files": {}}
    for path in [
        Path(__file__),
        HERE / "protocol.json",
        Path(base.__file__),
        CODE / "fleetcal/episodes.py",
        CODE / "fleetcal/paired.py",
        CODE / "fleetcal/risk.py",
        CODE / "fleetcal/live.py",
    ]:
        summary["sources"][path.relative_to(CODE).as_posix()] = digest(path)
    cases = [
        ("near", 0.01, 0),
        ("noisy", 0.12, 0),
        ("dependent", 0.04, 0),
        ("same", 0.0, 0.10),
        ("two", 0.01, 0.10),
        ("six", 0.03, 0.10),
        ("twelve", 0.06, 0.10),
        ("small", 0.01, 0.05),
        ("repeat", 0.01, 0.25),
        ("sustained", 0.01, 0.25),
    ]
    for seed in [214116, 214216]:
        result = {}
        summary["seeds"][str(seed)] = result
        for idx, (case, d, g) in enumerate(cases):
            n = SIZES[int(g > 0)]
            rng = np.random.default_rng(np.random.SeedSequence([seed, idx]))
            batches = []
            for j in range(0, n, 2048):
                size = min(2048, n - j)
                y, c = generated(rng, size, d, g, case)
                new = evaluate(y, c, best)
                if g and case not in ("sustained", "repeat"):
                    old = base.first_releases(y, c, thresholds, True)
                    ph = evaluate(y, c, best, True)
                    new = np.column_stack((new, old, ph[:, 1]))
                batches.append(new)
            data = np.vstack(batches).astype("<i2")
            file = OUT / f"{seed}-{case}.npy"
            if verify or file.exists():
                np.testing.assert_array_equal(np.load(file, allow_pickle=False), data)
            else:
                np.save(file, data, allow_pickle=False)
            summary["files"][file.name] = digest(file)
            if not g:
                upper = K * cp((data[:, 0] > 0).sum(), n)[1] / (1 - Q)
                rec = {
                    "total": int(data[:, 0].sum()),
                    "n": n,
                    "EV": float(K * data[:, 0].mean()),
                    "upper": upper,
                    "pass": upper <= 0.05,
                }
            elif case == "repeat":
                both = hits(data[:, 1], 73, 264) & hits(data[:, 2], 409, 600)
                rec = {
                    "both": float(both.mean()),
                    "lower": cp(both.sum(), n)[0],
                    "third": int((data[:, 0] > 2).sum()),
                    "n": n,
                }
            elif case == "sustained":
                dup = data[:, 0] > 1
                rec = {"duplicate": float(dup.mean()), "upper": cp(dup.sum(), n)[1], "n": n}
            else:
                deadline = 576 if case == "small" else 192
                rec = {
                    "n": n,
                    "standalone": pair(data[:, 4], data[:, 1], deadline),
                    "PH192": pair(data[:, 5], data[:, 6], deadline),
                }
            result[case] = rec
            print(json.dumps({"seed": seed, "case": case, "result": rec}), flush=True)
    cells = list(summary["seeds"].values())
    summary["checks"] = {
        "null": all(r[k]["pass"] for r in cells for k in ("near", "noisy", "dependent")),
        "gain": all(r["two"]["standalone"]["gain_lower"] >= 0.05 for r in cells),
        "absolute": all(r["two"]["standalone"]["bounds"][0] >= 0.8 for r in cells),
        "repeat": all(r["repeat"]["lower"] >= 0.8 for r in cells),
        "duplicate": all(r["sustained"]["upper"] <= 0.05 for r in cells),
    }
    file = OUT / "summary.json"
    raw = (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode()
    if verify or file.exists():
        assert file.read_bytes() == raw
    else:
        file.write_bytes(raw)
    print(json.dumps(summary["checks"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("--pilot", action="store_true")
    args = cli.parse_args()
    if args.pilot:
        print(json.dumps({"passed": pilot()}))
    else:
        OUT.mkdir(exist_ok=True)
        run(args.verify)
