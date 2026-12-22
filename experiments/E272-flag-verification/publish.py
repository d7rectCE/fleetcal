"""Console summary and full checks of same-tick decisions from the E272 ledgers."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"


def collect():
    manifest = json.loads((RES / "manifest.json").read_bytes())
    for name, digest in manifest["outputs"].items():
        if hashlib.sha256((RES / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} changed")
    summary = json.loads((RES / "summary.json").read_bytes())
    out = {}
    print("seed    group       raw     pass   issued_all   issued_in_window   first-flag   lag")
    for seed, rows in summary.items():
        b = np.load(RES / f"{seed}-bank.npy")
        cap = int(np.bincount(b["tick"]).max())
        high = np.full(rows["bank"]["paths"], -np.inf)
        np.maximum.at(high, b["path"], b["score"])
        assert np.array_equal(high, np.load(RES / f"{seed}-maxima.npy"))
        cut = np.sort(high)[-4]
        item = {
            "max_reference_flags_at_same_tick": cap,
            "minimum_possible_conditional_p": [1, cap + 1],
            "fixed_score_strictly_above": float(cut),
            "criterion": rows["criterion"],
        }
        for group in ("null", "step25", "step45", "ramp45"):
            x = np.load(RES / f"{seed}-{group}.npy")
            sub = rows[group]
            valid = x["tick"] > 240 if group != "null" else np.ones(len(x), bool)
            passes = x["score"] > cut
            assert np.array_equal(passes, x["passed"] & 1)
            first = np.full(sub["paths"], 721)
            raw = np.full_like(first, 721)
            np.minimum.at(first, x["path"][passes], x["tick"][passes])
            np.minimum.at(raw, x["path"][valid], x["tick"][valid])
            assert np.array_equal(x["issued"] & 1, first[x["path"]] == x["tick"])
            kept = (first <= 720) & (first >= raw)
            k = int(kept.sum())
            a = sub["iid_fixed"]
            assert k == a.get("retained", a["issued"])
            u = int(((first == raw) & kept).sum())
            assert u == a.get("immediate", u)
            item[group] = {
                "all_ticks": len(x),
                "target_ticks": int(valid.sum()),
                "raw_paths_in_target": sub["opportunities"],
                **a,
                "at_first_target_flag": u,
                "at_later_target_flag": k - u,
            }
            print(
                f"{seed}   {group:8} {valid.sum():6}   {a['target_passed']:6}   {a['issued']:10}   "
                f"{k:16}   {u:10}   {a.get('median_extra', '-')}"
            )
        out[seed] = item
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    file = HERE / "report" / "fixed.json"
    payload = (json.dumps(collect(), ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    if args.verify:
        if file.read_bytes() != payload:
            raise ValueError("fixed.json mismatch")
    else:
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(payload)
