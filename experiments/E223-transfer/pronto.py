"""Load verified PRONTO runs with intervention labels from the operator log."""

import csv
import hashlib
import json
import math
from collections import defaultdict
from collections.abc import Iterator
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np

MINUTE = timedelta(minutes=1)
EPOCH = datetime(1899, 12, 30)
INTERVENTIONS = {
    "air_blockage",
    "air_leakage",
    "diverted_flow",
    "airflow_setpoint",
    "waterflow_setpoint",
    "air_and_water_setpoint",
}


def analog_tag(tag):
    return tag.startswith(("FT", "PT", "LI")) and tag.endswith("/OUT.CV") and "PID" not in tag and "SP" not in tag


def header(rows):
    next(rows)
    tags = next(rows)
    if next(rows)[0].strip() != "TIMESTAMP":
        raise ValueError("Unexpected PRONTO CSV header")
    selected = {}
    for pos, raw in enumerate(tags):
        tag = raw.strip()
        if analog_tag(tag):
            if tag in selected:
                raise ValueError(f"Duplicated analog tag: {tag}")
            selected[tag] = pos
    return selected


def verify(path, expected):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return actual


def parse_stamp(raw, excel):
    try:
        if excel:
            return EPOCH + timedelta(seconds=round(float(raw) * 86400))
        return datetime.strptime(raw, "%m/%d/%Y %H:%M")
    except ValueError:
        return None


def value_at(row, pos):
    if pos >= len(row):
        return math.nan
    try:
        value = float(row[pos])
    except ValueError:
        return math.nan
    return value if math.isfinite(value) else math.nan


def read_day(path, tags, meta):
    samples = []
    buckets = defaultdict(list)
    previous = None
    excel = meta["timestamp_precision"] != "minute"
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        positions_by_tag = header(rows)
        positions = [positions_by_tag[tag] for tag in tags]
        for row in rows:
            stamp = parse_stamp(row[0].strip(), excel) if row else None
            if stamp is None:
                continue
            if previous is not None and stamp < previous:
                raise ValueError(f"Non-monotone SCADA timestamp in {path}")
            previous = stamp
            minute = stamp.replace(second=0, microsecond=0)
            buckets[minute].append((len(samples), stamp))
            samples.append([value_at(row, pos) for pos in positions])
    if len(samples) != meta["rows_with_parseable_timestamps"]:
        raise ValueError(f"Unexpected SCADA row count in {path}")
    complete = {}
    for minute, bucket in buckets.items():
        if len(bucket) != 60:
            continue
        if excel and any(stamp != minute + timedelta(seconds=i) for i, (_, stamp) in enumerate(bucket)):
            continue
        complete[minute] = bucket[0][0]
    return np.asarray(samples, dtype=np.float64), complete


def load(root: Path) -> Iterator[tuple[str, np.ndarray, list[tuple[int, str]], dict]]:
    """Yield one series per civil day and place changes after their logged minute."""
    events_path = root / "PRONTO-events.json"
    payload = events_path.read_bytes()
    labels = json.loads(payload)
    log_sha = verify(root / "PRONTO-Operation-log.xlsx", labels["log_sha256"])
    inputs = {
        "operation_log": log_sha,
        "events": hashlib.sha256(payload).hexdigest(),
    }
    common = None
    for name in labels["scada"]:
        with (root / name).open(encoding="utf-8-sig", newline="") as file:
            daily_tags = header(csv.reader(file))
        if common is None:
            common = list(daily_tags)
        else:
            common = [tag for tag in common if tag in daily_tags]
    if not common:
        raise ValueError("No common PRONTO analog tags")

    for name, metadata in sorted(labels["scada"].items(), key=lambda item: item[1]["first_timestamp"]):
        csv_sha = verify(root / name, metadata["sha256"])
        values, complete = read_day(root / name, common, metadata)
        grouped = defaultdict(set)
        for event in labels["events"]:
            if event["scada"]["file"] == name and event["kind"] in INTERVENTIONS:
                stamp = datetime.fromisoformat(event["reported_wall_time"])
                grouped[stamp].add(event["kind"])
        kept = sorted(stamp for stamp in grouped if stamp + MINUTE in complete)
        marks = [(complete[stamp + MINUTE], "+".join(sorted(grouped[stamp]))) for stamp in kept]
        meta = {
            "tags": list(common),
            "scada_timestamp_precision": metadata["timestamp_precision"],
            "event_precision": "operator wall-clock minute, timezone unspecified",
            "alignment": "first row of the next complete recorded minute",
            "sample_rate_hz": 1,
            "complete_scada_minutes": len(complete),
            "adjacent_complete_scada_minutes": sum(stamp + MINUTE in complete for stamp in complete),
            "adjacent_intervention_minutes": sum(b - a == MINUTE for a, b in pairwise(kept)),
            "marked_minutes": len(marks),
            "unmapped_intervention_minutes": [stamp.isoformat() for stamp in sorted(set(grouped) - set(kept))],
            "sha256": {**inputs, "process_csv": csv_sha},
        }
        yield f"PRONTO-{metadata['first_timestamp'][:10]}", values, marks, meta
