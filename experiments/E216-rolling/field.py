"""Untuned second cohort and engineering replay of the first, using actual label arrival order."""

import argparse
import json
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import numpy as np
from fetch import STATIONS, module

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.recurrent import RecurrentMonitor

source = module("receipt_sample", "E215-receipt/run.py")
OUT = HERE / "results"
CONFIG = OUT / "summary.json"


def replay(rows, stations, rule, extra, case, mode):
    monitor = RecurrentMonitor(
        stations,
        horizon=240,
        stride=6,
        recovery=48,
        rule=rule,
        first_mass=extra,
        mode=mode,
        detectors=("adwin", "ddm", "ph"),
        followup=24 if mode == "flags" else 0,
    )
    counters = {k: 0 for k in stations}
    by_address = {k: [] for k in stations}
    records = []
    for row in rows:
        k = row["address"]
        counters[k] += 1
        index = row["index"]
        bias = 8.0 if 12 <= index < 84 or 144 <= index < 216 else 0.0
        f = row["candidate"] if case == "natural" else row["control"] + bias
        y = int(abs(f - row["actual"]) > 2)
        c = int(abs(row["control"] - row["actual"]) > 2)
        result = monitor.update(k, y, c, tick=counters[k])
        if result.alert:
            when = (datetime.fromisoformat(row["received_at"]) - source.TEST) / source.HOUR
            by_address[k].append([index, when])
        if result.alert or result.recovered or result.flags:
            records.append(
                {
                    **asdict(result),
                    "id": row["id"],
                    "case": case,
                    "mode": mode,
                    "received_at": row["received_at"],
                    "y": y,
                    "c": c,
                }
            )

    def success(times):
        return (
            len(times) >= 2
            and 12 <= times[0][0] < 84
            and times[0][1] < 84
            and 144 <= times[1][0] < 216
            and times[1][1] < 216
        )

    return {
        "alerts": sum(map(len, by_address.values())),
        "issues": by_address,
        "both_by_receipt": sum(success(t) for t in by_address.values()) if case != "natural" else None,
        "flags": sum(len(r["flags"]) for r in records),
    }, records


def main(verify):
    source.pilot()
    rule, extra, _ = json.loads(CONFIG.read_bytes())["selected"]
    summary = {"profile": [rule, extra], "recovery": 48, "samples": {}, "sources": {}}
    files = [
        Path(__file__),
        HERE / "protocol.json",
        CONFIG,
        HERE / "fetch.py",
        Path(source.__file__),
        CODE / "fleetcal/recurrent.py",
        CODE / "fleetcal/episodes.py",
    ]
    all_rows = []
    trace = []
    for name, stations in (("development", source.STATIONS), ("new", STATIONS)):
        rows = []
        meta = {}
        if name == "new":
            source.HERE = HERE
        for filename in ["input/manifest.json", "input/early-manifest.json"]:
            files.append(source.HERE / filename)
        for k in stations:
            obs, bad, dups = source.read_station(k)
            facts, model = source.make_rows(k, obs)
            rows.extend(facts)
            meta[k] = {
                **model,
                "evaluated": len(facts),
                "invalid": bad,
                "superseded": dups,
                "disagreements": sum(
                    (abs(r["candidate"] - r["actual"]) > 2) != (abs(r["control"] - r["actual"]) > 2) for r in facts
                ),
            }
        rows.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
        assert len({r["id"] for r in rows}) == len(rows)
        if name == "development":
            assert source.lines(rows) == (source.HERE / "results/facts.jsonl").read_bytes()
        for row in rows:
            assert (
                datetime.fromisoformat(row["feature_received"])
                <= datetime.fromisoformat(row["predicted_at"])
                < datetime.fromisoformat(row["observed_at"])
                <= datetime.fromisoformat(row["received_at"])
            )
        all_rows.extend(rows)
        stat = {
            "addresses": meta,
            "n": len(rows),
            "coverage_pass": sum(d["evaluated"] >= 200 for d in meta.values()) >= 4,
            "receipt_delay_seconds_p50_p95_max": np.quantile(
                [r["delay_seconds"] for r in rows], [0.50, 0.95, 1.0]
            ).tolist(),
            "variants": {},
        }
        for case in ("natural", "injected"):
            for mode in ("standalone", "flags"):
                res, readings = replay(rows, stations, rule, extra, case, mode)
                stat["variants"][case + "/" + mode] = res
                trace.extend(readings)
        summary["samples"][name] = stat
        print(
            json.dumps(
                {
                    "cohort": name,
                    "n": len(rows),
                    "coverage": stat["coverage_pass"],
                    "delays": stat["receipt_delay_seconds_p50_p95_max"],
                    "methods": {k: [v["alerts"], v["both_by_receipt"]] for k, v in stat["variants"].items()},
                }
            )
        )
    summary["sources"] = {p.relative_to(CODE).as_posix(): source.digest(p) for p in files}
    source.OUT = OUT
    summary["files"] = {
        "facts.jsonl": source.save("facts.jsonl", source.lines(all_rows), verify),
        "events.jsonl": source.save("events.jsonl", source.lines(trace), verify),
    }
    source.save("field.json", (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode(), verify)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    main(cli.parse_args().verify)
