"""Counterfactual model neighbors on the same SDWPF targets, after E269."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as exp


def blocks(x):
    return x.reshape(12, 100).sum(1).tolist()


def main(verify):
    os.environ["UV_OFFLINE"] = "1"
    if not exp.old.src.FILE.exists():
        raise FileNotFoundError
    _, state = exp.fit(exp.sources.wind(exp.old))
    cal = json.loads((exp.HERE.parent / "E262-small-stress/results/cal-0.json").read_bytes())
    original = json.loads((exp.HERE.parent / "E267-group-audit/results/summary.json").read_bytes())
    result = {}
    for seed in exp.SEEDS:
        baseline = json.loads((exp.OUT / f"sdwpf-{seed}.json").read_bytes())["full"]
        actual, starts, bank = exp.inputs_for(state, "full", seed)
        paths, dates, model, flags = [
            np.concatenate(col)[1100:].copy() for col in zip(*list(exp.old.batches(seed - 480, 2, 2300)), strict=True)
        ]
        n = np.full(1200, 720)
        s = starts[0]
        if seed == exp.SEEDS[0]:
            t = exp.scan(actual[1, :3], bank[:3], n[:3], s[:3], cal)[0]
            assert t.tolist() == baseline["events"]["s145"]["first"][:3]
        logs = {}
        for name, y, start, saved in [
            ("raw", actual[0], s, baseline["first"]),
            ("flip", actual[1], s, baseline["events"]["s145"]["first"]),
            ("U", paths, dates, baseline["events"]["U"]["first"]),
        ]:
            if name == "U":
                active = flags
            else:
                active = exp.old.mask(*exp.old.e.histories(y))
            logs[name] = {}
            for tag, b in [("real", bank), ("model", model)]:
                t, hit, _ = exp.scan(y, b, n, start, cal, active)
                if tag == "real":
                    assert t.tolist() == saved
                elif name == "U":
                    assert int(hit.sum()) == original["paired"][str(seed - 480)]["model"]["timely"]
                logs[name][tag] = t.tolist()

        def score(tag, logs=logs):
            t = np.array(logs["flip"][tag])
            raw = np.array(logs["raw"][tag])
            return (t >= 145) & (t <= 336) & ~((raw >= 145) & (raw <= 336))

        a, b = score("real"), score("model")
        assert int(a.sum()) == baseline["events"]["s145"]["new"]
        counts = {"real": blocks(a), "model": blocks(b), "gained": blocks(b & ~a), "lost": blocks(a & ~b)}
        print(seed, counts, flush=True)
        result[str(seed)] = {"counts": counts, "log": logs}
    # Keep the first run's provenance. The reporting manifest covers this verifier.
    result["hashes"] = {
        "README.md": exp.sources.sha(HERE / "README.md"),
        "check.py": exp.sources.sha(HERE / "check.py.orig"),
        "manifest.json": exp.sources.sha(exp.OUT / "manifest.json"),
    }
    exp.save("neighbor_check.json", result, verify)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    main(p.parse_args().verify)
