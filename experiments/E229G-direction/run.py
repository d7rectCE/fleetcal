"""Fixed directional audit on ADWIN flags, including two new author-ordered CSVs."""

import argparse
import hashlib
import json
import sys

import numpy as np
from fetch import DATA, HERE, PIN, STREAMS

from fleetcal.native import _river_detector, flag_score

E = HERE.parent / "E229E-output-replay"
sys.path.insert(0, str(E))
from replay import HISTORY, WARM, H, check, mistakes

E223 = HERE.parent / "E223-transfer"
METHODS = ("cold", "continuous", "change", "worsening", "binary")


def encode(obj):
    return (json.dumps(obj, allow_nan=False, indent=2) + "\n").encode()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def flags(path):
    detector = _river_detector("adwin")
    for t, bit in enumerate(path):
        detector.update(bit)
        if detector.drift_detected:
            yield t


def replay_adwin(bits):
    path = bits.tolist()
    events = []
    bank = {policy: [] for policy in METHODS[2:]}
    for start in range(0, len(path), H):
        data = path[start : start + H]
        maxima = dict.fromkeys(bank, None)
        issued = set()
        for t in flags(data):
            prefix = data[: t + 1]
            up = flag_score(prefix)
            down = flag_score(1 - x for x in prefix)
            score = {"change": max(up, down), "worsening": up, "binary": 1.0}
            evidence = {}
            for key, x in score.items():
                denominator = len(bank[key]) + 1
                numerator = 1 + sum(y is not None and y >= x for y in bank[key])
                maxima[key] = x if maxima[key] is None else max(maxima[key], x)
                issue = 20 * numerator <= denominator and key not in issued
                if issue:
                    issued.add(key)
                evidence[key] = {"rank": [numerator, denominator], "p_value": None, "would_issue": issue}
            events.append(
                {
                    "index": WARM + start + t,
                    "period": start // H + 1,
                    "tick": t + 1,
                    "up": up,
                    "down": down,
                    "direction": "higher_error" if up > down else "lower_error" if up < down else "neutral",
                    "evidence": evidence,
                }
            )
        for key, x in maxima.items():
            n = len(bank[key])
            eligible = n == HISTORY and x is not None and all(z is None or x > z for z in bank[key])
            check(eligible == (key in issued), "online vs closed maximum")
            if n < HISTORY and len(data) == H:
                bank[key].append(x)
    return {
        "events": events,
        "continuous": [WARM + i for i in flags(path)],
        "bank": bank,
        "mistakes_sha256": hashlib.sha256(bits.tobytes()).hexdigest(),
        "n": len(bits),
        "errors": int(bits.sum()),
    }


def expected(places, n, width):
    """Fraction of circular shifts with a hit in a fixed window."""
    if not places:
        return 0.0
    ordered = sorted(set(places))
    gaps = np.diff([*ordered, n + ordered[0]])
    return int(np.minimum(gaps, width).sum()) / n


def assess(out, bits, anchors, width):
    n = len(bits)
    index = {item["index"]: item for item in out["events"]}
    places = {"cold": list(index), "continuous": out["continuous"]}
    for method in METHODS[2:]:
        places[method] = [t for t, event in index.items() if event["evidence"][method]["would_issue"]]
    totals = {method: {"signals": len(ts), "matched": 0, "circular": 0.0} for method, ts in places.items()}
    rows = []
    for i, anchor in enumerate(anchors):
        next_mark = anchors[i + 1] if i + 1 < len(anchors) else WARM + n
        stop = min(next_mark, anchor + width)
        before = bits[max(0, anchor - WARM - 192) : anchor - WARM]
        after = bits[anchor - WARM : min(anchor + 192, next_mark) - WARM]
        delta = after.mean() - before.mean()
        direction = "higher_error" if delta > 0 else "lower_error" if delta < 0 else "neutral"
        row = {
            "anchor": anchor,
            "until_exclusive": stop,
            "error_before": [int(before.sum()), len(before)],
            "error_after": [int(after.sum()), len(after)],
            "observed_direction": direction,
            "first": {},
        }
        for method, ts in places.items():
            t = next((x for x in ts if anchor <= x < stop), None)
            totals[method]["circular"] += expected(ts, n, stop - anchor)
            totals[method]["matched"] += int(t is not None)
            row["first"][method] = None if t is None else {"index": t, "lag": t - anchor}
            if t is not None and method != "continuous":
                row["first"][method]["direction"] = index[t]["direction"]
                row["first"][method]["agrees"] = direction == index[t]["direction"]
        rows.append(row)
    for cell in totals.values():
        cell["unmatched"] = cell["signals"] - cell["matched"]
    return {"methods": totals, "anchors": rows}


def summarize(data, names, width):
    result = {
        method: {
            k: sum(data[name][width]["methods"][method][k] for name in names)
            for k in ("matched", "signals", "unmatched", "circular")
        }
        for method in METHODS
    }
    labels = [anchor for name in names for anchor in data[name][width]["anchors"]]
    matches = [r["first"]["change"] for r in labels if r["first"]["change"] is not None]
    return {
        "anchors": len(labels),
        "methods": result,
        "change_directions_agree": sum(int(x["agrees"]) for x in matches),
    }


def pilot():
    quiet = [0] * (H * HISTORY)
    samples = [quiet + [0] * H, quiet + [0] * 240 + [1] * 480, quiet + [1] * 240 + [0] * 480]
    stats = []
    for path in samples:
        bits = np.asarray(path, dtype=np.uint8)
        out = replay_adwin(bits)
        stats.append(assess(out, bits, [WARM + H * HISTORY + 240], 192)["anchors"][0])
    check(stats[0]["first"]["cold"] is None, "quiet")
    for i, direction in ((1, "higher_error"), (2, "lower_error")):
        check(stats[i]["first"]["change"]["direction"] == direction, "unexpected drift direction")
    for ts in ([], [2], [2, 4, 8], [0, 9]):
        for width in range(1, 11):
            brute = sum(any((x + s) % 10 < width for x in ts) for s in range(10)) / 10
            check(brute == expected(ts, 10, width), "circular coverage")
    return {"toy": stats}


def keys(data):
    # IEEE binary64 tuples, identical signed zeros normalized. Class is part of the key.
    for row in data:
        yield hashlib.sha256(row.tobytes()).digest()


def compute(inputs):
    e223 = E223 / "results" / "insects.json"
    previous = E / "results" / "events.json"
    prior = json.loads(previous.read_bytes())
    original = json.loads(e223.read_bytes())
    inputs.update(
        {"pin": sha(PIN), "E223": sha(e223), "E229E": sha(previous), "E223protocol": sha(E223 / "protocol.json")}
    )
    external = json.loads(PIN.read_bytes())
    check(set(external) == set(STREAMS), "missing source")
    details = {}
    logs = {}
    oldkeys = set()
    overlap = {}
    for name in [*prior, *STREAMS]:
        src = DATA / (name + ".csv")
        inputs[src.name] = sha(src)
        is_new = name in STREAMS
        digest = external[name]["sha256"] if is_new else original["input_files"][src.name]
        check(digest == inputs[src.name], "CSV changed")
        data = np.loadtxt(src, delimiter=",")
        data[data == 0] = 0.0
        if is_new:
            check(len(data) == external[name]["rows"], "source length")
        bits = mistakes(data)
        out = replay_adwin(bits)
        if not is_new:
            check(out["mistakes_sha256"] == prior[name]["mistakes_sha256"], "model mismatch")
            for key in ("events", "continuous"):
                old = [x["index"] for x in prior[name][key] if "adwin" in x["detectors"]]
                current = out[key] if key == "continuous" else [x["index"] for x in out[key]]
                check(old == current, "ADWIN mismatch")
            oldkeys.update(keys(data))
        logs[name] = out
        del data
    # Only now attach the two groups of external anchors and audit input overlap.
    labels = {**json.loads((E223 / "protocol.json").read_bytes())["anchors"], **STREAMS}
    for name, out in logs.items():
        data = np.loadtxt(DATA / (name + ".csv"), delimiter=",")
        data[data == 0] = 0.0
        bits = mistakes(data)
        check(hashlib.sha256(bits.tobytes()).hexdigest() == out["mistakes_sha256"], "prediction replay")
        if name in STREAMS:
            ids = list(keys(data))
            train = set(ids[:WARM])
            reused = np.asarray([item in oldkeys for item in ids])
            own = np.asarray([item in train for item in ids])
            overlap[name] = {
                "n": len(ids),
                "in_balanced": int(reused.sum()),
                "fit_in_balanced": int(reused[:WARM].sum()),
                "test_in_own_fit": int(own[WARM:].sum()),
                "windows": {
                    str(t): {"in_balanced": int(reused[t : t + 192].sum()), "in_own_fit": int(own[t : t + 192].sum())}
                    for t in labels[name]
                },
            }
        details[name] = {str(w): assess(out, bits, labels[name], w) for w in (192, 1000)}
    transfer = {w: summarize(details, STREAMS, w) for w in ("192", "1000")}
    dev = {w: summarize(details, prior, w) for w in ("192", "1000")}
    gate = transfer["192"]["methods"]["change"]
    status = "not_passed"
    if gate["matched"] >= 3 and 2 * gate["matched"] >= gate["signals"] and gate["matched"] > gate["circular"]:
        status = "passed_for_external_validation_only"
    if transfer["192"]["methods"]["cold"]["matched"] < 3:
        status = "native_opportunity_below_target"
    return {
        "summary.json": encode(
            {"status": status, "transfer": transfer, "development": dev, "overlap": overlap, "streams": details}
        ),
        "events.json": encode(logs),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {
        f: sha(HERE / f)
        for f in ("run.py", "fetch.py", "protocol.json", "../E229E-output-replay/replay.py", "../../fleetcal/native.py")
    }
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
                else json.loads(files["summary.json"])["transfer"],
            }
        )
    )


if __name__ == "__main__":
    main()
