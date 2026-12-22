"""Build a compact JSON from the three frozen studies and exact analytical bounds."""

import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
EXP = HERE.parent
OUT = HERE / "report"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def analytic(path):
    return json.loads(
        subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(path)], check=True, capture_output=True, timeout=240
        ).stdout
    )


def write_once(path, data):
    b = (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
    if path.exists() and path.read_bytes() != b:
        raise ValueError(f"{path} differs")
    if not path.exists():
        path.write_bytes(b)


def main():
    ph = CODE / "tools/window_probability.py"
    scripts = {"adwin": HERE / "adwin_bound.py", "ddm": HERE / "ddm_bound.py", "ph": ph}
    proofs = {k: analytic(v) for k, v in scripts.items()}
    for key in ("adwin", "ddm"):
        assert Fraction(proofs[key]["window_lower_exact"]) <= proofs["ph"]["bound_ph"]["endpoint_crossing_probability"]
    paths = [
        OUT / "summary.json",
        EXP / "E232-block-field/results/summary.json",
        EXP / "E233-block-labels/results/table.csv",
    ]
    s = json.loads(paths[0].read_text(encoding="utf-8"))
    f = json.loads(paths[1].read_text(encoding="utf-8"))["summary"]
    lab = [r for r in csv.DictReader(paths[2].read_text(encoding="utf-8-sig").splitlines()) if r["stream"] == "TOTAL"]
    assert sum(x["paths"] for x in f.values()) == 25
    data = {
        "scope": "Synthetic K=100 T=1 H=720 q=1/2000. L=1 except repeat24 (L=24). Choose one detector or their union. Confirmation checks at multiples of 24 after any flag until period close.",
        "synthetic_design": "River 0.26.1. Independent binary losses with probability .15 through tick 240, then .45/.25 or a ramp to .45 by tick 480. Timely first release in 241..432. Two independent 4000-path series per alternative.",
        "field_design": "Original first reviews and paired stress on 25 paths (10 Kelmarsh, 10 Penmanshiel, 5 Siemens). Two masks applied to the same paths. Neither original nor labeled archives define false reviews.",
        "hashes": {str(v.relative_to(CODE).as_posix()): sha(v) for v in [*paths, *scripts.values()]},
        "methods": {},
    }
    for d in ("adwin", "ddm", "ph", "or"):
        lower = (
            proofs[d]["timely_lower"]
            if d in ("adwin", "ddm")
            else proofs["ph"]["bound_ph"]["timely_release_probability_lower"]
        )
        result = {"step45_confirm_lower": lower, "synthetic": {}, "field": {}, "markers": {}}
        for c in ("iid", "step45", "step25", "ramp", "markov", "season", "repeat", "repeat24"):
            pair = {}
            for mode in ("strict", "confirm"):
                rows = [r for r in s["rows"] if r["cell"] == c and r["method"] == f"{d}_{mode}"]
                assert len(rows) == 2
                n = sum(r["n"] for r in rows)
                hits = sum(r["count"] for r in rows)
                pair[mode] = {"n": n, "hits": hits, "share": hits / n}
                if c == "step45" and mode == "confirm":
                    pair[mode]["compatibility"] = [
                        {
                            "seed": r["seed"],
                            "lower": r["lower"],
                            "upper": r["upper"],
                            "test": "contradicted"
                            if r["upper"] < lower
                            else "supported"
                            if r["lower"] >= lower
                            else "compatible",
                        }
                        for r in rows
                    ]
                if c in ("step45", "step25", "ramp"):
                    pair[mode].update(
                        flag_by_deadline=sum(r["gate_by_deadline"] for r in rows),
                        post_flag_by_deadline=sum(r["post_flag_by_deadline"] for r in rows),
                        early=sum(r["early"] for r in rows),
                        penalized_delay=sum(r["penalized_delay"] for r in rows) / 2,
                    )
            result["synthetic"][c] = pair
        for pol in ("raw", "strict", "confirm"):
            key = pol + "." + d
            result["field"][pol] = {
                "original_reviews": sum(x["original_first"][key] for x in f.values()),
                **{
                    name: [
                        sum(x["stress"][str(seed)]["policies"][key][name] for x in f.values())
                        for seed in (23201, 23202)
                    ]
                    for name in ("timely", "new_timely", "lost_timely")
                },
            }
            result["markers"][pol] = {
                r["source"]: {
                    k: int(r[k]) for k in ("hits", "markers", "signals", "matched_signals", "outside_windows")
                }
                for r in lab
                if r["policy"] == key
            }
        data["methods"][d] = result
    write_once(OUT / "proofs.json", proofs)
    write_once(OUT / "detectors.json", data)
    for k, j in data["methods"].items():
        print(
            k,
            j["step45_confirm_lower"],
            [j["synthetic"]["step45"][x]["share"] for x in ("strict", "confirm")],
            j["field"]["confirm"],
        )


if __name__ == "__main__":
    main()
