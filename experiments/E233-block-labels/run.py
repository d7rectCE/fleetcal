"""Replay pinned binary forecasts and join archived labels after decisions."""

import argparse
import csv
import hashlib
import json
import runpy
import sys
from bisect import bisect_left
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
DATA = HERE.parents[2] / "tmp"
E223 = EXPERIMENTS / "E223-transfer"
E229E = EXPERIMENTS / "E229E-output-replay"
E229H = EXPERIMENTS / "E229H-uci-transfer"
ENGINE = EXPERIMENTS / "E231-block-check" / "block_engine.py"
H = 720
WIDTH = 192
DETECTORS = ("adwin", "ddm", "ph", "or")


def read_json(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def pin(path, expected):
    if digest(path) != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")


def insects(manifest):
    status_path = E229E / "results/status.json"
    status = read_json(status_path)
    protocol = E223 / "protocol.json"
    summary = E223 / "results/insects.json"
    replay = E229E / "replay.py"
    manifest["manifest"] = digest(status_path)
    manifest["input"] = status["input"]
    pin(E229E / "protocol.json", status["source"]["protocol.json"])
    pin(protocol, status["input"]["E223_protocol"])
    pin(summary, status["input"]["E223_summary"])
    pin(replay, status["source"]["replay.py"])
    mistakes = runpy.run_path(str(replay))["mistakes"]
    anchors = read_json(protocol)["anchors"]
    for row in read_json(summary)["streams"]:
        name = row["name"]
        path = DATA / "drift-insects" / f"{name}.csv"
        pin(path, status["input"][path.name])
        bits = mistakes(np.loadtxt(path, delimiter=","))
        if len(bits) != row["scored"] or float((bits == 0).mean()) != row["forecast"]["accuracy"][0]:
            raise ValueError(f"Frozen INSECTS predictions disagree for {name}")
        yield name, bits, [i - 2048 for i in anchors[name]], None


def uci(manifest):
    status_path = E229H / "results/status.json"
    status = read_json(status_path)
    summary = E229H / "results/summary.json"
    markers = E229H / "results/markers.json"
    sensor = E229H / "sensor.py"
    archive_path = DATA / "uci-322" / "uci-322.zip"
    manifest["manifest"] = digest(status_path)
    manifest["input"] = status["input"]
    pin(sensor, status["source"]["sensor.py"])
    pin(E229H / "protocol.json", status["source"]["protocol.json"])
    pin(summary, status["outputs"]["summary.json"])
    pin(markers, status["outputs"]["markers.json"])
    pin(archive_path, status["input"]["archive"])
    frozen = runpy.run_path(str(sensor))
    expected = read_json(summary)["streams"]
    recorded = read_json(markers)
    with ZipFile(archive_path) as archive:
        for name, spec in status["input"]["streams"].items():
            member = archive.getinfo(spec["member"])
            if (member.CRC, member.file_size) != (spec["crc"], spec["size"]):
                raise ValueError(f"Archive entry mismatch: {name}")
            with archive.open(member) as stream:
                train, test, raw, _ = frozen["read"](stream)
            bits = frozen["classify"](train, test)
            marks, _, _ = frozen["anchors"](train, test, raw)
            coverage = expected[name]["coverage"]
            archive_marks = [row["index"] for row in recorded[name]["primary"]]
            if (len(bits), int(bits.sum()), marks.tolist()) != (
                coverage["test_rows"],
                coverage["errors"],
                archive_marks,
            ):
                raise ValueError(f"Frozen UCI predictions or labels disagree for {name}")
            yield name, bits, marks.tolist(), test[:, 0]


def scores(bits, evaluate):
    paths = []
    signals = {
        policy: []
        for policy in (
            *(f"{arm}.{d}" for arm in ("raw", "raw_first", "strict", "confirm") for d in DETECTORS),
            "mean",
        )
    }
    reference = bits[:H]
    for start in range(H, len(bits) - H + 1, H):
        result = evaluate(reference, bits[start : start + H])
        paths.append({"start": start, **result})
        for detector in DETECTORS:
            ticks = result["flags"][detector]
            signals[f"raw.{detector}"].extend(start + t - 1 for t in ticks)
            if ticks:
                signals[f"raw_first.{detector}"].append(start + ticks[0] - 1)
            for arm in ("strict", "confirm"):
                decision = result[arm][detector]
                if decision is not None:
                    signals[f"{arm}.{detector}"].append(start + decision - 1)
        if result["mean"] is not None:
            signals["mean"].append(start + result["mean"] - 1)
    return paths, signals


def assess(marks, signals, size, times):
    rows = []
    counts = {key: {"signals": len(ticks), "hits": 0, "matched_signals": 0} for key, ticks in signals.items()}
    for anchor, following in zip(marks, [*marks[1:], size] if marks else [], strict=True):
        stop = min(anchor + WIDTH, following)
        row = {
            "index": anchor,
            "stop_exclusive": stop,
            "eligible_ticks": max(0, min(stop, size // H * H) - max(anchor, H)),
            "signals": {},
        }
        for key, ticks in signals.items():
            pos = bisect_left(ticks, anchor)
            end = bisect_left(ticks, stop, lo=pos)
            counts[key]["matched_signals"] += end - pos
            if pos == end:
                row["signals"][key] = None
                continue
            first = ticks[pos]
            counts[key]["hits"] += 1
            hit = {"lag": first - anchor}
            if times is not None:
                hit["seconds"] = float(times[first] - times[anchor])
            row["signals"][key] = hit
        rows.append(row)
    for totals in counts.values():
        totals["outside_windows"] = totals["signals"] - totals["matched_signals"]
    return rows, counts


def pilot(evaluate):
    patterns = (
        (np.zeros(H, dtype=int), np.zeros(H, dtype=int)),
        (np.zeros(H, dtype=int), np.ones(H, dtype=int)),
        (np.ones(H, dtype=int), np.r_[np.zeros(H // 2, dtype=int), np.ones(H // 2, dtype=int)]),
    )
    for ref, query in patterns:
        paths, signals = scores(np.r_[ref, query], evaluate)
        result = paths[0]
        assert result["flags"]["or"] == sorted({t for d in DETECTORS[:-1] for t in result["flags"][d]})
        assert all(result["strict"][d] in [None, *result["flags"][d]] for d in DETECTORS)
        assert all(result["confirm"][d] is None or min(result["flags"][d]) <= result["confirm"][d] for d in DETECTORS)
        marks, _ = assess([H, H + WIDTH], signals, H * 2, None)
        assert all(mark["eligible_ticks"] == WIDTH for mark in marks)


def write_json(path, data, verify):
    if verify:
        if read_json(path) != data:
            raise ValueError(f"Replay differs from {path}")
    else:
        path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(ENGINE.parent))
    from block_engine import evaluate

    if args.pilot:
        pilot(evaluate)
        print("E233 pilot passed")
        return
    status = {
        "source": {"run": digest(Path(__file__)), "engine": digest(ENGINE), "protocol": digest(HERE / "README.md")}
    }
    summary = {}
    details = {}
    table = []
    for source, load in (("INSECTS", insects), ("UCI gas", uci)):
        status[source] = {}
        summary[source] = {}
        details[source] = {}
        for name, bits, marks, times in load(status[source]):
            paths, signals = scores(bits, evaluate)
            rows, counts = assess(marks, signals, len(bits), times)
            summary[source][name] = {
                "loss_sha256": hashlib.sha256(bits.tobytes()).hexdigest(),
                "observations": len(bits),
                "periods": len(paths),
                "tail_observations": len(bits) % H,
                "markers": len(marks),
                "unavailable_markers": sum(row["eligible_ticks"] == 0 for row in rows),
                "policies": counts,
            }
            details[source][name] = {"paths": paths, "markers": rows}
            for policy, values in counts.items():
                table.append({"source": source, "stream": name, "policy": policy, "markers": len(marks), **values})
    for source, streams in summary.items():
        markers = sum(row["markers"] for row in streams.values())
        counts = {
            policy: {
                key: sum(row["policies"][policy][key] for row in streams.values())
                for key in next(iter(streams.values()))["policies"][policy]
            }
            for policy in next(iter(streams.values()))["policies"]
        }
        for policy, values in counts.items():
            table.append({"source": source, "stream": "TOTAL", "policy": policy, "markers": markers, **values})
    out = HERE / "results"
    if not args.verify:
        out.mkdir(exist_ok=True)
    write_json(out / "summary.json", summary, args.verify)
    write_json(out / "details.json", details, args.verify)
    if args.verify:
        with (out / "table.csv").open(encoding="utf-8", newline="") as stream:
            if list(csv.DictReader(stream)) != [{key: str(value) for key, value in row.items()} for row in table]:
                raise ValueError("Replay differs from table.csv")
    else:
        with (out / "table.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    status["outputs"] = {name: digest(out / name) for name in ("summary.json", "details.json", "table.csv")}
    write_json(out / "status.json", status, args.verify)


if __name__ == "__main__":
    main()
