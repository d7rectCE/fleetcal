"""E235. With --verify, replay all cells and reports without writing files."""

import argparse
import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numba
import numpy as np
import river
import scipy
from delayed import BAND, CODE, HERE, RECORD, compute, decisions, e, stop_check
from measures import ALPHA, metrics, verdicts
from publication import render
from river import drift, stats

RAW = HERE / "results"
REPORT = HERE / "report"
PROTOCOL = "527f5647d6136daedf06bbeb55e094b8e3e3da10d311b20950b905a60fce8911"
ENGINE = "5d0ca6ab272b46b9536d4c846ac97ce254fa59fbd279337f306fe461e8b27de3"
REFERENCE = "514bb50bd0ef324be72fc85b2d91951284f2eccc4107ac5a2b7363882d5144a2"
PILOT = [(s, law, 2) for s in (23501, 23502) for law in range(3)]
MAIN = [(s, law, 40_000) for s in (23511, 23512) for law in range(3)]
WORKERS = 3  # and the coordinator process
LIMIT = 1_400_000_000


def clock():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def inputs():
    e.check(e.digest(RAW / "protocol.md") == PROTOCOL, "protocol snapshot")
    source = HERE.parent / "E234-flag-ceiling/engine.py"
    exact = CODE / "tools/markov_followup.py"
    e.check(Path(e.__file__).resolve() == source and e.digest(source) == ENGINE, "unfrozen generator")
    e.check(e.digest(exact) == REFERENCE, "unfrozen rank")
    versions = (platform.python_version(), np.__version__, scipy.__version__, river.__version__, numba.__version__)
    e.check(versions == ("3.12.10", "2.3.5", "1.18.1", "0.26.1", "0.68.1"), "software version")
    files = [source, exact, RAW / "protocol.md", CODE / "tests/test_markov_followup.py"]
    files += [HERE / f for f in ("delayed.py", "measures.py", "publication.py", "reproduce.py", "test_delayed.py")]
    files += [CODE / "tools" / f"markov_{s}.py" for s in ("charts", "fiber", "oracle", "selected")]
    files += [CODE / "fleetcal/native.py"]
    files += [
        Path(sys.modules[cl.__module__].__file__)
        for cl in (drift.ADWIN, drift.binary.DDM, drift.PageHinkley, stats.Mean)
    ]
    files += sorted(Path(river.__file__).parent.glob("_river_rust*.pyd"))
    return {
        "versions": dict(zip(("python", "numpy", "scipy", "river", "numba"), versions, strict=True)),
        "sha256": {p.relative_to(CODE).as_posix(): e.digest(p) for p in files},
    }


def filename(seed, law, n):
    return ("pilot" if n == 2 else "main") + f"-{seed}-{e.LAWS[law]}.npz"


def one_cell(args, stored=None):
    """Fixed cells. An existing checkpoint is usable only after complete replay."""
    stop_check()
    started = perf_counter()
    name = filename(*args)
    path = RAW / name
    if stored is not None:
        e.check(
            stored["file"] == name and stored["bytes"] == path.stat().st_size and e.digest(path) == stored["sha256"],
            "cell hash " + name,
        )
    data, info, times = compute(*args)
    if stored is not None:
        e.check(info == stored["info"], "cell diagnostics " + name)
        with np.load(path, allow_pickle=False) as same:
            e.check(set(same.files) == set(data), "npz inventory")
            for key, arr in data.items():
                previous = same[key]
                e.check(arr.dtype == previous.dtype and np.array_equal(arr, previous), f"cell mismatch {name} {key}")
        return stored
    stop_check()
    with path.open("xb") as f:
        np.savez(f, **data)
    return {
        "file": name,
        "bytes": path.stat().st_size,
        "sha256": e.digest(path),
        "info": info,
        "work_seconds": times,
        "elapsed_seconds": perf_counter() - started,
    }


def warmup():
    # Include deterministic edge cases before measuring the small pilot.
    x = np.array([[0, 1] * 720, [0] * 1440, [1] * 1440, [0] * 1320 + [1] * 120], np.uint8)
    e._generate(np.zeros((1, 1440), np.int64), 0)
    off, t = e.histories(x)
    e.check_reference(x, off, t, len(x))
    decisions(x, off, t, 1)


def forecast(cells):
    # Warm timings, no credit for sharing keys across rows, two batches of
    # three parallel cells. Include allowance for recompilation, audit and I/O.
    slow = max(r["work_seconds"]["generation_flags"] + r["work_seconds"]["grouped"] for r in cells)
    projected = 120 + 2 * 2 * 20_000 * slow + sum(r["work_seconds"]["audit"] for r in cells)
    # Minimum spacings after own resets 32,31,30,3,5. Before t<=624 only
    # those flags can issue. Include CSR/packed paths, per-path fields, headers,
    # code, pilot, diagnostics and reports. Unit of the cap is decimal bytes.
    spacings = (32, 31, 30, 3, 5)
    flags = sum(720 // step for step in spacings)
    eligible = sum(624 // step for step in spacings)
    upper = 30_000_000 + 240_000 * (180 + 20 + 20 + 3 * flags + RECORD.itemsize * eligible)
    return {"slowest_two_paths_seconds": slow, "projected_seconds": projected, "max_bytes_with_reserve": upper}


def gate(replay):
    target = RAW / "pilot.json"
    if not target.exists():
        e.check(not replay, "pilot not found")
        source = inputs()
        began = clock()
        start = perf_counter()
        warmup()
        cells = []
        for args in PILOT:
            cell = one_cell(args)
            cells.append(cell)
            print(cell["file"], cell["info"]["audit"], flush=True)
        e.check(source == inputs(), "inputs changed during pilot")
        result = {
            "start": began,
            "end": clock(),
            "seconds": perf_counter() - start,
            "inputs": source,
            "cells": cells,
            "forecast": forecast(cells),
        }
        dump(target, result)
    data = read(target)
    e.check(data["inputs"] == inputs(), "pilot inputs")
    for args, cell in zip(PILOT, data["cells"], strict=True):
        e.check(cell["file"] == filename(*args) and e.digest(RAW / cell["file"]) == cell["sha256"], "pilot hash")
        if replay:
            one_cell(args, cell)
        info = cell["info"]
        e.check(info["audit"]["comparisons"] == sum(m["closed"] for m in info["looks"]), "pilot coverage")
        e.check(info["audit"]["unavailable"] + info["audit"]["comparisons"] == 3 * info["flags"], "pilot missing")
    costs = forecast(data["cells"])
    e.check(costs == data["forecast"], "pilot forecast")
    print("pilot", json.dumps(costs), flush=True)
    e.check(costs["projected_seconds"] <= 5400 and costs["max_bytes_with_reserve"] < LIMIT, "optimize before main")
    return data


def main_cell(args, stored=None):
    return one_cell(args, stored)


def run_main(stored=None):
    checked = {}
    stop_check()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        jobs = {}
        for i, args in enumerate(MAIN):
            expected = None if stored is None else stored[i]
            jobs[pool.submit(main_cell, args, expected)] = args
        for job in as_completed(jobs):
            row = job.result()
            checked[jobs[job]] = row
            print("verified" if stored else "saved", row["file"], flush=True)
            stop_check()
    return [checked[args] for args in MAIN]


def summarize(manifest, pilot):
    cells = []
    for row in manifest["cells"]:
        stop_check()
        info = row["info"]
        with np.load(RAW / row["file"], allow_pickle=False) as loaded:
            data = dict(loaded)
        policies = metrics(data, info["law"])
        e.check(sum(a["releases"] for a in policies.values()) == info["releases"], "release count")
        for look in info["looks"]:
            e.check(
                sum(a["full_period"]["windows"][str(look["h"])] for a in policies.values()) == look["closed"],
                "closed windows",
            )
        cells.append({"seed": info["seed"], "law": info["law"], "n": info["n"], "policies": policies})
    checks = {}
    for phase, entries in (("pilot", pilot["cells"]), ("main", manifest["cells"])):
        details = [r["info"] for r in entries]
        checks[phase] = {
            "paths": sum(c["n"] for c in details),
            "flags": sum(c["flags"] for c in details),
            "direct_paths": sum(c["reference_rows"] for c in details),
            "closed": sum(l["closed"] for c in details for l in c["looks"]),
            "groups": sum(l["groups"] for c in details for l in c["looks"]),
            "boundary": sum(l["exact_fallback"] for c in details for l in c["looks"]),
            "exact": sum(c["audit"]["comparisons"] for c in details),
            "missing_checked": sum(c["audit"]["unavailable"] for c in details),
            "max_relative_error": max(c["audit"]["max_relative_error"] for c in details),
        }
    return {
        "experiment": "E235",
        "protocol_sha256": PROTOCOL,
        "intervals": 40,
        "one_tail": ALPHA,
        "band": BAND,
        "seed_order": [23511, 23512],
        "source_order": list(e.DETECTORS),
        "checks": checks,
        "pilot_seconds": pilot["seconds"],
        "forecast": pilot["forecast"],
        "main_seconds": manifest["seconds"],
        "main_npz_bytes": sum(row["bytes"] for row in manifest["cells"]),
        "verdicts": verdicts(cells),
        "cells": cells,
    }


def output_hashes():
    return {
        p.relative_to(HERE).as_posix(): e.digest(p)
        for p in (RAW / "manifest.json", REPORT / "summary.json", REPORT / "REPORT.md")
    }


def execute(only_pilot=False):
    stop_check()
    card = HERE / "README.md"
    e.check(e.digest(card) == PROTOCOL, "original protocol required for computation")
    RAW.mkdir(exist_ok=True)
    archive = RAW / "protocol.md"
    if not archive.exists():
        with archive.open("xb") as out:
            out.write(card.read_bytes())
    pilot = gate(False)
    if only_pilot:
        return
    e.check(not any(RAW.glob("main-*.npz")), "refusing to overwrite main results")
    source = inputs()
    ph = e.digest(RAW / "pilot.json")
    began = clock()
    start = perf_counter()
    cells = run_main()
    manifest = {
        "start": began,
        "end": clock(),
        "seconds": perf_counter() - start,
        "inputs": source,
        "pilot_sha256": ph,
        "workers": WORKERS,
        "cells": cells,
    }
    e.check(source == inputs() and e.digest(card) == PROTOCOL and ph == e.digest(RAW / "pilot.json"), "input changed")
    dump(RAW / "manifest.json", manifest)
    summary = summarize(manifest, pilot)
    REPORT.mkdir(exist_ok=True)
    dump(REPORT / "summary.json", summary)
    with (REPORT / "REPORT.md").open("x", encoding="utf-8", newline="\n") as out:
        out.write(render(summary))
    dump(REPORT / "sha256.json", output_hashes())
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    e.check(size <= LIMIT, "byte limit")
    print(
        json.dumps(
            {
                "seconds": manifest["seconds"],
                "total_bytes": size,
                "checks": summary["checks"],
                "verdicts": summary["verdicts"],
            },
            indent=2,
        )
    )


def verify():
    e.check(read(REPORT / "sha256.json") == output_hashes(), "output hashes")
    manifest = read(RAW / "manifest.json")
    e.check(manifest["inputs"] == inputs() and manifest["pilot_sha256"] == e.digest(RAW / "pilot.json"), "inputs")
    pilot = gate(True)
    e.check(len(manifest["cells"]) == 6 and run_main(manifest["cells"]) == manifest["cells"], "main replay")
    summary = summarize(manifest, pilot)
    e.check(summary == read(REPORT / "summary.json"), "summary mismatch")
    e.check(render(summary) == (REPORT / "REPORT.md").read_text(encoding="utf-8"), "report mismatch")
    print("E235 verified. No files written.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--pilot-only", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    if args.verify or (REPORT / "sha256.json").exists():
        verify()
    else:
        execute(args.pilot_only)
