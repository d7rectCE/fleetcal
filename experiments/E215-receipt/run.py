"""Replay official METAR receipts with causal forecasts. Writes JSON only."""

import argparse
import hashlib
import json
import math
import sys
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from fleetcal.episodes import EpisodeMonitor

RULES = json.loads((HERE / "protocol.json").read_bytes())
STATIONS = RULES["stations"]
FIRST = datetime(2026, 12, 2, tzinfo=UTC)
HOUR = timedelta(hours=1)
TEST = FIRST + HOUR * 96
PROFILE_FILE = HERE.parent / "E214-episodes/results/summary.json"
PROFILE = json.loads(PROFILE_FILE.read_bytes())["selected"]
OUT = HERE / "results"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_station(key):
    choices = {}
    late = invalid = 0
    for prefix in ("early-", ""):
        src = HERE / "input" / f"{prefix}{key}.json"
        manifest = json.loads((src.parent / f"{prefix}manifest.json").read_bytes())
        assert digest(src) == manifest[key]["sha256"]
        for r in json.loads(src.read_bytes()):
            assert r["icaoId"] == key
            if r["metarType"] != "METAR":
                continue
            obs = datetime.fromtimestamp(r["obsTime"], UTC)
            received = datetime.fromisoformat(r["receiptTime"])
            hour = obs.replace(minute=0, second=0, microsecond=0)
            if not FIRST <= hour < TEST + 240 * HOUR or (hour < TEST) != bool(prefix):
                continue
            if received < obs or r.get("temp") is None or not math.isfinite(r["temp"]):
                invalid += 1
                continue
            if hour in choices:
                late += 1
                if choices[hour][0] <= received:
                    continue
            choices[hour] = (received, obs, float(r["temp"]))
    return choices, invalid, late


def make_rows(key, src):
    examples = []
    for hour, (receipt, obs, value) in sorted(src.items()):
        issue = hour - HOUR
        previous = max((v for v in src.values() if v[0] <= issue), key=lambda v: v[1], default=None)
        if previous is None:
            continue
        angle = 2 * math.pi * hour.hour / 24
        x = [1.0, math.sin(angle), math.cos(angle), previous[2]]
        examples.append((hour, x, previous[0], issue, obs, receipt, value))
    train = [r for r in examples if r[5] < TEST - HOUR and r[0] < TEST]
    if len(train) < 24:
        raise ValueError(f"{key}: insufficient training")
    x = np.asarray([r[1] for r in train])
    y = np.asarray([r[-1] for r in train])
    coef = np.linalg.solve(x.T @ x + np.diag([0.0, 1.0, 1.0, 1.0]), x.T @ y)
    rows = []
    for hour, features, known, issue, obs, received, value in examples:
        if hour < TEST:
            continue
        assert max(known, max(r[5] for r in train)) <= issue < obs <= received
        rows.append(
            {
                "address": key,
                "id": key + "/" + obs.isoformat(),
                "index": int((hour - TEST) / HOUR),
                "feature_received": known.isoformat(),
                "predicted_at": issue.isoformat(),
                "observed_at": obs.isoformat(),
                "received_at": received.isoformat(),
                "delay_seconds": (received - obs).total_seconds(),
                "candidate": features[3],
                "control": float(coef @ features),
                "actual": value,
            }
        )
    return rows, {
        "fit": len(train),
        "fit_last_receipt": max(r[5] for r in train).isoformat(),
        "coefficients": coef.tolist(),
    }


def pilot():
    # Delayed observation cannot replace a feature that was available at issuance.
    src = {FIRST + i * HOUR: (FIRST + (i + 1) * HOUR, FIRST + i * HOUR + HOUR / 2, float(i % 24)) for i in range(120)}
    prior = make_rows("toy", src)[0]
    src[TEST - 2 * HOUR] = (TEST + HOUR, TEST - 2 * HOUR + HOUR / 2, 1200.0)
    later = make_rows("toy", src)[0]
    assert later[0]["candidate"] == 21 and prior[0]["candidate"] == 22
    before = make_rows("toy", src)[0]
    a, b, _ = src[TEST + HOUR * 10]
    src[TEST + HOUR * 10] = (a, b, 999.0)
    after = make_rows("toy", src)[0]
    assert before[:10] == after[:10] and before[10]["control"] == after[10]["control"]
    del src[TEST + 2 * HOUR]
    assert len(make_rows("toy", src)[0]) == 23


def replay(rows, case, mode):
    monitor = EpisodeMonitor(
        STATIONS,
        horizon=240,
        stride=6,
        recovery=48,
        profile=PROFILE,
        mode=mode,
        detectors=("adwin", "ddm", "ph"),
        followup=24 if mode == "flags" else 0,
    )
    counters = {k: 0 for k in STATIONS}
    by_address = {k: [] for k in STATIONS}
    readings = []
    for row in rows:
        k = row["address"]
        counters[k] += 1
        index = row["index"]
        bias = 8.0 if 12 <= index < 84 or 144 <= index < 216 else 0.0
        f = row["candidate"] if case == "natural" else row["control"] + bias
        y = int(abs(f - row["actual"]) > 2)
        c = int(abs(row["control"] - row["actual"]) > 2)
        r = monitor.update(k, y, c, tick=counters[k])
        if r.alert:
            by_address[k].append((index, (datetime.fromisoformat(row["received_at"]) - TEST) / HOUR))
        if r.alert or r.flags or r.recovered:
            readings.append(
                {
                    "id": row["id"],
                    "case": case,
                    "mode": mode,
                    "observed_at": row["observed_at"],
                    "received_at": row["received_at"],
                    "y": y,
                    "c": c,
                    **asdict(r),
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
        "flags": sum(len(r["flags"]) for r in readings),
    }, readings


def save(name, raw, verify):
    file = OUT / name
    if verify or file.exists():
        if file.read_bytes() != raw:
            raise ValueError(f"{name} changed")
    else:
        with file.open("xb") as f:
            f.write(raw)
    return digest(file)


def lines(rows):
    return "".join(json.dumps(row, allow_nan=False) + "\n" for row in rows).encode()


def main(verify):
    pilot()
    rows = []
    meta = {}
    for k in STATIONS:
        src, bad, duplicates = read_station(k)
        facts, model = make_rows(k, src)
        rows += facts
        meta[k] = {
            **model,
            "evaluated": len(facts),
            "skipped": 240 - len(facts),
            "invalid": bad,
            "superseded": duplicates,
            "disagreements": sum(
                (abs(r["candidate"] - r["actual"]) > 2) != (abs(r["control"] - r["actual"]) > 2) for r in facts
            ),
        }
    assert len({r["id"] for r in rows}) == len(rows)
    rows.sort(key=lambda r: (datetime.fromisoformat(r["received_at"]), r["id"]))
    values = [row["delay_seconds"] for row in rows]
    summary = {
        "selected": PROFILE,
        "stations": meta,
        "n": len(rows),
        "coverage_pass": sum(d["evaluated"] >= 200 for d in meta.values()) >= 4,
        "delay_seconds_p50_p95_max": np.quantile(values, [0.50, 0.95, 1.0]).tolist(),
        "variants": {},
    }
    trace = []
    for case in ["natural", "injected"]:
        for mode in ["standalone", "flags"]:
            answer, events = replay(rows, case, mode)
            summary["variants"][case + "/" + mode] = answer
            trace += events
    summary["sources"] = {
        p.relative_to(CODE).as_posix(): digest(p)
        for p in (
            Path(__file__),
            HERE / "protocol.json",
            HERE / "fetch.py",
            HERE / "input/manifest.json",
            HERE / "input/early-manifest.json",
            PROFILE_FILE,
            CODE / "fleetcal/episodes.py",
            CODE / "fleetcal/live.py",
            CODE / "fleetcal/paired.py",
        )
    }
    OUT.mkdir(exist_ok=True)
    summary["files"] = {
        "facts.jsonl": save("facts.jsonl", lines(rows), verify),
        "events.jsonl": save("events.jsonl", lines(trace), verify),
    }
    save("summary.json", (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode(), verify)
    print(
        json.dumps(
            {
                "n": len(rows),
                "coverage": summary["coverage_pass"],
                "delays": summary["delay_seconds_p50_p95_max"],
                "methods": {k: [v["alerts"], v["both_by_receipt"]] for k, v in summary["variants"].items()},
            }
        )
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--verify", action="store_true")
    main(cli.parse_args().verify)
