"""Paired microexperiments. Run --pilot, then the full run, then --verify."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import basics
import generators
import metrics
import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
OUT = HERE / "results"
sys.path.insert(0, str(CODE))
import signs

from fleetcal.innovations import _times

SEEDS = (22701, 22702)
N = 24
METHODS = (*basics.METHODS, "e225", "e226", "median", "median_half", "median_zero", "dual")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def sources():
    files = [
        HERE / name for name in ("run.py", "basics.py", "metrics.py", "generators.py", "signs.py", "protocol.json")
    ]
    files.extend([CODE / "fleetcal" / name for name in ("local.py", "innovations.py")])
    return {f.relative_to(CODE).as_posix(): sha(f.read_bytes()) for f in files}


def evaluate(x):
    out = {k: p <= 0.05 for k, p in basics.scores(x).items()}
    for name in ("e225", "e226"):
        times = _times(x, 100, name == "e226")
        rows, cols = np.nonzero(times)
        out[name] = np.zeros(x.shape, bool)
        out[name][rows, times[rows, cols] - 1] = True
    out.update(signs.evaluate(x))
    assert tuple(out) == METHODS
    return out


def pilot():
    # Intercepts at every endpoint matter because ties are not successes.
    rng = np.random.default_rng(227)
    for x in [np.ones(32), rng.normal(size=32), rng.integers(-2, 3, size=32).astype(float)]:
        y, v, h = signs._prepare(x)
        n = len(y)
        phase = np.r_[np.ones(n // 2), -np.ones(n // 2)]
        bets = np.array([np.ones(n), -np.ones(n), phase, -phase, h])
        for rho, rad in [(-0.5, 0.0), (0.25, 0.125), (0.0, 1.0)]:
            lo = y - rho * v - (rad * np.abs(v) + 1e-12)
            hi = y - rho * v + (rad * np.abs(v) + 1e-12)
            brute = min(
                np.max(np.sum(np.where(bets > 0, lo > intercept, hi < intercept), axis=1))
                for intercept in np.r_[lo, hi]
            )
            assert brute == signs._sweep(y, v, h, rho, rad, 0)
    for spec, x in generators.cases(22700, 3):
        if spec["id"] not in ("g0_level8", "t2_scale4", "seasonal"):
            continue
        a = evaluate(x)
        x[:, 400:] = rng.normal(size=x[:, 400:].shape)
        b = evaluate(x)
        for name in METHODS:
            assert np.array_equal(a[name][:, :400], b[name][:, :400])
    print(json.dumps({"pilot": "ok", "methods": len(METHODS)}), flush=True)


def save(name, raw, verify):
    path = OUT / name
    if verify or path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"{path} changed")
    else:
        with path.open("xb") as f:
            f.write(raw)


def gate(rows):
    by_id = {r["spec"]["id"]: r["policies"]["dual"] for r in rows}
    nulls = sum(
        r["policies"]["dual"]["any"] for r in rows if r["spec"]["kind"] == "null" and r["spec"]["noise"] != "seasonal"
    )
    signals = {k: by_id[k]["both"] for k in ("g0_level8", "g0_scale8", "g2_scale8")}
    return {
        "unchanged_affected": nulls,
        "pairs": signals,
        "pass": nulls <= 1 and all(v >= 0.8 * N for v in signals.values()),
    }


def run(seed, verify):
    rows = []
    arrays = []
    for spec, x in generators.cases(seed, N):
        inputs = sha(x.astype("<f8").tobytes())
        votes = evaluate(x)
        assert inputs == sha(x.astype("<f8").tobytes())
        arrays.append(np.packbits(np.stack(list(votes.values())), axis=-1))
        rows.append(
            {
                "spec": spec,
                "input_sha256": inputs,
                "policies": {name: metrics.measure(spec, hits) for name, hits in votes.items()},
            }
        )
    assert len(rows) == len({r["spec"]["id"] for r in rows}) == 68
    buffer = io.BytesIO()
    np.save(buffer, np.stack(arrays), allow_pickle=False)
    artifact = f"{seed}.npy"
    save(artifact, buffer.getvalue(), verify)
    decision = gate(rows)
    print(json.dumps({"seed": seed, "verify": verify, **decision}), flush=True)
    return {"seed": seed, "artifact": artifact, "sha256": sha(buffer.getvalue()), "gate": decision, "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    inputs = sources()
    pilot()
    if args.pilot:
        return
    OUT.mkdir(exist_ok=True)
    runs = [run(seed, args.verify) for seed in SEEDS]
    assert sources() == inputs
    doc = {
        "sources": inputs,
        "development_only": True,
        "field_ready": False,
        "methods": METHODS,
        "diagnostic_crossings_only": basics.METHODS,
        "paths_per_case": N,
        "layout": "NPY: ordered case, method, path, tick packed big-endian by byte. Unpack last axis to 720 booleans. Six basic policies store threshold crossings, others disjoint issues.",
        "scope": "Paired cases. No estimates of a rare operating level from these small cells. Restricted median branches are invalid for coefficients outside the stated interval. No real data used.",
        "candidate_for_fresh_validation": all(r["gate"]["pass"] for r in runs),
        "runs": runs,
    }
    save("summary.json", (json.dumps(doc, indent=2, allow_nan=False) + "\n").encode(), args.verify)


if __name__ == "__main__":
    main()
