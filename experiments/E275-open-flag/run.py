"""Run a fixed replay, or verify its outputs from the immutable cache."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import river
import scipy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import archive
import field
import paired

from fleetcal.open_mae import OpenMAE


def pilot():
    for flags, loss, expected in [([1, 0, 0], [1, 4, 0], 2), ([0, 0, 1], [4, 1, 0], 3), ([1, 0, 0], [1, 1, 1], None)]:
        m = OpenMAE({"a": [1, 1, 1]}, horizon=3, minimum=2, quota="1/4", tolerance=0)
        rows = [m.update(x, flag=bool(b)) for x, b in zip(loss, flags)]
        assert rows[-1]["issued_at"] == expected
        assert sum(r["alert"] for r in rows) == int(expected is not None)


def digest(x):
    return hashlib.sha256(x).hexdigest()


def encode(x):
    return (json.dumps(x, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("assertions required")
    pilot()
    print("pilot ok", flush=True)
    if not args.verify:
        archive.download()
    model, a = paired.replay()
    print("paired", model["total"], flush=True)
    zema = paired.zema()
    print("ZeMA", len(zema), flush=True)
    f, plan, x = field.field()
    print("transfer", f["summaries"], flush=True)
    stream = io.StringIO()
    np.savetxt(stream, a, fmt="%d", delimiter=",", comments="", header=",".join(a.dtype.names))
    flags = field.cusum(field.features(x, np.array(f["scales"])), np.array(f["center"]), np.array(f["sd"]))
    events = "".join(
        json.dumps(
            {
                "position": i,
                "losses": dict(zip(archive.ZONES, abs(row).tolist())),
                "flags": dict(zip(field.NAMES, bits.tolist())),
            },
            allow_nan=False,
        )
        + "\n"
        for i, (row, bits) in enumerate(zip(x, flags), 1)
    )
    outputs = {"paths.csv": stream.getvalue().encode(), "plan.json": encode(plan), "events.jsonl": events.encode()}
    paths = [HERE / v for v in ("README.md", "field.py", "paired.py", "archive.py", "run.py")]
    paths += [ROOT / "fleetcal" / v for v in ("open_mae.py", "mae_tolerance.py", "annotate_open.py", "annotate_mae.py")]
    paths += [paired.folder(148) / f"results/cohort-{i}.npz" for i in [0, 1]]
    paths += [
        paired.folder(274) / "run.py",
        paired.folder(274) / "results/summary.json",
        paired.folder(69) / "replay.py",
        paired.folder(69) / "results/paths.npz",
        paired.folder("05J") / "input/hydraulics.zip",
        next(HERE.parent.glob("E37-*/replay_weak_faults.py")),
    ]
    result = {
        "model": model,
        "zema": zema,
        "field": f,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "river": river.__version__,
        "inputs": {p.relative_to(ROOT).as_posix(): digest(p.read_bytes()) for p in paths},
        "outputs": {k: digest(v) for k, v in outputs.items()},
    }
    outputs["summary.json"] = encode(result)
    dest = HERE / "results"
    if not args.verify:
        dest.mkdir(exist_ok=True)
    for k, data in outputs.items():
        if args.verify:
            if (dest / k).read_bytes() != data:
                raise ValueError(f"mismatch {k}")
        else:
            (dest / k).write_bytes(data)
    print("verified" if args.verify else "written", digest(outputs["summary.json"]))


if __name__ == "__main__":
    main()
