"""One frozen grid, real discordance, measured label arrival and no tuning on the holdout."""

import argparse
import itertools
import json
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from fetch import STATIONS, source

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.recurrent import RecurrentMonitor

src = source("run.py")
OUT = HERE / "results"
DEV = HERE.parent / "E216-rolling/results/facts.jsonl"
DEFAULT = ("binary", 0.0, 48, 0.5)
SCENARIOS = ("natural", "two8", "two4", "two2", "sustain8")


def development():
    rows = [json.loads(line) for line in DEV.read_bytes().splitlines()]
    return [prepare([r for r in rows if (r["address"] in src.STATIONS) == first]) for first in (True, False)]


def prepare(rows):
    for row in rows:
        obs, arrive, issue, available = [
            datetime.fromisoformat(row[k]) for k in ("observed_at", "received_at", "predicted_at", "feature_received")
        ]
        assert available <= issue < obs <= arrive
        row["arrival_hour"] = (arrive - src.TEST) / src.HOUR
    assert len({r["id"] for r in rows}) == len(rows)
    return sorted(rows, key=lambda r: (r["arrival_hour"], r["address"]))


def holdout():
    src.HERE = HERE
    rows = []
    meta = {}
    for station in STATIONS:
        obs, bad, superseded = src.read_station(station)
        facts, model = src.make_rows(station, obs)
        rows += facts
        meta[station] = {**model, "n": len(facts), "invalid": bad, "superseded": superseded}
    return prepare(rows), meta


def loss(error, scale):
    return int(abs(error) > 2) if scale == "binary" else min(1.0, abs(error) / 4)


def replay(rows, config, scenario, mode="standalone", trace=None):
    scale, delta, recovery, mass = config
    names = sorted({r["address"] for r in rows})
    assert len(names) == 6
    monitor = RecurrentMonitor(
        names,
        horizon=240,
        stride=6,
        alpha=0.05,
        delta=delta,
        recovery=recovery,
        rule="fixed80",
        first_mass=mass,
        mode=mode,
        detectors=("ph",) if mode == "flags" else (),
        followup=24 if mode == "flags" else 0,
    )
    times = {k: [] for k in names}
    ticks = dict.fromkeys(names, 0)
    extra = 0.0
    disagreements = 0
    for row in rows:
        k = row["address"]
        i = row["index"]
        affected = 12 <= i < 84 or 144 <= i < 216
        bias = 0.0
        if scenario == "sustain8" and i >= 12:
            bias = 8.0
        if scenario.startswith("two") and affected:
            bias = float(scenario[-1])
        y = loss(row["candidate"] + bias - row["actual"], scale)
        original = loss(row["candidate"] - row["actual"], scale)
        c = loss(row["control"] - row["actual"], scale)
        extra += y - original
        disagreements += int(original != c)
        ticks[k] += 1
        decision = monitor.update(k, y, c, tick=ticks[k])
        if decision.alert:
            times[k].append((i, row["arrival_hour"]))
        if trace is not None and (decision.flags or decision.alert or decision.recovered):
            trace.append(
                {
                    **asdict(decision),
                    "id": row["id"],
                    "case": scenario,
                    "mode": mode,
                    "received_at": row["received_at"],
                    "loss": y,
                    "control_loss": c,
                }
            )

    def hit(b, j, lo, hi):
        return len(b) > j and lo <= b[j][0] < hi and b[j][1] < hi

    pairs = (
        sum(hit(v, 0, 12, 84) and hit(v, 1, 144, 216) for v in times.values()) if scenario.startswith("two") else None
    )
    return {
        "by_address": times,
        "both": pairs,
        "addresses": sum(bool(v) for v in times.values()),
        "multiple": sum(len(v) > 1 for v in times.values()),
        "added_loss": extra,
        "different": disagreements,
    }


def screen(samples):
    results = []
    for config in itertools.product(("binary", "clipped"), (0.0, 0.05, 0.10), (24, 36, 48), (0.0, 0.5)):
        scores = {}
        for scenario in SCENARIOS:
            field = "addresses" if scenario == "natural" else "multiple" if scenario == "sustain8" else "both"
            scores[scenario] = sum(replay(r, config, scenario)[field] for r in samples)
        results.append({"config": config, **scores})
    valid = [r for r in results if r["natural"] <= 4 and r["sustain8"] <= 1]
    selected = (
        max(valid, key=lambda r: (r["two8"], r["two4"], r["two2"], -r["natural"], -r["sustain8"], r["config"][2]))[
            "config"
        ]
        if valid
        else DEFAULT
    )
    return results, selected


def main(verify):
    src.pilot()
    screens, config = screen(development())
    print(json.dumps({"screen": len(screens), "frozen": config}), flush=True)
    rows, stations = holdout()
    trace = []
    stats = {
        "configuration": config,
        "n": len(rows),
        "screen": screens,
        "stations": stations,
        "runs": {},
        "coverage": sum(v["n"] >= 200 for v in stations.values()) >= 4,
    }
    for mode in ("standalone", "flags"):
        stats["runs"][mode] = {}
        for scenario in SCENARIOS:
            values = replay(rows, config, scenario, mode, trace)
            stats["runs"][mode][scenario] = values
        result = stats["runs"][mode]
        print(
            json.dumps(
                {
                    "mode": mode,
                    "n": len(rows),
                    "different": result["natural"]["different"],
                    "raw": result["natural"]["addresses"],
                    "multiple8": result["sustain8"]["multiple"],
                    "pairs_8_4_2": [result[key]["both"] for key in ("two8", "two4", "two2")],
                }
            )
        )
    primary = stats["runs"]["standalone"]
    stats["pass"] = stats["coverage"] and primary["two8"]["both"] >= 4 and primary["sustain8"]["multiple"] <= 1
    stats["sources"] = {
        p.relative_to(CODE).as_posix(): src.digest(p)
        for p in (
            Path(__file__),
            Path(src.__file__),
            HERE / "fetch.py",
            HERE / "protocol.json",
            HERE / "input/manifest.json",
            HERE / "input/early-manifest.json",
            DEV,
            CODE / "fleetcal/episodes.py",
            CODE / "fleetcal/recurrent.py",
            CODE / "fleetcal/live.py",
        )
    }
    OUT.mkdir(exist_ok=True)
    src.OUT = OUT
    stats["files"] = {
        "facts.jsonl": src.save("facts.jsonl", src.lines(rows), verify),
        "events.jsonl": src.save("events.jsonl", src.lines(trace), verify),
    }
    src.save("summary.json", (json.dumps(stats, indent=2, allow_nan=False) + "\n").encode(), verify)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    main(cli.parse_args().verify)
