"""E234 command. Run with --verify to audit existing evidence without writing files."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import perf_counter

import numpy as np
from analysis import summarize
from engine import HERE, LAWS, MAIN, N, cell, check, digest, verify_cell
from pilot import NIGHT, PROTOCOL, RAW, arrays, inputs, now, pilot, read, save_json, verify_pilot
from textreport import render

REPORT = HERE / "report"
LIMIT = 2_000_000_000
WORKERS = 3  # parent plus three computation processes
TASKS = [(seed, law) for seed in MAIN for law in range(len(LAWS))]


def stop_check():
    check(not (NIGHT / "STOP").exists() and not (HERE / "STOP").exists(), "STOP requested")


def main_inputs():
    return {
        "pilot": inputs(),
        "pilot_sha256": digest(RAW / "pilot.json"),
        "source_hashes": {f: digest(HERE / f) for f in ("reproduce.py", "analysis.py", "textreport.py")},
    }


def execute_cell(seed, law):
    stop_check()
    start = perf_counter()
    data, meta = cell(seed, law, N)
    fn = f"main-{seed}-{LAWS[law]}.npz"
    with (RAW / fn).open("xb") as f:
        np.savez(f, **data)
    meta.update(file=fn, bytes=(RAW / fn).stat().st_size, sha256=digest(RAW / fn), seconds=perf_counter() - start)
    return meta


def execute():
    check(digest(HERE / "README.md") == PROTOCOL, "original E234 protocol required")
    if not (RAW / "pilot.json").exists():
        pilot()
    gate = verify_pilot(full=False)
    check(gate["projected_seconds"] <= 5400, "forecast over 90 min, optimize before starting main")
    # Per-path worst case: ADWIN every 32, DDM >=31, PH >=30,
    # CUSUM >=3 and Zmax >=5 ticks between resets. Event fields are 4 bytes
    # plus two float64 LR logs under D. Allow 640 fixed bytes per row.
    projected_bytes = sum(p.stat().st_size for p in RAW.iterdir()) + len(MAIN) * N * (3 * 640 + 455 * (3 * 4 + 16))
    check(projected_bytes < 1_900_000_000, "file projection too high")
    print(
        f"pilot accepted, conservative projection {gate['projected_seconds']:.2f} s, {projected_bytes} bytes",
        flush=True,
    )
    stop_check()
    check(not any(RAW.glob("main-*.npz")), "refusing to overwrite saved cells")
    source = main_inputs()
    began = now()
    start = perf_counter()
    cells = []
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(execute_cell, *args) for args in TASKS]
        for future in as_completed(futures):
            meta = future.result()
            cells.append(meta)
            print(f"{meta['file']} saved and checked ({meta['seconds']:.2f} s)", flush=True)
            stop_check()
    elapsed = perf_counter() - start
    cells.sort(key=lambda c: (c["seed"], c["law"]))
    check(main_inputs() == source and digest(HERE / "README.md") == PROTOCOL, "inputs changed")
    size = sum(p.stat().st_size for p in RAW.iterdir())
    check(size < LIMIT, "output too large")
    result = {
        "start": began,
        "end": now(),
        "main_wall_seconds": elapsed,
        "artifact_bytes": size,
        "max_workers": WORKERS,
        "projected_bytes": projected_bytes,
        "inputs": source,
        "cells": cells,
    }
    save_json(RAW / "manifest.json", result)
    REPORT.mkdir(exist_ok=True)
    summary = summarize(result)
    save_json(REPORT / "summary.json", summary)
    with (REPORT / "REPORT.md").open("x", encoding="utf-8", newline="\n") as f:
        f.write(render(summary))
    paths = [RAW / "manifest.json", REPORT / "summary.json", REPORT / "REPORT.md"]
    save_json(REPORT / "sha256.json", {p.relative_to(HERE).as_posix(): digest(p) for p in paths})
    print(json.dumps({"main_seconds": elapsed, "verdicts": summary["verdicts"]}, indent=2))


def verify():
    hashes = read(REPORT / "sha256.json")
    check(set(hashes) == {"results/manifest.json", "report/summary.json", "report/REPORT.md"}, "output inventory")
    for p, h in hashes.items():
        check(digest(HERE / p) == h, "output changed " + p)
    manifest = read(RAW / "manifest.json")
    check(manifest["inputs"] == main_inputs(), "source hashes")
    check(digest(RAW / "protocol.md") == PROTOCOL, "protocol snapshot")
    gate = verify_pilot(full=True)
    check(gate["projected_seconds"] <= 5400, "forecast gate")
    print("pilot paths, all proposal tickets, flag histories, rational checks and ranks verified", flush=True)
    check([(m["seed"], LAWS.index(m["law"])) for m in manifest["cells"]] == TASKS, "main cell list")
    for meta in manifest["cells"]:
        fn = RAW / meta["file"]
        check(meta["n"] == N and digest(fn) == meta["sha256"] and fn.stat().st_size == meta["bytes"], "main artifact")
        data = arrays(fn)
        check(len(data["tick"]) == meta["events"], "event count")
        verify_cell(data, meta)
        print(f"verified {fn.name}", flush=True)
    rebuilt = summarize(manifest)
    check(read(REPORT / "summary.json") == json.loads(json.dumps(rebuilt, allow_nan=False)), "summary mismatch")
    check((REPORT / "REPORT.md").read_text(encoding="utf-8") == render(rebuilt), "report mismatch")
    print("E234 verification passed, no files written")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    if args.verify or (REPORT / "sha256.json").exists():
        verify()
    else:
        execute()
