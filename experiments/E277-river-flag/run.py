"""One command for the registered E277–E280 analysis. No network access."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numba
import numpy as np
import pandas
import river
import scipy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "E276-river-score"))
import audit
import field
import model

from fleetcal import FleetCal


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def pilot():
    for k, typ in enumerate(field.types):
        m = FleetCal(typ(), seed=27700, flag_calibration=True, flag_attempts=64, max_draws=19)
        x = np.r_[np.zeros(128), np.ones(128)] if k else np.arange(60, dtype=float)
        assert any(m.update(float(v))["drift_detected"] for v in x)
        s, _ = model.score_all(x.reshape(1, -1), k, m.params)
        model.rank_all(x.reshape(1, -1), s, k, m.params, np.random.default_rng(27800))
    h, _ = field.diagnostics(np.arange(32, dtype=float), np.random.default_rng(28000), 10)
    assert h.shape == (5,)
    print("pilot ok", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("assertions required")
    pilot()
    if args.pilot:
        return
    res = HERE / "results"
    if not args.verify:
        res.mkdir(exist_ok=True)
    outputs = {}

    def emit(name, blob):
        if isinstance(blob, np.ndarray):
            f = io.BytesIO()
            np.save(f, blob, allow_pickle=False)
            blob = f.getvalue()
        if args.verify:
            if (res / name).read_bytes() != blob:
                raise ValueError(f"mismatch {name}")
        else:
            (res / name).write_bytes(blob)
        outputs[name] = sha(blob)

    files = (
        [HERE / f for f in ("README.md", "run.py", "field.py", "model.py")]
        + [ROOT / "fleetcal" / f for f in ("river_flag.py", "_river_score.py", "river_score.py", "__init__.py")]
        + [Path(audit.__file__), field.ny, model.old / "summary.json", *field.scada]
    )
    summary = json.loads((model.old / "summary.json").read_bytes())
    for name, value in summary["outputs"].items():
        if sha((model.old / name).read_bytes()) != value:
            raise ValueError(name)
    if sha(Path(audit.__file__).read_bytes()) != summary["input"]["experiments/E276-river-score/audit.py"]:
        raise ValueError("generator changed")
    result = {
        "versions": [m.__version__ for m in (np, numba, pandas, scipy, river)],
        "inputs": {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in files},
    }
    result["synthetic"] = model.synthetic(emit)
    result["field"] = field.field(emit)
    result["outputs"] = dict(outputs)
    emit("summary.json", (json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
    print("verified" if args.verify else "written", len(outputs), outputs["summary.json"])


if __name__ == "__main__":
    main()
