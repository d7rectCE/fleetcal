"""Reassign ranks to the exact E229H event streams using prior external settings only."""

import argparse
import hashlib
import json
from bisect import bisect_left
from pathlib import Path

from output_rank import OutputRank

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "E229H-uci-transfer" / "results"
H = 720
WIDTH = 192
MODES = {"first19": None, "stable0": 0, "stable192": 192}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


def stable(start, changes, guard):
    if guard is None:
        return True
    return start >= guard and bisect_left(changes, start + H) == bisect_left(changes, start - guard)


def play(n, changes, events, guard):
    monitor = OutputRank(horizon=H, guard=guard)
    mapping = {e["selected_index"]: e for e in events}
    check(len(mapping) == len(events), "multiple ADWIN flags per tick")
    changed = set(changes)
    log = []
    for i in range(n):
        score = max(mapping[i]["up"], mapping[i]["down"]) if i in mapping else None
        item = monitor.observe(i + 1, changed=i in changed, score=score)
        if item is not None:
            e = mapping[i]
            item.update({"selected_index": i, "direction": e["direction"], "time_seconds": e["time_seconds"]})
            log.append(item)
    starts = [t for t in range(0, n - H + 1, H) if stable(t, changes, guard)][:19]
    check(monitor.period_ids == [t // H + 1 for t in starts], "external period selection")
    peaks = [max((e["score"] for e in log if t <= e["selected_index"] < t + H), default=None) for t in starts]
    check(peaks == monitor.bank, "peaks including flagless periods")
    for event in log:
        past = [x for start, x in zip(starts, peaks, strict=True) if start + H <= event["selected_index"]]
        check(event["rank"] == [1 + sum(x is not None and x >= event["score"] for x in past), 1 + len(past)], "rank")
    ready = starts[-1] + H if len(starts) == 19 else n
    return {"periods": monitor.period_ids, "maxima": monitor.bank, "ready_from": ready, "events": log}


def rate(num, den):
    return num / den if den else None


def evaluate(log, n, marks, cut=0):
    observed = [e for e in log if e["selected_index"] >= cut]
    issued = [e["selected_index"] for e in observed if e["would_issue"]]
    eligible = [t for t in marks if t >= cut]
    indexes = [e["selected_index"] for e in observed]
    causes = dict.fromkeys(("matched", "no_flag", "history", "rank", "capacity"), 0)
    delays = []
    widths = []
    for j, t in enumerate(eligible):
        end = min(t + WIDTH, eligible[j + 1] if j + 1 < len(eligible) else n)
        widths.append(end - t)
        rows = observed[bisect_left(indexes, t) : bisect_left(indexes, end)]
        hits = [e for e in rows if e["would_issue"]]
        if hits:
            causes["matched"] += 1
            delays.append(hits[0]["selected_index"] - t)
        elif not rows:
            causes["no_flag"] += 1
        elif any(e["reason"] == "capacity" for e in rows):
            causes["capacity"] += 1
        elif any(e["reason"] == "rank" for e in rows):
            causes["rank"] += 1
        else:
            causes["history"] += 1
    gaps = [j - i for i, j in zip(issued, issued[1:] + [issued[0] + n - cut], strict=True)] if issued else []
    circle = sum(sum(min(g, w) for g in gaps) for w in widths) / (n - cut) if n > cut else None
    hits = causes["matched"]
    return {
        "anchors": len(eligible),
        "raw_possible": len(eligible) - causes["no_flag"],
        "issues": len(issued),
        "off_window_or_repeated": len(issued) - hits,
        "outcomes": causes,
        "coverage": rate(hits, len(eligible)),
        "matched_share": rate(hits, len(issued)),
        "lags": delays,
        "circular": circle,
        "screen": len(eligible) >= 5 and 2 * hits >= len(eligible) and 2 * hits >= len(issued) and hits > circle,
    }


def series(coverage, events, markers):
    n = coverage["test_rows"]
    primary = [r["index"] for r in markers["primary"]]
    changes = [r["index"] for r in markers["any_setpoint"]]
    check(set(primary) <= set(changes), "target switches should be part of the controller log")
    modes = {key: play(n, changes, events["events"], guard) for key, guard in MODES.items()}
    for old, new in zip(events["events"], modes["first19"]["events"], strict=True):
        check(
            old["selected_index"] == new["selected_index"]
            and old["evidence"]["change"]["rank"] == new["rank"]
            and old["evidence"]["change"]["would_issue"] == new["would_issue"],
            "first19 differs from E229H",
        )
    start = max(info["ready_from"] for info in modes.values())
    held = [i for i in range(start, n - H + 1, H) if stable(i, changes, WIDTH)]
    rows = {}
    for key, trace in modes.items():
        log = trace["events"]
        full = evaluate(log, n, primary)
        counts = {e["selected_index"] // H for e in log if e["would_issue"]}
        stable_issues = sum(t // H in counts for t in held)
        stable_pass = len(held) >= 20 and 20 * stable_issues <= len(held)
        common_full_end = (n // H) * H
        mature = {t for t in counts if start <= t * H < common_full_end}
        rows[key] = {
            "bank_periods": trace["periods"],
            "bank_with_flags": sum(x is not None for x in trace["maxima"]),
            "first_eligible_index": trace["ready_from"] if len(trace["periods"]) == 19 else None,
            "full": full,
            "all_commands": evaluate(log, n, changes),
            "common_start": start,
            "common": evaluate(log, n, primary, start),
            "held_stable_complete": len(held),
            "held_stable_issues": stable_issues,
            "held_stable_rate": rate(stable_issues, len(held)),
            "other_complete": max(0, (common_full_end - start) // H) - len(held),
            "other_issues": len(mature) - stable_issues,
            "workload_pass": stable_pass,
            "pass_both_gates": full["screen"] and stable_pass,
        }
    return rows, modes


def toy():
    patterns = [[], [0, H - 192 - 1, H + 10], [H - 192, H, 2 * H]]
    summary = []
    for changes in patterns:
        n = 27 * H + 3
        events = [
            {"selected_index": t, "up": float(i + 1), "down": 0.0, "time_seconds": t / 10, "direction": "higher_error"}
            for i, t in enumerate((0, H - 1, H, 22 * H, 22 * H + 1, 27 * H))
        ]
        full = play(n, changes, events, WIDTH)
        cut = 22 * H + 2
        part = play(cut, [t for t in changes if t < cut], events[:-1], WIDTH)
        check(part["events"] == full["events"][:-1], "future inputs changed past output")
        summary.append({"periods": full["periods"], "issues": sum(e["would_issue"] for e in full["events"])})
    check(
        summary[0]["periods"][0] == 2 and summary[1]["periods"][0] == 3 and summary[2]["periods"][0] == 4,
        "guard boundary",
    )
    return summary


def compute(inputs):
    prior = json.loads((SRC / "status.json").read_bytes())
    inputs["status.json"] = sha(SRC / "status.json")
    check(prior["state"] == "complete" and not prior["pilot"], "incomplete E229H")
    for name, value in prior["outputs"].items():
        inputs[name] = sha(SRC / name)
        check(inputs[name] == value, "input drift")
    summary, events, markers = (
        json.loads((SRC / f"{name}.json").read_bytes()) for name in ("summary", "events", "markers")
    )
    stats = {}
    logs = {}
    for key, row in summary["streams"].items():
        stats[key], logs[key] = series(row["coverage"], events[key], markers[key])
    return {"summary.json": encode(stats), "trace.json": encode(logs)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    out = HERE / "results"
    src = {f: sha(HERE / f) for f in ("run.py", "output_rank.py", "protocol.json")}
    inputs = {}
    if args.pilot:
        files = {"pilot-v2.json": encode(toy())}
    else:
        prior = json.loads((out / "pilot-v2-status.json").read_bytes())
        check(
            prior["source"] == src and prior["outputs"]["pilot-v2.json"] == sha(out / "pilot-v2.json"),
            "pilot provenance",
        )
        files = compute(inputs)
    files["pilot-v2-status.json" if args.pilot else "status.json"] = encode(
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
                else {k: v["stable192"]["full"]["outcomes"] for k, v in json.loads(files["summary.json"]).items()},
            }
        )
    )


if __name__ == "__main__":
    main()
