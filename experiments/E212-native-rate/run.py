"""Collect paired record paths for the registered River fixed-period benchmark."""

import argparse
import hashlib
import json
import os
import platform
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from fleetcal.native import _flag_events

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
HORIZON = 720
ONSET = 241
METHODS = ("adwin", "ddm", "ph", "mean32")
COHORTS = ("bank", "null", "step25", "step45", "ramp45")
FULL_COUNTS = (20_000, 40_000, 4000, 4000, 4000)
PILOT_COUNTS = (2000, 250, 250, 250)
PART_SIZE = 2000
NUMERICAL_MEMBERS = ("offsets.npy", "ticks.npy", "scores.npy", "counts.npy", "maxima.npy")


def probabilities(cohort):
    p = np.full(HORIZON, 0.15)
    if cohort == "step25":
        p[ONSET - 1 :] = 0.25
    elif cohort == "step45":
        p[ONSET - 1 :] = 0.45
    elif cohort == "ramp45":
        p[ONSET - 1 : 480] = np.linspace(0.15, 0.45, 241)[1:]
        p[480:] = 0.45
    return p


def generate(seed, cohort, part, n):
    rng = np.random.default_rng(np.random.SeedSequence([seed, COHORTS.index(cohort), part]))
    return rng.random((n, HORIZON)) < probabilities(cohort)


def mean_events(paths):
    cumulative = np.cumsum(np.pad(paths, ((0, 0), (1, 0))), axis=1, dtype=np.int16)
    sums = cumulative[:, 32:] - cumulative[:, :-32]
    running = np.maximum.accumulate(sums, axis=1)
    records = np.diff(running, axis=1, prepend=-1) > 0
    for row, marked in zip(sums, records, strict=True):
        indices = np.flatnonzero(marked)
        yield (indices + 32, row[indices] / 32), HORIZON - 31


def river_events(paths, method):
    for path in paths.tolist():
        highest = -np.inf
        ticks = []
        scores = []
        count = 0
        for tick, score in _flag_events(path, method):
            count += 1
            if score > highest:
                ticks.append(tick)
                scores.append(score)
                highest = score
        yield (ticks, scores), count


def collect(task):
    seed, cohort, method, part, n = task
    paths = generate(seed, cohort, part, n)
    bit_hash = hashlib.sha256(paths.tobytes()).hexdigest()
    start = time.process_time()
    iterator = mean_events(paths) if method == "mean32" else river_events(paths, method)
    offsets = [0]
    ticks = []
    scores = []
    counts = []
    maxima = []
    for (record_ticks, record_scores), count in iterator:
        ticks.extend(record_ticks)
        scores.extend(record_scores)
        offsets.append(len(ticks))
        counts.append(count)
        maxima.append(record_scores[-1] if len(record_scores) else -np.inf)
    elapsed = time.process_time() - start
    return (
        {
            "offsets": np.asarray(offsets, dtype=np.int32),
            "ticks": np.asarray(ticks, dtype=np.int16),
            "scores": np.asarray(scores, dtype=np.float64),
            "counts": np.asarray(counts, dtype=np.int16),
            "maxima": np.asarray(maxima, dtype=np.float64),
            "cpu_seconds": np.asarray(elapsed),
        },
        bit_hash,
    )


def combine(parts):
    data = {field: np.concatenate([part[field] for part in parts]) for field in ("ticks", "scores", "counts", "maxima")}
    lengths = np.concatenate([np.diff(part["offsets"]) for part in parts])
    data["offsets"] = np.concatenate(([0], np.cumsum(lengths)))
    data["cpu_seconds"] = sum(float(part["cpu_seconds"]) for part in parts)
    return data


def source_hashes():
    hashes = {}
    for path in (Path(__file__), CODE / "fleetcal" / "native.py", HERE / "README.md"):
        data = path.read_bytes()
        if path.name == "README.md":
            data = data.partition("## Итог".encode())[0]
        hashes[str(path.relative_to(CODE)).replace("\\", "/")] = hashlib.sha256(data).hexdigest()
    return hashes


def write_status(output, status):
    status["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    temporary = output / "status.tmp"
    temporary.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output / "status.json")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def checked_status(output, pilot, filename="status.json"):
    payload = (output / filename).read_bytes()
    status = json.loads(payload)
    seeds = (21200,) if pilot else (21201, 21202)
    sizes = dict(zip(COHORTS, PILOT_COUNTS, strict=False)) if pilot else dict(zip(COHORTS, FULL_COUNTS, strict=True))
    expected = {
        f"{seed}-{cohort}-{method}.npz": size for seed in seeds for cohort, size in sizes.items() for method in METHODS
    }
    if status["state"] != "complete" or status["pilot"] != pilot or expected.keys() != status["cells"].keys():
        raise ValueError(f"incomplete run: {output / filename}")
    for name, size in expected.items():
        entry = status["cells"][name]
        if entry["paths"] != size or entry["sha256"] != sha256((output / name).read_bytes()):
            raise ValueError(f"invalid path count or file hash: {output / name}")
    return status, payload


def numerical_hashes(path):
    with ZipFile(path) as arrays:
        if sorted(arrays.namelist()) != sorted((*NUMERICAL_MEMBERS, "cpu_seconds.npy")):
            raise ValueError(f"unexpected numerical payloads: {path}")
        return {member: sha256(arrays.read(member)) for member in NUMERICAL_MEMBERS}


def verify(output, pilot):
    current, _ = checked_status(output, pilot)
    if current["source_sha256"] != source_hashes():
        raise ValueError("recorded sources differ from the current revision")
    if "equivalent_replay" in current:
        evidence = current["equivalent_replay"]
        original, original_bytes = checked_status(output, pilot, "initial-status.json")
        if evidence["initial_status_sha256"] != sha256(original_bytes) or original["cells"] != current["cells"]:
            raise ValueError("the original bank or manifest has changed")
        live_payloads = {name: numerical_hashes(output / name) for name in current["cells"]}
        if evidence["numerical_sha256"] != live_payloads:
            raise ValueError("numerical payloads differ from the independently replayed hashes")
        print(f"Verified {len(live_payloads)} cells and {len(live_payloads) * len(NUMERICAL_MEMBERS)} array payloads")
    else:
        print(f"Verified {len(current['cells'])} cell file hashes and registered sources")


def adopt_equivalent(output, replay, pilot):
    if replay.resolve() == output.resolve():
        raise ValueError("verification requires a separate replay directory")
    original, original_bytes = checked_status(output, pilot)
    if "equivalent_replay" in original:
        raise ValueError("an equivalent replay is already recorded; use --verify")
    rerun, rerun_bytes = checked_status(replay, pilot)
    if rerun["source_sha256"] != source_hashes() or rerun["versions"] != original["versions"]:
        raise ValueError("rerun sources or versions do not match the verified revision and environment")
    protocol = "experiments/E212-native-rate/README.md"
    if rerun["source_sha256"][protocol] != original["source_sha256"][protocol]:
        raise ValueError("the protocol changed between runs")
    hashes = {}
    for name, entry in original["cells"].items():
        if rerun["cells"][name]["paired_input_sha256"] != entry["paired_input_sha256"]:
            raise ValueError(f"replayed generator inputs differ: {name}")
        hashes[name] = numerical_hashes(replay / name)
        if hashes[name] != numerical_hashes(output / name):
            raise ValueError(f"replayed numerical arrays differ: {name}")
    initial = output / "initial-status.json"
    if not initial.exists():
        with initial.open("xb") as archive:
            archive.write(original_bytes)
    elif initial.read_bytes() != original_bytes:
        raise ValueError("the archived manifest differs from the original")
    original["equivalent_replay"] = {
        "initial_status_sha256": sha256(original_bytes),
        "replay_status_sha256": sha256(rerun_bytes),
        "original_finished_at": original["updated_at"],
        "replay_started_at": rerun["started_at"],
        "replay_finished_at": rerun["updated_at"],
        "numerical_sha256": hashes,
    }
    original["source_sha256"] = rerun["source_sha256"]
    write_status(output, original)
    verify(output, pilot)


def run(output, pilot, workers):
    status_path = output / "status.json"
    if status_path.exists():
        raise FileExistsError(f"run already recorded in {status_path}; choose a fresh --output directory")
    output.mkdir(parents=True, exist_ok=True)
    seeds = (21200,) if pilot else (21201, 21202)
    counts = PILOT_COUNTS if pilot else FULL_COUNTS
    tasks = []
    part_counts = {}
    for seed in seeds:
        for cohort, count in zip(COHORTS[: len(counts)], counts, strict=True):
            for method in METHODS:
                key = (seed, cohort, method)
                part_counts[key] = (count + PART_SIZE - 1) // PART_SIZE
                for part in range(part_counts[key]):
                    tasks.append((*key, part, min(PART_SIZE, count - part * PART_SIZE)))
    status = {
        "state": "running",
        "pilot": pilot,
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "pid": os.getpid(),
        "platform": platform.platform(),
        "processor": os.environ.get("PROCESSOR_IDENTIFIER"),
        "python": platform.python_version(),
        "workers": workers,
        "versions": {name: version(name) for name in ("numpy", "scipy", "river", "matplotlib")},
        "source_sha256": source_hashes(),
        "cells_expected": len(part_counts),
        "cells": {},
    }
    write_status(output, status)
    pending = {}
    input_hashes = {}
    try:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(collect, task): task for task in tasks}
            for future in as_completed(futures):
                seed, cohort, method, part, _ = futures[future]
                data, bit_hash = future.result()
                if bit_hash != input_hashes.setdefault((seed, cohort, part), bit_hash):
                    raise ValueError(f"unpaired data: {seed}, {cohort}, {part}")
                key = (seed, cohort, method)
                pieces = pending.setdefault(key, {})
                pieces[part] = data
                if len(pieces) == part_counts[key]:
                    indexes = range(part_counts[key])
                    cell = combine([pieces[i] for i in indexes])
                    name = f"{seed}-{cohort}-{method}.npz"
                    np.savez_compressed(output / name, **cell)
                    status["cells"][name] = {
                        "paths": len(cell["counts"]),
                        "sha256": hashlib.sha256((output / name).read_bytes()).hexdigest(),
                        "paired_input_sha256": [input_hashes[seed, cohort, i] for i in indexes],
                    }
                    del pending[key]
                    write_status(output, status)
                    print(f"{len(status['cells'])}/{len(part_counts)} {name}", flush=True)
        if status["source_sha256"] != source_hashes():
            raise RuntimeError("a registered input changed during computation")
        status["state"] = "complete"
    except Exception as error:
        status["state"] = "failed"
        status["error"] = repr(error)
        raise
    finally:
        write_status(output, status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="verify the manifest and on-disk files without writing")
    mode.add_argument("--adopt-equivalent", type=Path, help="record a separately replayed, byte-identical result")
    args = parser.parse_args()
    output = args.output or HERE / "results" / ("pilot" if args.pilot else "")
    if args.verify:
        verify(output, args.pilot)
    elif args.adopt_equivalent:
        adopt_equivalent(output, args.adopt_equivalent, args.pilot)
    else:
        run(output, args.pilot, args.workers)


if __name__ == "__main__":
    main()
