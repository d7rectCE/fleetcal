"""E236. Pilot gate, primary run and complete read-only replay."""

import argparse
import hashlib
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
from river import drift, stats
from stream_audit import bank_trial, compute, peak_rss, warmup
from stream_core import BAND, CODE, FILTERS, HERE, LAWS, MODES, NIGHT, e, stop
from stream_report import format_report
from stream_stats import CERT, TAIL, cell_metrics, decide

RAW = HERE / "results"
REPORT = HERE / "report"
PROTOCOL = "3b3cad510d83ee34be7d37131aa802f3a20620bbd4435b368a5fdc4c6987395f"
PILOT = [(s, i, 2) for s in (23601, 23602) for i in range(6)]
MAIN = [(s, i, 40000) for s in (23611, 23612) for i in range(6)]
LIMIT = 700_000_000


def clock():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, allow_nan=False, indent=2)
        f.write("\n")


def inputs():
    e.check(e.digest(RAW / "protocol.md") == PROTOCOL, "original protocol snapshot")
    old = HERE.parent / "E234-flag-ceiling/engine.py"
    e.check(
        Path(e.__file__).resolve() == old
        and e.digest(old) == "5d0ca6ab272b46b9536d4c846ac97ce254fa59fbd279337f306fe461e8b27de3",
        "detector source",
    )
    versions = [platform.python_version(), np.__version__, scipy.__version__, river.__version__, numba.__version__]
    e.check(versions == ["3.12.10", "2.3.5", "1.18.1", "0.26.1", "0.68.1"], "software versions")
    cert = NIGHT / "terminal.json"
    e.check(e.digest(cert) == "e82c6dfe1842e0b274bd9da87b0706427cc692ca03dca5576ad84fbf0ac7689e", "step 07")
    e.check(tuple(map(float, read(cert)["payload"]["powers"][0]["rank"])) == CERT, "certificate constants")
    files = [old, cert, RAW / "protocol.md", NIGHT.parent / "stream-design.md"]
    files += [
        HERE / f"{s}.py"
        for s in ("stream_core", "stream_audit", "stream_stats", "stream_report", "reproduce", "test_stream_engine")
    ]
    files += [CODE / "fleetcal" / f"{s}.py" for s in ("native", "markov", "_markov_exact")]
    files += [
        CODE / "tools" / f"markov_{s}.py"
        for s in ("terminal", "terminal_bounds", "charts", "fiber", "oracle", "selected", "followup")
    ]
    files += [
        Path(sys.modules[cl.__module__].__file__)
        for cl in (drift.ADWIN, drift.binary.DDM, drift.PageHinkley, stats.Mean)
    ]
    files += sorted(Path(river.__file__).parent.glob("_river_rust*.pyd"))
    hashes = {p.relative_to(CODE).as_posix(): e.digest(p) for p in files}
    for path, sha in read(cert)["payload"]["inputs"]["sha256"].items():
        if path in hashes:
            e.check(hashes[path] == sha, "rank dependency " + path)
    e.check(
        hashes["fleetcal/markov.py"] == "5e168fcaae266040bbaef416b021b9519ea13934342f5cc1dbdd1c3d3a05d6f7"
        and hashes["fleetcal/_markov_exact.py"] == "1da28330a5050b0cac4c0e7d2b93eda994934151325d94b2d48082100b179b79",
        "step 08 decision code",
    )
    return {
        "versions": dict(zip(("python", "numpy", "scipy", "river", "numba"), versions, strict=True)),
        "sha256": hashes,
    }


def file_name(args):
    seed, i, n = args
    return ("pilot" if n == 2 else "main") + f"-{seed}-{LAWS[i]}.npz"


def signatures(data):
    return {
        key: {
            "sha256": hashlib.sha256(np.ascontiguousarray(v)).hexdigest(),
            "shape": list(v.shape),
            "dtype": v.dtype.str,
        }
        for key, v in data.items()
    }


def load_cell(meta):
    path = RAW / meta["file"]
    e.check(path.stat().st_size == meta["bytes"] and e.digest(path) == meta["sha256"], "cell hash " + path.name)
    with np.load(path, allow_pickle=False) as arrays:
        data = dict(arrays)
    e.check(signatures(data) == meta["arrays"], "component digests")
    return data


def one(args, saved=None):
    stop()
    name = file_name(args)
    data, info, cost = compute(*args)
    if saved is not None:
        e.check(saved["file"] == name and saved["info"] == info, "replay metadata " + name)
        actual = load_cell(saved)
        e.check(signatures(data) == saved["arrays"], "regenerated hashes " + name)
        for key in data:
            e.check(np.array_equal(data[key], actual[key]), "replay " + name + key)
        return saved
    stop()
    path = RAW / name
    with path.open("xb") as f:
        np.savez(f, **data)
    return {
        "file": name,
        "info": info,
        "cost": cost,
        "bytes": path.stat().st_size,
        "arrays": signatures(data),
        "sha256": e.digest(path),
    }


def estimate(cells):
    # Four parallel batches of three cells, 20,000 pairs each, 2x margin.
    core = max(c["cost"]["core_seconds"] for c in cells)
    audit = max(c["cost"]["total_seconds"] for c in cells)
    forecast = 180 + 2 * 4 * 20000 * core + 200 * audit
    # Shortest flag spacing per detector and period. 180 packed path bytes,
    # 20 offset bytes, two onset bytes, 90+14 per mode. Header/report reserve.
    max_events = sum(720 // step for step in (32, 31, 30, 3, 5))
    size = 20_000_000 + sum(n * (202 + 2 * max_events + 104 * len(MODES[i])) for _, i, n in MAIN)
    return {"core_max_pair": core, "audit_max_pair": audit, "seconds": forecast, "bytes": size}


def pilot(replay):
    path = RAW / "pilot.json"
    if not path.exists():
        e.check(not replay, "pilot evidence missing")
        source = inputs()
        start = perf_counter()
        begin = clock()
        warmup()
        cells = []
        for args in PILOT:
            c = one(args)
            cells.append(c)
            print("pilot", c["file"], c["info"]["flags"], flush=True)
        e.check(source == inputs(), "input changed during pilot")
        payload = {
            "start": begin,
            "end": clock(),
            "wall_seconds": perf_counter() - start,
            "inputs": source,
            "cells": cells,
            "forecast": estimate(cells),
        }
        dump(path, payload)
    gate = read(path)
    e.check(gate["inputs"] == inputs() and estimate(gate["cells"]) == gate["forecast"], "pilot sources")
    for args, c in zip(PILOT, gate["cells"], strict=True):
        e.check(c["file"] == file_name(args), "pilot order")
        if replay:
            one(args, c)
        info = c["info"]
        e.check(info["direct_flags_rows"] == info["direct_draw_rows"] == 2, "pilot coverage")
        e.check(
            tuple(info["modes"]) == MODES[args[1]]
            and all(m["audit"]["ticks"] == 1440 and m["audit"]["checked_require_flag"] for m in info["modes"].values()),
            "pilot modes",
        )
        cell_metrics(load_cell(c), args[0], LAWS[args[1]])
    print("gate", json.dumps(gate["forecast"]), flush=True)
    e.check(gate["forecast"]["seconds"] <= 5400 and gate["forecast"]["bytes"] < LIMIT, "optimize before main")
    return gate


def batch(previous=None):
    stop()
    by_key = {}
    if previous is not None:
        e.check(len(previous) == len(MAIN), "main cell count")
    with ProcessPoolExecutor(max_workers=3) as pool:
        tasks = {pool.submit(one, args, None if previous is None else previous[j]): args for j, args in enumerate(MAIN)}
        for task in as_completed(tasks):
            item = task.result()
            by_key[tasks[task]] = item
            print("verified" if previous else "saved", item["file"], flush=True)
            stop()
    return [by_key[key] for key in MAIN]


def benchmark(cells, saved=None):
    c = next(r for r in cells if r["info"]["law"] == "F" and r["info"]["seed"] == 23611)
    data = load_cell(c)
    values = []
    for mode in ("planned", "continuous"):
        row = bank_trial(data, mode, saved is None)
        print("bank", row["audit"], flush=True)
        values.append(row)
    if saved is not None:
        e.check([r["audit"] for r in saved] == [r["audit"] for r in values], "public API trace")
    return values


def diagnostic(cells):
    groups = [r["info"] for r in cells]
    all_modes = [m for g in groups for m in g["modes"].values()]
    return {
        "paths": sum(g["n"] for g in groups),
        "flags": sum(g["flags"] for g in groups),
        "reference_flag_paths": sum(g["direct_flags_rows"] for g in groups),
        "reference_draw_paths": sum(g["direct_draw_rows"] for g in groups),
        "reference_mode_ticks": sum(m["audit"]["ticks"] for m in all_modes),
        "reference_fixed": sum(m["audit"]["fixed"] for m in all_modes),
        "max_relative_error": max(m["audit"]["max_relative_error"] for m in all_modes),
        "exact_planned_paths": sum(m["exact_paths"] for m in all_modes if "classes" in m),
        "near_ticks": sum(m.get("near_ticks", 0) for m in all_modes),
        "worker_peak_bytes": max(c["cost"]["process_peak_bytes"] for c in cells),
    }


def summarize(manifest, gate):
    cells = []
    for row in manifest["cells"]:
        stop()
        cells.append(cell_metrics(load_cell(row), row["info"]["seed"], row["info"]["law"]))
    return {
        "experiment": "E236",
        "protocol_sha256": PROTOCOL,
        "intervals": 154,
        "one_tail": TAIL,
        "filters": list(FILTERS),
        "modes": dict(zip(LAWS, map(list, MODES), strict=True)),
        "numerical_band": BAND,
        "certificate": list(CERT),
        "verdicts": decide(cells),
        "pilot": diagnostic(gate["cells"]),
        "main": diagnostic(manifest["cells"]),
        "pilot_seconds": gate["wall_seconds"],
        "forecast": gate["forecast"],
        "main_seconds": manifest["main_seconds"],
        "main_bytes": sum(c["bytes"] for c in manifest["cells"]),
        "benchmark": manifest["benchmark"],
        "parent_peak_bytes_before_report": manifest["parent_peak_bytes_before_report"],
        "cells": cells,
    }


def outputs():
    return {
        p.relative_to(HERE).as_posix(): e.digest(p)
        for p in (RAW / "manifest.json", REPORT / "summary.json", REPORT / "REPORT.md")
    }


def execute(only):
    stop()
    card = HERE / "README.md"
    e.check(e.digest(card) == PROTOCOL, "original E236 protocol required for new runs")
    RAW.mkdir(exist_ok=True)
    if not (RAW / "protocol.md").exists():
        with (RAW / "protocol.md").open("xb") as f:
            f.write(card.read_bytes())
    gate = pilot(False)
    if only:
        return
    e.check(not any(RAW.glob("main-*.npz")), "refusing to overwrite main results")
    source = inputs()
    ph = e.digest(RAW / "pilot.json")
    begin = clock()
    start = perf_counter()
    cells = batch()
    duration = perf_counter() - start
    bank = benchmark(cells)
    manifest = {
        "start": begin,
        "end_including_bank": clock(),
        "main_seconds": duration,
        "max_workers": 3,
        "cells": cells,
        "inputs": source,
        "pilot_sha256": ph,
        "benchmark": bank,
        "parent_peak_bytes_before_report": peak_rss(),
    }
    e.check(source == inputs() and e.digest(card) == PROTOCOL and e.digest(RAW / "pilot.json") == ph, "source changed")
    dump(RAW / "manifest.json", manifest)
    summary = summarize(manifest, gate)
    REPORT.mkdir(exist_ok=True)
    dump(REPORT / "summary.json", summary)
    with (REPORT / "REPORT.md").open("x", encoding="utf-8", newline="\n") as out:
        out.write(format_report(summary))
    dump(REPORT / "sha256.json", outputs())
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    e.check(size <= LIMIT, "byte limit")
    print(
        json.dumps(
            {"bytes": size, "seconds": duration, "main": summary["main"], "verdicts": summary["verdicts"]}, indent=2
        )
    )


def verify():
    e.check(read(REPORT / "sha256.json") == outputs(), "output inventory")
    manifest = read(RAW / "manifest.json")
    e.check(manifest["inputs"] == inputs() and manifest["pilot_sha256"] == e.digest(RAW / "pilot.json"), "inputs")
    gate = pilot(True)
    cells = batch(manifest["cells"])
    benchmark(cells, manifest["benchmark"])
    result = summarize(manifest, gate)
    e.check(read(REPORT / "summary.json") == result, "summary mismatch")
    e.check((REPORT / "REPORT.md").read_text(encoding="utf-8") == format_report(result), "report mismatch")
    print("E236 verified, no files written.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--pilot-only", action="store_true")
    arg = cli.parse_args()
    if arg.verify or (REPORT / "sha256.json").exists():
        verify()
    else:
        execute(arg.pilot_only)
