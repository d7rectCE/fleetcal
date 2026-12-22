"""Second paired development screen on fresh synthetic seeds."""

import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E227-micro"
OUT = HERE / "results"
CODE = HERE.parents[1]
sys.path[:0] = [str(CODE), str(OLD)]
import generators
import metrics
import predict
from run import gate, sha

from fleetcal.local import _normalize


def sources():
    files = [HERE / name for name in ("run.py", "predict.py", "protocol.json")]
    files += [OLD / name for name in ("run.py", "metrics.py", "generators.py")]
    files += [CODE / "fleetcal" / name for name in ("local.py", "innovations.py")]
    return {f.relative_to(CODE).as_posix(): sha(f.read_bytes()) for f in files}


def save(name, raw, verify):
    path = OUT / name
    if verify or path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"{path} changed")
    else:
        with path.open("xb") as f:
            f.write(raw)


def pilot():
    rng = np.random.default_rng(228)
    for x in [np.ones(32), rng.normal(size=32), rng.integers(-2, 3, size=32).astype(float)]:
        z = _normalize(x)
        fv = predict._forecasts(z)
        for j in range(3):
            best = len(z)
            for rho in np.arange(-31, 32, 2) / 32:
                lo = np.minimum(fv[3], fv[j]) - rho * fv[4] - (np.abs(fv[4]) / 32 + 1e-12)
                hi = np.maximum(fv[3], fv[j]) - rho * fv[4] + (np.abs(fv[4]) / 32 + 1e-12)
                best = min(best, min(int(((lo > a) | (hi < a)).sum()) for a in lo))
            assert best == predict._minimum(fv, j, 0)
    for spec, x in generators.cases(22800, 3):
        if spec["id"] not in ("g0_level8", "t2_scale4", "seasonal"):
            continue
        a = predict.evaluate(x)
        x[:, 400:] = rng.normal(size=x[:, 400:].shape)
        b = predict.evaluate(x)
        for name in predict.METHODS:
            assert np.array_equal(a[name][:, :400], b[name][:, :400])
    print(json.dumps({"pilot": "ok", "methods": len(predict.METHODS)}), flush=True)


def run(seed, verify):
    rows = []
    arrays = []
    for spec, x in generators.cases(seed, 24):
        inputs = sha(x.astype("<f8").tobytes())
        votes = predict.evaluate(x)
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
    runs = [run(seed, args.verify) for seed in (22801, 22802)]
    assert sources() == inputs
    doc = {
        "sources": inputs,
        "development_only": True,
        "field_ready": False,
        "methods": predict.METHODS,
        "paths_per_case": 24,
        "layout": "NPY: ordered case, method, path, tick packed big-endian by byte. Unpack last axis to 720 booleans. Disjoint decisions.",
        "scope": "Paired cases. No estimates of a rare operating level from these small cells. Dual requires both the conditional median and innovation nulls. No real data used.",
        "candidate_for_fresh_validation": all(r["gate"]["pass"] for r in runs),
        "runs": runs,
    }
    save("summary.json", (json.dumps(doc, indent=2, allow_nan=False) + "\n").encode(), args.verify)


if __name__ == "__main__":
    main()
