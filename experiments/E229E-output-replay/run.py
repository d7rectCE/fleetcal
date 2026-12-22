"""E229E. Author markers are joined only after all predictions and flag decisions."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from replay import DETECTORS, HISTORY, POLICIES, WARM, H, check, mistakes, scan

from fleetcal.native import _flag_events

HERE = Path(__file__).resolve().parent
E223 = HERE.parent / "E223-transfer"
DATA = HERE.parents[2] / "tmp" / "drift-insects"
LEGACY = E223 / "results" / "insects.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def group_events(result):
    groups = {}
    for source, prefix in (("events", "raw"), ("continuous", "continuous")):
        events = result[source]
        for name in DETECTORS:
            groups[f"{prefix}_{name}"] = [e["index"] for e in events if name in e["detectors"]]
        groups[f"{prefix}_or"] = [e["index"] for e in events]
    for policy in POLICIES:
        groups[policy] = [e["index"] for e in result["events"] if e["evidence"][policy]["would_issue"]]
    return groups


def assess(result, bits, anchors, width):
    groups = group_events(result)
    end = WARM + len(bits)
    totals = {k: {"signals": len(v), "matched": 0} for k, v in groups.items()}
    rows = []
    for i, mark in enumerate(anchors):
        until = min(mark + width, anchors[i + 1] if i + 1 < len(anchors) else end, end)
        left = max(mark - 192, anchors[i - 1] if i else WARM, WARM)
        right = min(mark + 192, anchors[i + 1] if i + 1 < len(anchors) else end, end)
        check(left < mark < right, "invalid marker")
        pre = bits[left - WARM : mark - WARM]
        post = bits[mark - WARM : right - WARM]
        lags = {}
        for name, events in groups.items():
            first = next((x for x in events if mark <= x < until), None)
            lags[name] = first - mark if first is not None else None
            totals[name]["matched"] += int(first is not None)
        in_window = [e for e in result["events"] if mark <= e["index"] < until]
        stages = {p: sorted({event["evidence"][p]["reason"] for event in in_window}) for p in POLICIES}
        rows.append(
            {
                "index": mark,
                "until_exclusive": until,
                "period": (mark - WARM) // H + 1,
                "bank_ready_at_onset": mark >= WARM + H * HISTORY,
                "eligible_ticks": max(0, until - max(mark, WARM + H * HISTORY)),
                "pre_error": [int(pre.sum()), len(pre)],
                "post_error": [int(post.sum()), len(post)],
                "lag": lags,
                "gate_reasons": stages,
            }
        )
    for item in totals.values():
        item["unmatched"] = item["signals"] - item["matched"]
    return {"by_method": totals, "anchors": rows}


def validate(result, bits):
    """Independent trigger extraction through E212 and closed-period rank comparison."""
    rows = result["events"]
    for name in DETECTORS:
        expected = []
        for i in range(0, len(bits), H):
            for tick, s in _flag_events(bits[i : i + H].tolist(), name):
                expected.append((WARM + i + tick - 1, s))
        observed = [(r["index"], r["evidence"]["severity"]["score"]) for r in rows if name in r["detectors"]]
        check(observed == expected, "E212 flag mismatch")
    for p in POLICIES:
        old = []
        for item in result["periods"]:
            x = item["maxima"][p]
            passing = x is not None and len(old) >= HISTORY and all(y is None or x > y for y in old)
            check(passing == (p in item["first_crossing"]), "period rank vs online")
            if item["complete"] and len(old) < HISTORY:
                old.append(x)


def pilot():
    quiet = [0] * (H * HISTORY)
    paths = [quiet + [0] * H, quiet + [0] * 240 + [1] * 480, ([0] * 100 + [1] * 200 + [0] * 420) * 20 + [1] * 83]
    answers = []
    for raw in paths:
        bits = np.asarray(raw, dtype=np.uint8)
        out = scan(bits)
        validate(out, bits)
        sample = assess(out, bits, [WARM + 19 * H + 240], 192)
        answers.append(
            {
                "n": len(bits),
                "raw": len(out["events"]),
                "issues": sample["by_method"]["severity"]["signals"],
                "last_complete": out["periods"][-1]["complete"],
            }
        )
    check(answers[0]["raw"] == 0 and answers[1]["issues"] == 1 and not answers[-1]["last_complete"], "toy checks")
    return {"cases": answers}


def totals(by_stream, width):
    methods = next(iter(by_stream.values()))[width]["by_method"]
    combined = {
        m: {
            k: sum(row[width]["by_method"][m][k] for row in by_stream.values())
            for k in ("matched", "signals", "unmatched")
        }
        for m in methods
    }
    n = sum(len(d[width]["anchors"]) for d in by_stream.values())
    ready = sum(int(a["eligible_ticks"] > 0) for d in by_stream.values() for a in d[width]["anchors"])
    gate = combined["severity"]
    decision = "insufficient_native_opportunity" if combined["raw_or"]["matched"] < 5 else "inspect_calibration"
    if 2 * gate["matched"] >= n and 2 * gate["matched"] >= gate["signals"]:
        decision = "proceed_to_independent_test"
    return {"anchors": n, "at_least_one_ready_tick": ready, "methods": combined, "screen": decision}


def compute(inputs):
    legacy = json.loads(LEGACY.read_bytes())
    original = E223 / "protocol.json"
    check(sha(original) == legacy["sources"]["experiments/E223-transfer/protocol.json"], "different E223 anchors")
    inputs["E223_protocol"] = sha(original)
    inputs["E223_summary"] = sha(LEGACY)
    replays = {}
    mistakes_by_stream = {}
    for stream in legacy["streams"]:
        name = stream["name"]
        source = DATA / (name + ".csv")
        inputs[source.name] = sha(source)
        check(inputs[source.name] == legacy["input_files"][source.name], "input changed")
        bits = mistakes(np.loadtxt(source, delimiter=","))
        check(
            len(bits) == stream["scored"] and float((bits == 0).mean()) == stream["forecast"]["accuracy"][0],
            "E223 accuracy",
        )
        result = scan(bits)
        validate(result, bits)
        replays[name] = result
        mistakes_by_stream[name] = bits
    anchors = json.loads(original.read_bytes())["anchors"]
    check(set(anchors) == set(replays) and sum(map(len, anchors.values())) == 10, "incomplete stream set")
    by_stream = {}
    for name, out in replays.items():
        bits = mistakes_by_stream[name]
        by_stream[name] = {
            "n_test": len(bits),
            "errors": int(bits.sum()),
            "last_period_complete": out["periods"][-1]["complete"],
            "192": assess(out, bits, anchors[name], 192),
            "1000": assess(out, bits, anchors[name], 1000),
        }
    summary = {
        "kind": "descriptive_reuse_not_level_validation",
        "primary": totals(by_stream, "192"),
        "legacy_width": totals(by_stream, "1000"),
        "streams": by_stream,
    }
    return {"summary.json": encode(summary), "events.json": encode(replays)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {f: sha(HERE / f) for f in ("run.py", "replay.py", "protocol.json", "../../fleetcal/native.py")}
    inputs = {}
    if args.pilot:
        files = {"pilot.json": encode(pilot())}
    else:
        prior = json.loads((out / "pilot-status.json").read_bytes())
        check(prior["source"] == src and prior["outputs"]["pilot.json"] == sha(out / "pilot.json"), "pilot provenance")
        files = compute(inputs)
    files["pilot-status.json" if args.pilot else "status.json"] = encode(
        {
            "state": "complete",
            "pilot": args.pilot,
            "source": src,
            "input": inputs,
            "outputs": {f: hashlib.sha256(body).hexdigest() for f, body in files.items()},
        }
    )
    if not args.verify:
        out.mkdir(exist_ok=True)
        check(not any((out / f).exists() for f in files), "already recorded, use --verify")
    for f, body in files.items():
        if args.verify:
            check((out / f).read_bytes() == body, "replay mismatch")
        else:
            with (out / f).open("xb") as file:
                file.write(body)
    print(
        json.dumps(
            {
                "pilot": args.pilot,
                "checked": args.verify,
                "results": json.loads(files["pilot.json"])
                if args.pilot
                else json.loads(files["summary.json"])["primary"],
            }
        )
    )


if __name__ == "__main__":
    main()
