"""E237 pilot, level certificate and simultaneous local upper bounds. --verify is read only."""

import argparse
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from time import perf_counter

import numba
import numpy as np
import scipy
from limit_report import render
from limit_stats import decision, summarize_seed
from local_ceiling import COSTS, LAWS, compute, draw
from plan_level import CODE, E236, HERE, NIGHT, check, solve_level, stop
from tiny_tree import audit

RAW = HERE / "results"
REPORT = HERE / "report"
PILOT = (23701, 23702)
MAIN = (23711, 23712)
N = 100_000
PROTOCOL = "07f65278753011b51f9b3b2fbfe775b7b0bcb0ff5e9920174a2dbb8c1e8df063"
LIMIT = 300_000_000


def clock():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, item):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(item, out, ensure_ascii=False, allow_nan=False, indent=2)
        out.write("\n")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inputs():
    check(digest(RAW / "protocol.md") == PROTOCOL, "wrong protocol snapshot")
    old = NIGHT / "terminal.json"
    check(digest(old) == "e82c6dfe1842e0b274bd9da87b0706427cc692ca03dca5576ad84fbf0ac7689e", "step 07 hash")
    e236 = E236 / "report/summary.json"
    check(digest(e236) == "09be8eff6f394f1953eb40dd8077f26b7ce89e8521a68072ee79d3cf390f2d82", "E236 summary")
    check(
        digest(E236 / "results/protocol.md") == "3b3cad510d83ee34be7d37131aa802f3a20620bbd4435b368a5fdc4c6987395f",
        "E236 protocol",
    )
    names = ("plan_level", "local_ceiling", "tiny_tree", "limit_stats", "limit_report", "reproduce", "test_limits")
    files = [RAW / "protocol.md", old, e236, E236 / "results/protocol.md", *(HERE / f"{s}.py" for s in names)]
    for name in ("terminal", "terminal_bounds", "oracle", "followup"):
        path = f"tools/markov_{name}.py"
        check(digest(CODE / path) == read(old)["payload"]["inputs"]["sha256"][path], "step 07 dependencies")
        files.append(CODE / path)
    versions = [platform.python_version(), np.__version__, scipy.__version__, numba.__version__]
    check(versions == ["3.12.10", "2.3.5", "1.18.1", "0.68.1"], "software versions")
    return {
        "versions": dict(zip(("python", "numpy", "scipy", "numba"), versions, strict=True)),
        "sha256": {p.relative_to(CODE).as_posix(): digest(p) for p in files},
    }


def signatures(data):
    return {
        key: {
            "shape": list(a.shape),
            "dtype": a.dtype.str,
            "sha256": hashlib.sha256(np.ascontiguousarray(a)).hexdigest(),
        }
        for key, a in data.items()
    }


def load_cell(row):
    path = RAW / row["file"]
    check(path.stat().st_size == row["bytes"] and digest(path) == row["sha256"], "npz signature")
    with np.load(path, allow_pickle=False) as archive:
        data = dict(archive)
    check(signatures(data) == row["arrays"], "component signatures")
    return data


def filename(seed):
    return ("pilot" if seed in PILOT else "main") + f"-{seed}.npz"


def cell(seed, stored=None):
    stop()
    n = 2 if seed in PILOT else N
    start = perf_counter()
    data, info, core = compute(seed, n)
    path = RAW / filename(seed)
    if stored is not None:
        check(stored["file"] == path.name and stored["info"] == info, "replay metadata")
        previous = load_cell(stored)
        check(signatures(data) == stored["arrays"], "regenerated hashes")
        for key in data:
            check(np.array_equal(data[key], previous[key]), "replay " + key)
        return stored
    stop()
    with path.open("xb") as f:
        np.savez(f, **data)
    return {
        "file": path.name,
        "info": info,
        "bytes": path.stat().st_size,
        "sha256": digest(path),
        "arrays": signatures(data),
        "core_seconds": core,
        "seconds": perf_counter() - start,
    }


def forecast(cells):
    # Allow 180 seconds for part I and compilation, 120 seconds for
    # streams, hashing and validation. Two independent concurrent batches,
    # 50,000 pairs each, 3x measured kernel time.
    cost = 300 + 3 * (N // 2) * max(row["core_seconds"] for row in cells)
    size = 5_000_000 + 2 * N * (180 + 2 + 3 * 16 * 2 * 8)
    return {"seconds": cost, "bytes": size}


def gate(replay):
    target = RAW / "pilot.json"
    if not target.exists():
        check(not replay, "missing pilot")
        begin = clock()
        start = perf_counter()
        source = inputs()
        tiny = audit()
        draw(np.zeros((1, 1440), np.int64), np.ones(1, np.int64))
        cells = []
        for seed in PILOT:
            row = cell(seed)
            print("pilot", seed, row["info"]["checks"][0]["max_absolute_Z_error"], flush=True)
            cells.append(row)
        check(source == inputs(), "input changed during pilot")
        payload = {
            "start": begin,
            "end": clock(),
            "inputs": source,
            "tiny": tiny,
            "cells": cells,
            "forecast": forecast(cells),
            "seconds": perf_counter() - start,
        }
        dump(target, payload)
    obj = read(target)
    check(obj["inputs"] == inputs() and obj["forecast"] == forecast(obj["cells"]), "pilot gate")
    if replay:
        check(audit() == obj["tiny"], "small exact audit")
    for seed, row in zip(PILOT, obj["cells"], strict=True):
        check(row["file"] == filename(seed) and row["info"]["n"] == 2, "pilot ordering")
        check(len(row["info"]["checks"]) == 2 and all(r["ticks"] == 720 for r in row["info"]["checks"]), "coverage")
        if replay:
            cell(seed, row)
        else:
            load_cell(row)
    print("gate", obj["forecast"], flush=True)
    check(obj["forecast"]["seconds"] <= 5400 and obj["forecast"]["bytes"] < LIMIT, "optimize before main")
    return obj


def main_cells(existing=None):
    stop()
    results = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {pool.submit(cell, seed, None if existing is None else existing[j]): seed for j, seed in enumerate(MAIN)}
        for job in as_completed(jobs):
            row = job.result()
            results[jobs[job]] = row
            print("verified" if existing else "saved", row["file"], flush=True)
            stop()
    return [results[seed] for seed in MAIN]


def summarize(pilot, manifest):
    cells = manifest["cells"]
    rows = [summarize_seed(load_cell(c)["z"], c["info"]["seed"]) for c in cells]
    all_checks = [r for c in pilot["cells"] + cells for r in c["info"]["checks"]]
    return {
        "experiment": "E237",
        "protocol_sha256": PROTOCOL,
        "tiny": pilot["tiny"],
        "pilot_seconds": pilot["seconds"],
        "forecast_seconds": pilot["forecast"]["seconds"],
        "level_seconds": manifest["level_seconds"],
        "main_seconds": manifest["main_seconds"],
        "max_z_error": max(r["max_absolute_Z_error"] for r in all_checks),
        "max_relative_mass_error": max(r["max_relative_mass_error"] for r in all_checks),
        "plan": read(RAW / "level.json"),
        "local": {
            "seeds": rows,
            "decision": decision(rows),
            "bounds": 192,
            "null_order": list(LAWS),
            "costs": list(COSTS),
            "start_count": 529,
            "H": 720,
            "window": 192,
            "quota": "1/2000",
            "A": ["3/50", "33/50"],
            "B": ["3/40", "7/10"],
            "R3": ["2/25", "7/10"],
            "Q": ["9/50", "39/50"],
        },
    }


def outputs():
    return {
        p.relative_to(HERE).as_posix(): digest(p)
        for p in (RAW / "manifest.json", REPORT / "REPORT.md", REPORT / "summary.json")
    }


def execute(only):
    stop()
    card = HERE / "README.md"
    check(digest(card) == PROTOCOL, "original E237 protocol required for new computation")
    RAW.mkdir(exist_ok=True)
    if not (RAW / "protocol.md").exists():
        with (RAW / "protocol.md").open("xb") as out:
            out.write(card.read_bytes())
    pilot = gate(False)
    if only:
        return
    check(not any(RAW.glob("main-*.npz")), "refusing to overwrite saved main results")
    source = inputs()
    ph = digest(RAW / "pilot.json")
    begin = clock()
    start = perf_counter()
    if not (RAW / "level.json").exists():
        dump(RAW / "level.json", solve_level())
    else:
        check(read(RAW / "level.json") == solve_level(), "level checkpoint")
    level_time = perf_counter() - start
    print("plan", {k: r["fleet"] for k, r in read(RAW / "level.json")["rows"].items()}, flush=True)
    start = perf_counter()
    rows = main_cells()
    wall = perf_counter() - start
    check(source == inputs() and digest(card) == PROTOCOL and digest(RAW / "pilot.json") == ph, "inputs changed")
    manifest = {
        "start": begin,
        "end": clock(),
        "inputs": source,
        "pilot_sha256": ph,
        "level_sha256": digest(RAW / "level.json"),
        "cells": rows,
        "max_workers": 2,
        "level_seconds": level_time,
        "main_seconds": wall,
    }
    dump(RAW / "manifest.json", manifest)
    summary = summarize(pilot, manifest)
    REPORT.mkdir(exist_ok=True)
    dump(REPORT / "summary.json", summary)
    with (REPORT / "REPORT.md").open("x", encoding="utf-8", newline="\n") as out:
        out.write(render(summary))
    dump(REPORT / "sha256.json", outputs())
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    check(size < LIMIT, "size limit")
    print(
        json.dumps(
            {
                "bytes": size,
                "level_seconds": level_time,
                "main_seconds": wall,
                "local": summary["local"]["decision"],
                "best": [r["best"] for r in summary["local"]["seeds"]],
            },
            indent=2,
        )
    )


def verify():
    stop()
    check(read(REPORT / "sha256.json") == outputs(), "output digests")
    manifest = read(RAW / "manifest.json")
    check(
        manifest["inputs"] == inputs()
        and digest(RAW / "level.json") == manifest["level_sha256"]
        and digest(RAW / "pilot.json") == manifest["pilot_sha256"],
        "main inputs",
    )
    pilot = gate(True)
    check(read(RAW / "level.json") == solve_level(), "new plan bounds")
    print("verified integer level enclosures", flush=True)
    check(main_cells(manifest["cells"]) == manifest["cells"], "seed cells")
    summary = summarize(pilot, manifest)
    check(summary == read(REPORT / "summary.json"), "summary mismatch")
    check(render(summary) == (REPORT / "REPORT.md").read_text(encoding="utf-8"), "report mismatch")
    print("E237 verified. No files written.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--pilot-only", action="store_true")
    args = cli.parse_args()
    if args.verify or (REPORT / "sha256.json").exists():
        verify()
    else:
        execute(args.pilot_only)
