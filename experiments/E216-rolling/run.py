"""One screening seed. Never use acceptance or field outcomes for selection."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path[:0] = [str(CODE), str(HERE.parent / "E214-episodes")]
import numpy as np
from fetch import module
from numba import njit
from scipy.stats import beta

from fleetcal.recurrent import RULES, RecurrentMonitor, choose_stake

earlier = module("e214", "E214-episodes/run.py")
base = earlier.base
H = 720
OUT = HERE / "results"
cuts = njit(choose_stake)
TAIL = 0.05 / 32


@njit
def kernel(y, c, rule, extra, recovery, ph):
    out = np.zeros((len(y), 4), np.int16)
    for i in range(len(y)):
        wealth = np.zeros(30)
        stakes = np.zeros(30)
        active = 0
        used = 0
        mismatches = negative = 0
        blocked = False
        delay = 0
        total = 0
        last = -1000
        ending = 0
        seen = 0
        mean = acc = minimum = 0.0
        for t in range(H):
            d = int(y[i, t]) - int(c[i, t])
            if ph:
                seen += 1
                mean += (y[i, t] - mean) / seen
                acc = 0.9999 * acc + (y[i, t] - mean) - 0.01
                minimum = min(minimum, acc)
                flag = seen >= 30 and acc - minimum > 8
                if flag:
                    seen = 0
                    mean = acc = minimum = 0.0
            else:
                flag = False
            if blocked:
                total += d
                delay += 1
                if delay > recovery:
                    total -= int(y[i, t - recovery]) - int(c[i, t - recovery])
                if delay >= recovery and total <= 0:
                    blocked = False
                    seen = 0
                    mean = acc = minimum = 0.0
                mismatches += int(d != 0)
                negative += int(d < 0)
                continue
            if t % 24 == 0:
                wealth[active] = (1 - extra) / 30 + (extra if t == 0 else 0)
                stakes[active] = cuts(rule, t, mismatches, negative)
                active += 1
            mismatches += int(d != 0)
            negative += int(d < 0)
            if active == 0:
                continue
            if flag:
                last = t
                ending = active
            if not d and not flag and t % 24:
                continue
            score = 0.0
            for j in range(active):
                wealth[j] *= 1 + stakes[j] * d
                if not ph or j < ending:
                    score += wealth[j]
            if (not ph or t - last <= 192) and score >= 2000:
                used += 1
                out[i, 0] = used
                if used <= 3:
                    out[i, used] = t + 1
                active = ending = 0
                delay = total = 0
                last = -1000
                blocked = True
    return out


def cp(x, n):
    x = int(x)
    return [
        float(beta.ppf(TAIL, x, n - x + 1)) if x else 0.0,
        float(beta.ppf(1 - TAIL, x + 1, n - x)) if x < n else 1.0,
    ]


def hits(t, n):
    return (145 <= t) & (t < 145 + n)


def both(t):
    return (73 <= t[:, 1]) & (t[:, 1] <= 264) & (409 <= t[:, 2]) & (t[:, 2] <= 600)


def pilot():
    rng = np.random.default_rng(216000)
    x, z = earlier.generated(rng, 3, 0.01, 0.25, "repeat")
    g, h = earlier.generated(rng, 2, 0.04, 0.0, "dependent")
    a = np.vstack([np.zeros((1, H), np.int8), x, g])
    b = np.vstack([np.zeros((1, H), np.int8), z, h])
    checked = 0
    for name in RULES:
        for ph in [False, True]:
            for recovery in [48, 96]:
                result = kernel(a, b, name, 0.25, recovery, ph)
                for i, (y, c) in enumerate(zip(a, b, strict=True)):
                    mon = RecurrentMonitor(
                        earlier.NAMES,
                        rule=name,
                        first_mass=0.25,
                        mode="flags" if ph else "standalone",
                        detectors=("ph",) if ph else (),
                        followup=192 if ph else 0,
                        recovery=recovery,
                    )
                    times = [
                        t
                        for t, (left, right) in enumerate(zip(y, c, strict=True), 1)
                        if mon.update("m0", left, right, tick=t).alert
                    ]
                    assert len(times) == result[i, 0] and list(result[i, 1 : 1 + min(len(times), 3)]) == times[:3], (
                        i,
                        name,
                        times,
                        result[i],
                    )
                    checked += 1
    return checked


def draw(seed, index, d, g, case, n):
    return earlier.generated(np.random.default_rng(np.random.SeedSequence([seed, index])), n, d, g, case)


def select():
    sample = [draw(216016, i, d, 0.1, "tune", 4000) for i, d in enumerate((0.0, 0.01, 0.03))]
    scores = []
    for rule in RULES:
        for mass in (0.0, 0.25, 0.50):
            points = [float(hits(kernel(y, c, rule, mass, 96, False)[:, 1], 192).mean()) for y, c in sample]
            scores.append(
                {"rule": rule, "mass": mass, "hit": points, "objective": float(np.dot(points, [0.25, 0.50, 0.25]))}
            )
    ok = [v for v in scores if v["hit"][0] >= 0.85 and v["hit"][1] >= 0.53]
    best = max(ok, key=lambda v: v["objective"]) if ok else scores[0]
    rule, mass = best["rule"], best["mass"]
    trials = [
        draw(216016, 10 + i, 0.01, g, case, 4000)
        for i, (g, case) in enumerate(((0.25, "repeat"), (0.25, "sustained"), (0.1, "sustained")))
    ]
    checks = []
    for length in (36, 48, 60, 72, 96):
        a, b, c = [kernel(y, z, rule, mass, length, False) for y, z in trials]
        checks.append(
            {
                "length": length,
                "both": float(both(a).mean()),
                "dup25": float((b[:, 0] > 1).mean()),
                "dup10": float((c[:, 0] > 1).mean()),
            }
        )
    valid = [r for r in checks if r["dup25"] <= 0.02 and r["dup10"] <= 0.10]
    length = max(valid, key=lambda r: (r["both"], r["length"]))["length"] if valid else 96
    return scores, checks, (rule, mass, length)


def metrics(case, values):
    n = len(values)
    if case in ("near", "noisy", "dependent"):
        return {
            "EV": float(100 * values[:, 0].mean()),
            "upper": 100 * cp((values[:, 0] > 0).sum(), n)[1] / (1 - 0.0005),
        }
    if case == "repeat":
        return {
            "both": float(both(values).mean()),
            "lower": cp(both(values).sum(), n)[0],
            "third": int((values[:, 0] > 2).sum()),
        }
    if case.startswith("sustain"):
        dup = values[:, 0] > 1
        return {"duplicates": float(dup.mean()), "upper": cp(dup.sum(), n)[1]}
    result = {}
    for deadline in (192, 288, 384, 576):
        a, b = hits(values[:, 4], deadline), hits(values[:, 1], deadline)
        result[str(deadline)] = {
            "previous": float(a.mean()),
            "new": float(b.mean()),
            "lower": cp(b.sum(), n)[0],
            "gain_lower": cp((b & ~a).sum(), n)[0] - cp((a & ~b).sum(), n)[1],
            "delay": [
                float(np.where(flag, t - 144, deadline).mean()) for t, flag in ((values[:, 4], a), (values[:, 1], b))
            ],
        }
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(verify):
    checked = pilot()
    scores, checks, selected = select()
    print(json.dumps({"api": checked, "profile": selected, "recovery_screen": checks}), flush=True)
    threshold, _ = base.make_thresholds()
    cases = [
        ("near", 0.01, 0),
        ("noisy", 0.12, 0),
        ("dependent", 0.04, 0),
        ("same", 0.0, 0.1),
        ("two", 0.01, 0.1),
        ("six", 0.03, 0.1),
        ("twelve", 0.06, 0.1),
        ("small", 0.01, 0.05),
        ("repeat", 0.01, 0.25),
        ("sustain25", 0.01, 0.25),
        ("sustain10", 0.01, 0.10),
    ]
    summary = {
        "pilot": checked,
        "profiles": scores,
        "recovery_screen": checks,
        "selected": selected,
        "seeds": {},
        "sources": {},
        "files": {},
    }
    for path in [
        Path(__file__),
        HERE / "protocol.json",
        HERE / "fetch.py",
        Path(earlier.__file__),
        Path(base.__file__),
        *[CODE / "fleetcal" / f"{m}.py" for m in ("episodes", "recurrent", "paired", "risk", "live")],
    ]:
        summary["sources"][path.relative_to(CODE).as_posix()] = digest(path)
    for seed in (216116, 216216):
        results = {}
        summary["seeds"][str(seed)] = results
        for index, (case, d, g) in enumerate(cases):
            n = 8000 if g else 400000
            rng = np.random.default_rng(np.random.SeedSequence([seed, index]))
            pieces = []
            for j in range(0, n, 2048):
                y, c = earlier.generated(
                    rng, min(2048, n - j), d, g, "sustained" if case.startswith("sustain") else case
                )
                data = kernel(y, c, *selected, False)
                if g:
                    gated = kernel(y, c, *selected, True)
                    old = base.first_releases(y, c, threshold, True)
                    data = np.column_stack([data, old[:, 0], gated, old[:, 1]])
                pieces.append(data)
            data = np.vstack(pieces).astype("<i2")
            file = OUT / f"{seed}-{case}.npy"
            if verify or file.exists():
                np.testing.assert_array_equal(np.load(file, allow_pickle=False), data)
            else:
                np.save(file, data, allow_pickle=False)
            summary["files"][file.name] = digest(file)
            rec = {"standalone": metrics(case, data[:, :5])}
            if g:
                rec["PH192"] = metrics(case, data[:, 5:])
            results[case] = rec
            if case in ("two", "repeat", "sustain10", "near", "noisy", "dependent"):
                print(json.dumps([seed, case, rec["standalone"]]), flush=True)
    cells = [{k: v["standalone"] for k, v in values.items()} for values in summary["seeds"].values()]
    summary["checks"] = {
        "null": all(r[k]["upper"] <= 0.05 for r in cells for k in ("near", "noisy", "dependent")),
        "gain": all(r["two"]["192"]["gain_lower"] >= 0.05 for r in cells),
        **{f"deadline_{d}": all(r["two"][str(d)]["lower"] >= 0.80 for r in cells) for d in (192, 288, 384)},
        "repeat": all(r["repeat"]["lower"] >= 0.8 for r in cells),
        "duplicates": all(r["sustain25"]["upper"] <= 0.05 and r["sustain10"]["upper"] <= 0.10 for r in cells),
    }
    raw = (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode()
    file = OUT / "summary.json"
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
        print(pilot())
    else:
        OUT.mkdir(exist_ok=True)
        run(args.verify)
