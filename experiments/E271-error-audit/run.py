"""E271. Source-level replay, e-values and natural-event diagnostics."""

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[variable] = "1"
HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
RES = HERE / "results"
sys.path.insert(0, str(CODE))

import archives
import checks
import extra
import numpy as np
import river
import scipy
import steel


def pack(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def save(file, value, verify):
    raw = pack(value)
    target = RES / file
    if verify or target.exists():
        if target.read_bytes() != raw:
            raise ValueError(f"{target.name} mismatch")
    else:
        RES.mkdir(exist_ok=True)
        with target.open("xb") as f:
            f.write(raw)
    return hashlib.sha256(raw).hexdigest()


def stream_summary(row):
    x = row["bits"]
    info = row["info"]
    assert x.dtype == np.uint8 and x.ndim == 1 and len(x) >= 720 and set(x) <= {0, 1}
    if "confusion_matrix" in info:
        base = int(np.argmax(info["train"]["class_counts"]))
        info["constant_train_class"] = base
        info["constant_errors"] = int(np.sum(row["y"] != base))
        assert np.sum(info["confusion_matrix"]) - np.trace(info["confusion_matrix"]) == x.sum()
    result = {"name": row["name"], "source": row["source"], "info": info, "full": checks.diagnostic(x)}
    signals = checks.flags(x)
    result["flags"] = {key: len(ticks) for key, ticks in signals.items()}
    blocks = []
    if len(x) > 720:
        for i in range(0, len(x) - 719, 720):
            b = checks.diagnostic(x[i : i + 720])
            b.update(start=i, inside=sum(i < a < i + 720 for a in row["marks"]))
            blocks.append(b)
    result["blocks"] = blocks
    if "first" in row:
        result["first"] = checks.diagnostic(row["first"])
    else:
        result["loss_sha256"] = hashlib.sha256(x.tobytes()).hexdigest()
        result["events"] = checks.events(row, signals)
        result["flag_indices"] = signals
    return result


def summarize(rows, groups):
    tests = [t for row in rows for t in [row["full"], *row["blocks"]]]
    tests.extend(row["first"] for row in rows if "first" in row)
    n = 3 * len(tests) + len(groups)
    threshold = math.log(n / 0.05)

    def reject(item):
        return {key: score >= threshold for key, score in item["log_e"].items()}

    def tally(items):
        verdicts = [reject(t) for t in items]
        return {
            "n": len(items),
            **{key: sum(int(r[key]) for r in verdicts) for key in ("memory", "stability", "iid")},
            "m1": sum(int(r["memory"] or r["stability"]) for r in verdicts),
        }

    def events(sub, w):
        data = [r[str(w)] for r in sub]
        up = [r for r in data if r["delta"] > 0]
        other = [r for r in data if r["delta"] <= 0]
        large = [r for r in data if r["delta"] >= 0.1]
        supported = [r for r in data if r["within"] is not None]

        def hits(a):
            return sum(r["flags"]["or"][1] is not None for r in a)

        return {
            "n": len(data),
            "full_width": sum(r["w"] == w for r in data),
            "up": len(up),
            "equal": sum(r["delta"] == 0 for r in data),
            "up10": len(large),
            "or_after": hits(data),
            "or_before": sum(int(r["flags"]["or"][0]) for r in data),
            "or_up": hits(up),
            "or_other": hits(other),
            "or_up10": hits(large),
            "with_common_class": len(supported),
            "up_within": sum(int(r["within"] > 0) for r in supported),
            "up10_within": sum(int(r["within"] >= 0.1) for r in supported),
            "by_detector": {k: sum(r["flags"][k][1] is not None for r in data) for k in ("adwin", "ddm", "ph")},
        }

    eventlist = [v for row in rows for v in row.get("events", [])]
    ev = {}
    for source in sorted({v["group"] for v in eventlist}):
        sub = [v for v in eventlist if v["group"] == source]
        prior = [v["old_window"] for v in sub if v["old_window"]]
        clean = [v for v in prior if v["clean"]]
        ev[source] = {
            "48": events(sub, 48),
            "192": events(sub, 192),
            "legacy": {
                "all": len(prior),
                "strong": sum(v["strong"] for v in prior),
                "clean": len(clean),
                "clean_strong": sum(v["strong"] for v in clean),
                "clean_same_class": sum(v["constant_class"] for v in clean),
                "clean_same_strong": sum(v["strong"] and v["constant_class"] for v in clean),
            },
        }
    sources = {}
    for s in sorted({v["source"] for v in rows}):
        sub = [v for v in rows if v["source"] == s]
        windows = [t for r in sub for t in (r["blocks"] or [r["full"]])]
        sources[s] = {
            "facts": sum(v["full"]["n"] for v in sub),
            "errors": sum(v["full"]["errors"] for v in sub),
            "or_flags": sum(v["flags"]["or"] for v in sub),
            "full": tally([v["full"] for v in sub]),
            "streams_with_m1_rejection": sum(tally([v["full"], *v["blocks"]])["m1"] > 0 for v in sub),
            "blocks": tally(windows),
            "unmarked_blocks": tally([v for v in windows if v.get("inside", 0) == 0]),
        }
    return {
        "m": n,
        "log_e_cutoff": threshold,
        "e_cutoff": n / 0.05,
        "sources": sources,
        "events": ev,
        "siemens_first": tally([v["first"] for v in rows if "first" in v]),
        "joint": [{**r, "reject": r["log_e"] >= threshold} for r in groups],
        "decision": "rejected" if any(v["streams_with_m1_rejection"] for v in sources.values()) else "open",
    }


def main(verify):
    files = {"pilot.json": save("pilot.json", checks.pilot(), verify)}
    rows = []
    for group, load in (
        ("extra", extra.load),
        ("steel", steel.load),
        ("siemens", archives.siemens),
        ("insects", archives.insects),
        ("gas", archives.gas),
    ):
        bundle = []
        for r in load():
            print(r["source"], r["name"], len(r["bits"]), flush=True)
            v = stream_summary(r)
            rows.append(v)
            filename = f"{group}-{len(bundle)}.json"
            files[filename] = save(filename, v, verify)
            bundle.append(r)
        if group == "siemens":
            joint = checks.joint(bundle)
    assert len(rows) == 20 and len(joint) == 22
    summary = summarize(rows, joint)
    files["summary.json"] = save("summary.json", summary, verify)
    scripts = [HERE / name for name in ("README.md", "run.py", "extra.py", "steel.py", "archives.py", "checks.py")]
    manifest = {
        "input": {p.relative_to(CODE).as_posix(): archives.sha(p) for p in scripts + archives.INPUTS},
        "outputs": files,
        "versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "river": river.__version__,
        },
    }
    save("manifest.json", manifest, verify)
    print(json.dumps({k: v for k, v in summary.items() if k != "joint"}, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    modes = cli.add_mutually_exclusive_group(required=True)
    for mode in ("pilot", "run", "verify"):
        modes.add_argument("--" + mode, action="store_true")
    args = cli.parse_args()
    if args.pilot:
        print(checks.pilot())
    else:
        main(args.verify)
