"""Reproduce E205 from the byte-verified workbook or the frozen compact slices."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import platform
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib
import numpy as np
import river
from lxml import etree
from river.drift import PageHinkley
from source import (
    ADDRESSES,
    EVENT_COLUMNS,
    HORIZON,
    HOUR,
    HOUR_COLUMNS,
    LOG_AUDIT_COLUMNS,
    SOURCE_MD5,
    SOURCE_SHA256,
    TEST_END,
    TEST_START,
    extract_events,
    extract_hours,
    verify_source,
)

from fleetcal import RiskMonitor

ROOT = Path(__file__).resolve().parent
WORKBOOK = ROOT.parents[2] / "tmp" / "energy-holdout" / "SCADA__monitoring_dataset_2020.xlsx"
Q = 0.005
MODES = {"flags0": ("flags", 0), "flags96": ("flags", 96), "standalone": ("standalone", 0)}
METHODS = (*MODES, "raw", "mean")
SCENARIOS = {"original": 0.0, "plus010": 0.10, "plus030": 0.30}
ONSET = 145
DEADLINES = (192, 576)
PATH_COUNT = 3 * len(ADDRESSES)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def csv_bytes(rows, columns=None):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns or tuple(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return gzip.compress(stream.getvalue().encode(), mtime=0)


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(gzip.decompress(data).decode())))


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def new_monitors(address, reference):
    return {
        name: RiskMonitor(
            {address: reference},
            horizon=HORIZON,
            stride=24,
            delta=0,
            alpha=Q,
            mode=mode,
            followup=followup,
        )
        for name, (mode, followup) in MODES.items()
    }


def run_path(address, block, scenario, reference, live, pilot_flags=None):
    if not reference:
        return []
    shifted = SCENARIOS[scenario]
    monitors = new_monitors(address, reference)
    detector = PageHinkley(mode="up", threshold=8, delta=0.01)
    reference_mean = math.fsum(reference) / len(reference)
    first_raw = first_mean = False
    total = 0.0
    rows = []
    for tick, (hour, clock, base) in enumerate(live, start=1):
        fact = min(1.0, base + shifted) if hour >= ONSET else base
        total += fact
        detector.update(fact)
        flag = bool(detector.drift_detected) if pilot_flags is None else hour in pilot_flags
        boundary = math.sqrt(math.log(HORIZON / Q) * (1 / len(reference) + 1 / tick) / 2)
        mean_hit = total / tick - reference_mean > boundary
        row = {
            "address": address,
            "block": block,
            "scenario": scenario,
            "hour": hour,
            "close": clock,
            "tick": tick,
            "loss": fact,
            "raw_flag": flag,
            "raw_issued": flag and not first_raw,
            "prefix_mean": total / tick,
            "mean_boundary": boundary,
            "mean_hit": mean_hit,
            "mean_issued": mean_hit and not first_mean,
        }
        first_raw |= flag
        first_mean |= mean_hit
        for name, monitor in monitors.items():
            reading = monitor.update(address, fact, flag=flag, tick=tick)
            row.update(
                {
                    f"{name}_p": reading.p_value,
                    f"{name}_fleet_p": min(1, len(ADDRESSES) * reading.p_value),
                    f"{name}_start_tick": reading.start,
                    f"{name}_start_close": live[reading.start - 1][1],
                    f"{name}_witness_mean": reading.window_mean,
                    f"{name}_last_flag_tick": reading.last_flag,
                    f"{name}_eligible": reading.eligible,
                    f"{name}_issued": reading.alert,
                }
            )
            if reading.alert and (not reading.eligible or reading.p_value > Q * (1 + 1e-12)):
                raise AssertionError("Released outside the preregistered rule")
            if (
                name == "flags96"
                and reading.eligible
                and not reading.start <= reading.last_flag <= tick <= reading.last_flag + 96
            ):
                raise AssertionError("Follow-up witness does not include eligible flag")
            if name == "flags0" and reading.eligible != flag:
                raise AssertionError("flags0 consumed a non-flag")
        if flag and len({row[f"{name}_p"] for name in MODES}) != 1:
            raise AssertionError("Policies disagree at the native flag")
        rows.append(row)
    return rows


def first_releases(rows):
    issued = {}
    for row in rows:
        for name in METHODS:
            if row[f"{name}_issued"]:
                if name in issued:
                    raise AssertionError("Multiple releases for one path and mode")
                issued[name] = row["hour"]
    return issued


def pilot(path):
    verify_source(path)
    _, models = extract_hours(path, pilot=True)
    if len(models) != 3 or any(info.get("unavailable") for info in models.values()):
        raise AssertionError("An early pilot address cannot fit the preregistered forecast")
    cases = (
        (np.full(160, 0.05), {25}),
        (np.ones(160), {60}),
        (np.r_[np.full(24, 0.05), np.ones(136)], {23}),
    )
    preliminary = []
    for losses, flags in cases:
        live = [(hour, str(hour), loss) for hour, loss in enumerate(losses, start=1)]
        if flags == {23}:
            live = [row for row in live if row[0] != 24]
        batch = run_path("WT01", 1, "original", [0.05] * 720, live, pilot_flags=flags)
        preliminary.append({name: first_releases(batch).get(name) for name in MODES})
    flat, strong, delayed = preliminary
    if (
        any(value is not None for value in flat.values())
        or strong["flags0"] != 60
        or strong["flags96"] != 60
        or not 1 <= strong["standalone"] < 60
        or delayed["flags0"] is not None
        or not 24 < delayed["standalone"] <= delayed["flags96"] <= 120
    ):
        raise AssertionError("Three policy smoke paths failed")
    return {"early_models": models, "policy_pilots": preliminary}


def prepare(rows, model_info):
    groups, references = defaultdict(list), defaultdict(list)
    for row in rows:
        address, block = row["address"], int(row["block"])
        start, close = datetime.fromisoformat(row["start"]), datetime.fromisoformat(row["close"])
        if close - start != HOUR:
            raise AssertionError("Broken closure time on stored hourly grid")
        row.update({"block": block, "hour": int(row["hour"]), "start": start, "close": close})
        for field in ("power_w", "forecast_w", "loss", "lag_power_w", "lag_wind_m_s"):
            row[field] = None if row[field] == "" else float(row[field])
        info = model_info[address]
        if row["forecast_w"] is not None:
            wind = row["lag_wind_m_s"]
            values = np.array([1.0, row["lag_power_w"] / 1000, wind, wind**2, wind**3])
            if not math.isclose(float(values @ info["coefficients"]), row["forecast_w"], abs_tol=1e-8):
                raise AssertionError("Frozen forecast does not match compact lag values")
            if row["power_w"] is not None:
                loss = min(1, abs(row["power_w"] - row["forecast_w"]) / info["q95_w"])
                if row["loss"] != loss:
                    raise AssertionError("Frozen loss does not match stored forecast")
        if int(row["reference"]):
            if block or row["loss"] is None or close > TEST_START:
                raise AssertionError("Reference escaped March or includes unavailable loss")
            references[address].append(row["loss"])
        groups[address, block].append(row)
    for address in ADDRESSES:
        ref_group = groups[address, 0]
        expected = [row["loss"] for row in ref_group if row["loss"] is not None][:HORIZON]
        if references[address] != expected or len(expected) != model_info[address]["reference_n"]:
            raise AssertionError(f"Incorrect fixed March support for {address}")
        for block in (1, 2, 3):
            first = TEST_START + (block - 1) * HORIZON * HOUR
            heldout = groups[address, block]
            if len(heldout) != HORIZON or any(
                row["start"] != first + (hour - 1) * HOUR or row["hour"] != hour
                for hour, row in enumerate(heldout, start=1)
            ):
                raise AssertionError("Unexpected test calendar")
    return groups, references


def replay(groups, references):
    outcomes, trace = {}, []
    for address in ADDRESSES:
        for block in (1, 2, 3):
            group = groups[address, block]
            live = [(row["hour"], row["close"].isoformat(), row["loss"]) for row in group if row["loss"] is not None]
            post = [item[2] for item in live if item[0] >= ONSET]
            moment = {}
            for scenario, increment in SCENARIOS.items():
                records = run_path(address, block, scenario, references[address], live)
                early = [row for row in records if row["hour"] < ONSET]
                stripped = [{key: value for key, value in row.items() if key != "scenario"} for row in early]
                if scenario == "original":
                    before_onset = stripped
                elif before_onset != stripped:
                    raise AssertionError("Stress changed the pre-onset prefix")
                trace.extend(records)
                moment[scenario] = {
                    "first": first_releases(records),
                    "flags": sum(row["raw_flag"] for row in records),
                    "increment": float(np.mean([min(1.0, loss + increment) - loss for loss in post])) if post else None,
                    "clipped_n": sum(loss + increment > 1 for loss in post),
                }
            outcomes[address, block] = {
                "valid_test_n": len(live),
                "post_onset_n": len(post),
                "scenarios": moment,
            }
    return outcomes, trace


def summarize(outcomes):
    results = {}
    for scenario in ("plus010", "plus030"):
        results[scenario] = {}
        for deadline in DEADLINES:
            end = ONSET + deadline - 1
            results[scenario][str(deadline)] = stats = {}
            for method in METHODS:
                pairs = [
                    (row["scenarios"]["original"]["first"].get(method), row["scenarios"][scenario]["first"].get(method))
                    for row in outcomes.values()
                ]
                base_delay, stress_delay = [], []
                new = lost = shared = base_early = stress_early = 0
                for base, stress in pairs:
                    before = base is not None and ONSET <= base <= end
                    after = stress is not None and ONSET <= stress <= end
                    new += after and not before
                    lost += before and not after
                    shared += before and after
                    base_early += base is not None and base < ONSET
                    stress_early += stress is not None and stress < ONSET
                    base_delay.append(base - ONSET + 1 if before else deadline + 1)
                    stress_delay.append(stress - ONSET + 1 if after else deadline + 1)
                if base_early != stress_early or len(pairs) != PATH_COUNT:
                    raise AssertionError("Unpaired early decisions or missing planned paths")
                stats[method] = {
                    "new": new,
                    "lost": lost,
                    "shared": shared,
                    "original_hit": shared + lost,
                    "stressed_hit": shared + new,
                    "early": base_early,
                    "maximum_new_given_original": PATH_COUNT - shared - lost - base_early,
                    "mean_penalized_original_h": math.fsum(base_delay) / PATH_COUNT,
                    "mean_penalized_stressed_h": math.fsum(stress_delay) / PATH_COUNT,
                    "criterion_met": new >= 24,
                }
    effects = {}
    for scenario in ("plus010", "plus030"):
        counts = [row["post_onset_n"] for row in outcomes.values()]
        items = [row["scenarios"][scenario] for row in outcomes.values()]
        increments = [item["increment"] for item in items if item["increment"] is not None]
        effects[scenario] = {
            "mean_across_paths": float(np.mean(increments)) if increments else None,
            "min_path": min(increments) if increments else None,
            "max_path": max(increments) if increments else None,
            "clipped_n": sum(item["clipped_n"] for item in items),
            "post_facts": sum(counts),
            "paths_with_post_facts": len(increments),
        }
    return results, effects


def field_check(groups, outcomes, events):
    matches = []
    field = {
        "hours_inside": 0,
        "facts_inside": 0,
        "hours_outside": 0,
        "facts_outside": 0,
        "first_releases": {method: {"inside": 0, "outside": 0} for method in METHODS},
    }
    loss_by_position = {"inside": [], "outside": []}
    for (address, block), outcome in outcomes.items():
        group = groups[address, block]
        start, end = group[0]["start"], group[-1]["close"]
        first = outcome["scenarios"]["original"]["first"]
        release = {method: group[hour - 1]["close"] for method, hour in first.items()}
        relevant = [
            (datetime.fromisoformat(event["start"]), datetime.fromisoformat(event["end"]), event)
            for event in events
            if event["address"] == address
        ]
        relevant = [(begin, stop, event) for begin, stop, event in relevant if begin < end and start < stop]
        for row in group:
            location = (
                "inside"
                if any(begin < row["close"] and row["start"] < stop for begin, stop, _ in relevant)
                else "outside"
            )
            field[f"hours_{location}"] += 1
            if row["loss"] is not None:
                field[f"facts_{location}"] += 1
                loss_by_position[location].append(row["loss"])
        for method, time in release.items():
            location = "inside" if any(begin <= time <= stop for begin, stop, _ in relevant) else "outside"
            field["first_releases"][method][location] += 1
        for begin, stop, event in relevant:
            active = [row for row in group if begin < row["close"] and row["start"] < stop]
            facts = [row for row in active if row["loss"] is not None]
            opportunities = [row["close"] for row in group if row["loss"] is not None and begin <= row["close"] <= stop]
            matching = {
                method: {
                    "close": time.isoformat(),
                    "elapsed_h": (time - begin) / HOUR,
                    "observations": sum(close <= time for close in opportunities),
                }
                for method, time in release.items()
                if begin <= time <= stop
            }
            matches.append(
                {
                    "address": address,
                    "block": block,
                    "begin": event["start"],
                    "end": event["end"],
                    "codes": event["codes"],
                    "source_records": int(event["records"]),
                    "source_rows": event["source_rows"],
                    "left_censored": begin < start,
                    "right_censored": stop > end,
                    "hours": len(active),
                    "facts": len(facts),
                    "eligible_closes": len(opportunities),
                    "eligible_closes_to_24h": sum((clock - begin) / HOUR <= 24 for clock in opportunities),
                    "eligible_closes_to_192h": sum((clock - begin) / HOUR <= 192 for clock in opportunities),
                    "mean_loss": math.fsum(row["loss"] for row in facts) / len(facts) if facts else None,
                    "hits": matching,
                }
            )
    for key, values in loss_by_position.items():
        field[f"mean_loss_{key}"] = math.fsum(values) / len(values) if values else None
    unique = defaultdict(list)
    for case in matches:
        unique[case["address"], case["begin"]].append(case)
    field["event_block_pairs"] = len(matches)
    field["unique_events"] = len(unique)
    field["unique_events_observed"] = sum(any(case["facts"] for case in cases) for cases in unique.values())
    field["unique_events_eligible"] = sum(any(case["eligible_closes"] for case in cases) for cases in unique.values())
    field["unique_events_eligible_24h"] = sum(
        any(case["eligible_closes_to_24h"] for case in cases) for cases in unique.values()
    )
    field["unique_events_eligible_192h"] = sum(
        any(case["eligible_closes_to_192h"] for case in cases) for cases in unique.values()
    )
    field["by_method"] = {}
    for method in METHODS:
        first_delays = [
            min(
                (case["hits"][method] for case in cases if method in case["hits"]),
                key=lambda item: item["elapsed_h"],
                default=None,
            )
            for cases in unique.values()
        ]
        first_delays = [hit for hit in first_delays if hit is not None]
        field["by_method"][method] = {
            "by24": sum(hit["elapsed_h"] <= 24 for hit in first_delays),
            "by192": sum(hit["elapsed_h"] <= 192 for hit in first_delays),
            "during": len(first_delays),
            "median_delay_h": float(np.median([hit["elapsed_h"] for hit in first_delays])) if first_delays else None,
            "median_observations": float(np.median([hit["observations"] for hit in first_delays]))
            if first_delays
            else None,
        }
    return field, matches


def check_event_provenance(events, selected):
    direct = [(row["address"], row["row"]) for row in selected if row["disposition"] in ("reset", "duration")]
    merged = [(event["address"], row) for event in events for row in event["source_rows"].split("|")]
    if sorted(direct) != sorted(merged) or len(set(merged)) != len(merged):
        raise AssertionError("Missing or repeated workbook row in merged event ledger")


def calculate(hour_data, model_data, event_data=None, workbook=None, log_metadata=None, event_audit_data=None):
    models = json.loads(model_data)
    groups, references = prepare(csv_rows(hour_data), models)
    outcomes, steps = replay(groups, references)
    sensitivity, effects = summarize(outcomes)
    if event_data is None:
        events, log_metadata, selected_rows = extract_events(workbook)
        event_data = csv_bytes(events, EVENT_COLUMNS)
        event_audit_data = csv_bytes(selected_rows, LOG_AUDIT_COLUMNS)
    events = csv_rows(event_data)
    check_event_provenance(events, csv_rows(event_audit_data))
    field, episodes = field_check(groups, outcomes, events)
    summary = {
        "paths": PATH_COUNT,
        "k": len(ADDRESSES),
        "q": Q,
        "onset": ONSET,
        "test_start": TEST_START.isoformat(),
        "test_end_exclusive": TEST_END.isoformat(),
        "source_md5": SOURCE_MD5,
        "source_sha256": SOURCE_SHA256,
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "river": river.__version__,
            "matplotlib": matplotlib.__version__,
            "lxml": ".".join(map(str, etree.LXML_VERSION[:3])),
        },
        "models": models,
        "actual_hours": sum(row["valid_test_n"] for row in outcomes.values()),
        "original_flags": sum(row["scenarios"]["original"]["flags"] for row in outcomes.values()),
        "log_metadata": log_metadata,
        "field": field,
        "sensitivity": sensitivity,
        "effective_increment": effects,
    }
    items = [{"address": address, "block": block, **outcome} for (address, block), outcome in outcomes.items()]
    from report_outputs import draw, report

    return {
        "results/hours.csv.gz": hour_data,
        "results/models.json": model_data,
        "results/events.csv.gz": event_data,
        "results/technical_log.csv.gz": event_audit_data,
        "results/event_parse.json": json_bytes(log_metadata),
        "results/trace.csv.gz": csv_bytes(steps),
        "results/paths.json": json_bytes(items),
        "results/episodes.json": json_bytes(episodes),
        "results/summary.json": json_bytes(summary),
        "report/REPORT.md": report(summary).encode(),
        "report/sensitivity.png": draw(summary),
    }


def source_projection(workbook):
    verify_source(workbook)
    hours, profiles = extract_hours(workbook)
    return csv_bytes(hours, HOUR_COLUMNS), json_bytes(profiles)


def input_hashes():
    paths = [ROOT / name for name in ("source.py", "reproduce.py", "report_outputs.py")]
    paths += [ROOT.parents[1] / "fleetcal" / "risk.py"]
    hashes = {path.name: hash_bytes(path.read_bytes()) for path in paths}
    protocol = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## Итог", 1)[0].rstrip()
    hashes["protocol"] = hash_bytes(protocol.encode())
    return hashes


def publish(outputs):
    manifest = {
        "status": "complete",
        "source_sha256": SOURCE_SHA256,
        "inputs": input_hashes(),
        "outputs": {name: hash_bytes(data) for name, data in outputs.items()},
    }
    for filename, data in {**outputs, "results/status.json": json_bytes(manifest)}.items():
        path = ROOT / filename
        path.parent.mkdir(exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(data)
        temporary.replace(path)


def verify(workbook=None):
    status = json.loads((ROOT / "results/status.json").read_bytes())
    if status["inputs"] != input_hashes() or status["source_sha256"] != SOURCE_SHA256:
        raise ValueError("Pinned experiment inputs changed")
    outputs = status["outputs"]
    for name, digest in outputs.items():
        if hash_bytes((ROOT / name).read_bytes()) != digest:
            raise ValueError(f"Saved output checksum mismatch: {name}")
    hours = (ROOT / "results/hours.csv.gz").read_bytes()
    models = (ROOT / "results/models.json").read_bytes()
    events = (ROOT / "results/events.csv.gz").read_bytes()
    audit = (ROOT / "results/technical_log.csv.gz").read_bytes()
    if workbook is not None:
        projected = source_projection(workbook)
        if (hours, models) != projected:
            raise ValueError("Workbook no longer reproduces the saved forecast projection")
        replayed = calculate(*projected, workbook=workbook)
    else:
        metadata = json.loads((ROOT / "results/event_parse.json").read_bytes())
        replayed = calculate(hours, models, event_data=events, log_metadata=metadata, event_audit_data=audit)
    if {name: hash_bytes(data) for name, data in replayed.items()} != outputs:
        raise ValueError("Independent replay did not reproduce the saved output bytes")
    print(f"Verified {len(outputs)} output SHA-256 hashes ({'XLSX' if workbook else 'compact slices only'})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--from-xlsx", action="store_true")
    parser.add_argument("--xlsx", type=Path, default=WORKBOOK)
    config = parser.parse_args()
    if config.from_xlsx and not config.verify:
        parser.error("--from-xlsx applies to --verify")
    if config.smoke:
        print(json_bytes(pilot(config.xlsx)).decode())
    elif config.verify:
        verify(config.xlsx if config.from_xlsx else None)
    else:
        publish(calculate(*source_projection(config.xlsx), workbook=config.xlsx))
        print("E205 saved")


if __name__ == "__main__":
    main()
