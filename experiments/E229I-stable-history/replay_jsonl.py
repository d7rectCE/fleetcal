"""Replay both UCI 322 ADWIN logs through the single-model JSONL CLI and verify E229I.

No downloads and no writes. No dense sensor data or programming of the instruments is required.
The replay supplies recorded changes to qualify *past* periods. The primary windows are used
only in the evaluation after the CLI has closed. No archive is asserted to be exchangeable.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "E229H-uci-transfer" / "results"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path, digest):
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == digest, f"hash mismatch {path.name}")
    return json.loads(data)


def tape(source, markers):
    changes = {row["index"] for row in markers["any_setpoint"]}
    scores = {e["selected_index"]: max(e["up"], e["down"]) for e in source["events"]}
    # Only a complete, verified detector log can encode silent ticks as null.
    check(sorted(scores) == source["places"]["adwin"], "incomplete flag log")
    out = bytearray()
    for i in range(source["n"]):
        changed = "true" if i in changes else "false"
        score = repr(scores[i]) if i in scores else "null"
        out.extend(f'{{"tick":{i + 1},"changed":{changed},"score":{score}}}\n'.encode("ascii"))
    return bytes(out)


def replay(name, source, markers, saved, summary, verbose):
    proc = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(HERE / "output_rank.py")],
        input=tape(source, markers),
        capture_output=True,
        timeout=120,
        check=False,
    )
    check(proc.returncode == 0, proc.stderr.decode("utf8", "replace"))
    rows = [json.loads(raw) for raw in proc.stdout.splitlines()]
    end = rows.pop()
    check(
        end
        == {
            "ticks": source["n"],
            "bank_periods": saved["periods"],
            "complete": source["n"] % 720 == 0,
            "reviewed": False,
        },
        "end marker",
    )
    for flag, old in zip(rows, saved["events"], strict=True):
        expected = {k: v for k, v in old.items() if k not in ("selected_index", "time_seconds", "direction")}
        check(flag == expected and flag["p_value"] is None and not flag["issued"], "changed decision")
    proposed = [r["tick"] - 1 for r in rows if r["would_issue"]]
    hits = sum(any(m["index"] <= t < m["end_exclusive"] for t in proposed) for m in markers["primary"])
    check(
        len(proposed) == summary["full"]["issues"] and hits == summary["full"]["outcomes"]["matched"], "changed counts"
    )
    if verbose:
        for record in rows:
            print(json.dumps({"stream": name, "kind": "flag", **record}))
    return {
        "stream": name,
        "kind": "summary",
        "ticks": end["ticks"],
        "last_period_complete": end["complete"],
        "flags_verified": len(rows),
        "issues_simulated": len(proposed),
        "matches_192": hits,
        "presence_switches": len(markers["primary"]),
        "p_basis": "descriptive_only",
        "issues_live": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", action="store_true", help="Include every verified native flag as a JSON line.")
    args = parser.parse_args()
    state = json.loads((HERE / "results/status.json").read_bytes())
    check(state["state"] == "complete" and not state["pilot"], "incomplete reference")
    check(
        hashlib.sha256((HERE / "output_rank.py").read_bytes()).hexdigest() == state["source"]["output_rank.py"],
        "CLI changed",
    )
    upstream = read(PARENT / "status.json", state["input"]["status.json"])
    check(upstream["state"] == "complete" and not upstream["pilot"], "incomplete parent")
    events, markers = [read(PARENT / f, state["input"][f]) for f in ("events.json", "markers.json")]
    traces, stats = [read(HERE / "results" / f, state["outputs"][f]) for f in ("trace.json", "summary.json")]
    for name, stream in events.items():
        result = replay(name, stream, markers[name], traces[name]["stable192"], stats[name]["stable192"], args.events)
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
