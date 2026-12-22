"""Audit fixed two-sided native ADWIN annotation on another measurement system."""

import argparse
import hashlib
import io
import json
import runpy
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from sensor import EVERY, FIT, SIZE, anchors, check, classify, read

from fleetcal.native import _river_detector

HERE = Path(__file__).resolve().parent
ACQUIRE = runpy.run_path(str(HERE / "fetch.py"))
G = HERE.parent / "E229G-direction"
sys.path.insert(0, str(G))
FROZEN = runpy.run_path(str(G / "run.py"))
H = FROZEN["H"]
HISTORY = FROZEN["HISTORY"]
replay = FROZEN["replay_adwin"]
expected = FROZEN["expected"]
check(FROZEN["WARM"] == SIZE, "wrong model offset")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


def raw(bits, name):
    out = []
    for start in range(0, len(bits), H):
        detector = _river_detector(name)
        for t, bit in enumerate(bits[start : start + H].tolist()):
            detector.update(bit)
            if detector.drift_detected:
                out.append(start + t)
    return out


def logs(bits, times):
    data = replay(bits)
    native = []
    issues = {p: [] for p in ("change", "worsening", "binary", "higher_only")}
    for e in data["events"]:
        t = e.pop("index") - SIZE
        e.update({"selected_index": t, "raw_index": FIT + EVERY * t + EVERY - 1, "time_seconds": float(times[t])})
        native.append(t)
        for key in ("change", "worsening", "binary"):
            if e["evidence"][key]["would_issue"]:
                issues[key].append(t)
        if e["evidence"]["change"]["would_issue"] and e["up"] > e["down"] and e["up"] > 0:
            issues["higher_only"].append(t)
    check(native == raw(bits, "adwin"), "native ADWIN flags")
    places = {
        "adwin": native,
        "continuous": [i - SIZE for i in data.pop("continuous")],
        "ddm": raw(bits, "ddm"),
        "ph": raw(bits, "ph"),
        **issues,
    }
    data["places"] = places
    return data


def assess(marks, times, bits, events, width):
    places = events["places"]
    n = len(bits)
    by_time = {e["selected_index"]: e for e in events["events"]}
    totals = {key: {"count": len(ts), "hits": 0, "circular": 0.0} for key, ts in places.items()}
    ordered = {k: np.asarray(v, dtype=int) for k, v in places.items()}
    records = []
    causes = {"no_native_flag": 0, "before_bank": 0, "rank": 0, "capacity": 0, "matched": 0}
    next_index = np.r_[marks[1:], n]
    prev_index = np.r_[0, marks[:-1]]
    for i, mp in enumerate(marks):
        t = int(mp)
        end = min(t + width, int(next_index[i]))
        before = bits[max(int(prev_index[i]), t - 192) : t]
        after = bits[t : min(t + 192, int(next_index[i]))]
        hits = {}
        for key, ts in ordered.items():
            pos = int(ts.searchsorted(t))
            totals[key]["circular"] += expected(places[key], n, end - t)
            if pos < len(ts) and ts[pos] < end:
                x = int(ts[pos])
                totals[key]["hits"] += 1
                hits[key] = {"lag": x - t, "seconds": float(times[x] - times[t])}
        if "change" in hits:
            reason = "matched"
            hits["change"]["direction"] = by_time[t + hits["change"]["lag"]]["direction"]
        elif "adwin" not in hits:
            reason = "no_native_flag"
        else:
            observed = [e for x, e in by_time.items() if t <= x < end]
            if all(e["period"] <= HISTORY for e in observed):
                reason = "before_bank"
            elif any(20 * e["evidence"]["change"]["rank"][0] <= e["evidence"]["change"]["rank"][1] for e in observed):
                reason = "capacity"
            else:
                reason = "rank"
        causes[reason] += 1
        records.append(
            {
                "index": t,
                "raw_index": FIT + EVERY * t + EVERY - 1,
                "time_seconds": float(times[t]),
                "end_exclusive": end,
                "before": [int(before.sum()), len(before)],
                "after": [int(after.sum()), len(after)],
                "hits": hits,
                "status": reason,
            }
        )
    for item in totals.values():
        item["off_window_or_repeated"] = item["count"] - item["hits"]
    main = totals["change"]
    status = "not_passed"
    if 2 * totals["adwin"]["hits"] < len(marks):
        status = "raw_opportunity_too_low"
    if (
        len(marks) >= 5
        and 2 * main["hits"] >= len(marks)
        and 2 * main["hits"] >= main["count"]
        and main["hits"] > main["circular"]
    ):
        status = "passed_screen"
    return {"anchors": len(marks), "methods": totals, "outcomes": causes, "screen": status}, records


def toy():
    a = np.zeros((SIZE + EVERY * 100 + 5, 19))
    a[:, 0] = np.arange(len(a)) / 100
    a[:, 3:] = np.arange(len(a))[:, None] % 10
    a[:, 2] = (a[:, 3] >= 5).astype(float)
    buf = io.BytesIO()
    np.savetxt(buf, a, header="Time synthetic", comments="")
    buf.seek(0)
    train, sample, changes, meta = read(buf, fit=SIZE)
    check(np.array_equal(sample, a[SIZE + EVERY - 1 :: EVERY]), "toy sampling grid")
    check(not classify(train, sample).any(), "toy nearest neighbors")
    _, _, audit = anchors(train, sample, changes, fit=SIZE)
    check(audit["skipped"] > 0, "skipped micro-transitions")
    examples = []
    for x, y in ((0, 0), (0, 1), (1, 0)):
        path = np.array([0] * (H * HISTORY) + [x] * 240 + [y] * 480, dtype=np.uint8)
        clock = np.arange(len(path)) * 0.1
        events = logs(path, clock)
        result, markers = assess(np.array([H * HISTORY + 240]), clock, path, events, 192)
        check(result["methods"]["change"]["hits"] == int(x != y), "directional check")
        check(result["methods"]["higher_only"]["hits"] == int(y > x), "direction censoring")
        examples.append(markers[0])
    return {"toy": examples, "grid": meta}


def compute(inputs):
    pin = ACQUIRE["PIN"]
    path = ACQUIRE["ARCHIVE"]
    recorded = json.loads(pin.read_bytes())
    inputs["archive"] = sha(path)
    check(recorded["archive"] == inputs["archive"], "UCI archive mismatch")
    inputs["streams"] = recorded["files"]
    summary = {}
    labels = {}
    flags = {}
    with ZipFile(path) as archive:
        for name in ACQUIRE["NAMES"]:
            spec = recorded["files"][name]
            item = archive.getinfo(spec["member"])
            check(item.CRC == spec["crc"] and item.file_size == spec["size"], "archive entry mismatch")
            with archive.open(item) as file:
                train, test, states, meta = read(file)
            bits = classify(train, test)
            times = test[:, 0]
            log = logs(bits, times)
            target, other, details = anchors(train, test, states)
            meta.update(
                {
                    "positive_fit": int((train[:, 2] > 0).sum()),
                    "classes_in_fit": len(np.unique(train[:, 2] > 0)),
                    "errors": int(bits.sum()),
                    "positive_test": int((test[:, 2] > 0).sum()),
                }
            )
            flags[name] = log
            labels[name] = {"decimation": details}
            summary[name] = {"coverage": meta}
            for key, marks, width in (
                ("primary", target, 192),
                ("secondary", target, 1000),
                ("any_setpoint", other, 192),
            ):
                result, records = assess(marks, times, bits, log, width)
                summary[name][key] = result
                labels[name][key] = records
    passed = all(
        s["primary"]["screen"] == "passed_screen" and s["coverage"]["classes_in_fit"] == 2 for s in summary.values()
    )
    return {
        "summary.json": encode({"pass_both": passed, "streams": summary}),
        "events.json": encode(flags),
        "markers.json": encode(labels),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {
        f: sha(HERE / f)
        for f in (
            "run.py",
            "sensor.py",
            "fetch.py",
            "protocol.json",
            "../E229E-output-replay/replay.py",
            "../E229G-direction/run.py",
            "../E229G-direction/fetch.py",
            "../E229G-direction/protocol.json",
            "../../fleetcal/native.py",
        )
    }
    inputs = {}
    if args.pilot:
        files = {"pilot.json": encode(toy())}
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
                "results": "toy_ok"
                if args.pilot
                else {k: v["primary"] for k, v in json.loads(files["summary.json"])["streams"].items()},
            }
        )
    )


if __name__ == "__main__":
    main()
