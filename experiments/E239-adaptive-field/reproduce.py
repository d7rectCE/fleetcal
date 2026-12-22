"""E239 replay from the pinned E238 loaders. --verify checks without touching saved files."""

import argparse
import gzip
import hashlib
import json
import platform
import runpy
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from time import perf_counter

import numpy as np
import river
import scipy
from adaptive_replay import CODE, HERE, NIGHT, OLD, H, batch, check, cli_check, compare_flags, stop
from adaptive_report import render
from field_pairs import join, summarize
from pilot_cases import pilot

RAW = HERE / "results"
REPORT = HERE / "report"
PROTOCOL = "25164a663b6db11b098ea3d721028b21346b89e6178eb37e39a14f2b69d399f3"
E238 = "3f5c4e8e8bef418529b8dd7a0747350ab47d77571fc1cda9de2a6d2b9300fcc2"
STEP = "adeba730e4fc515975c48c03b1b583ac444faae7f6a650c5cbf2cfcdb0de58fa"
LIMIT = 200_000_000


def clock():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def save(path, data, verify):
    if verify or path.exists():
        check(path.read_bytes() == data, f"checkpoint mismatch {path.name}")
    else:
        with path.open("xb") as f:
            f.write(data)
    return digest(path)


def store_log(name, items, verify):
    raw = json.dumps(items, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    file = RAW / name
    sig = save(file, gzip.compress(raw, compresslevel=5, mtime=0), verify)
    check(gzip.decompress(file.read_bytes()) == raw, "archive integrity")
    return {"file": name, "sha256": sig, "bytes": file.stat().st_size, "json_sha256": hashlib.sha256(raw).hexdigest()}


def load_old(record):
    path = OLD / "results" / record["file"]
    check(digest(path) == record["sha256"] and path.stat().st_size == record["bytes"], "E238 log signature")
    data = gzip.decompress(path.read_bytes())
    check(hashlib.sha256(data).hexdigest() == record["raw_sha256"], "E238 unpacked")
    return json.loads(data)


def inputs():
    step = NIGHT / "step-12.json"
    old = OLD / "results/manifest.json"
    check(digest(RAW / "protocol.md") == PROTOCOL and digest(step) == STEP and digest(old) == E238, "pinned protocols")
    versions = [platform.python_version(), river.__version__, np.__version__, scipy.__version__]
    check(versions == ["3.12.10", "0.26.1", "2.3.5", "1.18.1"], "software versions")
    frozen = read(step)["evidence"]["sha256_relative_to_code"]
    check(len(frozen) == 11, "step 12 file count")
    prior = read(old)["inputs"]["sha256"]
    check("experiments/E238-markov-field/results/protocol.md" in prior, "original E238 protocol")
    for inputs_ in (frozen, prior):
        for name, h in inputs_.items():
            check(digest(CODE / name) == h, "input mismatch " + name)
    paths = [
        RAW / "protocol.md",
        step,
        old,
        *(
            HERE / f"{s}.py"
            for s in ("reproduce", "adaptive_replay", "field_pairs", "adaptive_report", "pilot_cases", "test_replay")
        ),
    ]
    return {
        "versions": dict(zip(("python", "river", "numpy", "scipy"), versions, strict=True)),
        "sha256": {**frozen, **prior, **{p.relative_to(CODE).as_posix(): digest(p) for p in paths}},
    }


def forecast(cost):
    # 5x measured compute time with three block workers and serial plans.
    # Allow five more minutes for all input checks, CLI, serialization and joins.
    return 300 + 5 * (1449 / 3 * max(r[0] for r in cost) + 254 * max(r[1] for r in cost))


def gate(verify):
    source = inputs()
    path = RAW / "pilot.json"
    if verify or not path.exists():
        begin = clock()
        t = perf_counter()
        result, costs = pilot()
        if verify:
            check(result == read(path)["checks"], "pilot replay")
        else:
            save(
                path,
                encode(
                    {
                        "start": begin,
                        "end": clock(),
                        "seconds": perf_counter() - t,
                        "inputs": source,
                        "checks": result,
                        "costs": costs,
                        "forecast_seconds": forecast(costs),
                    }
                ),
                False,
            )
    p = read(path)
    check(len(p["checks"]["paths"]) == 5 and p["inputs"] == source == inputs(), "pilot inputs")
    check(forecast(p["costs"]) == p["forecast_seconds"], "pilot cost")
    print("pilot", p["seconds"], "forecast", p["forecast_seconds"], flush=True)
    check(p["forecast_seconds"] <= 3600, "optimize before main")
    return p


def fields():
    old = read(OLD / "results/manifest.json")
    for name, h in old["replay"]["sha256"].items():
        check(digest(CODE / name) == h, "frozen input " + name)
    records, meta, signatures = runpy.run_path(str(OLD / "reproduce.py"))["field_inputs"]()
    check(signatures == old["replay"] and meta == old["files"], "archive, code, mistakes, labels or times")
    check(digest(OLD / "results/continuous.json") == old["continuous_sha256"], "continuous E238")
    return records, meta, signatures


def continuous_phase(bits_only, verify):
    """Inputs here and in the worker do not contain timestamps or marker positions."""
    old = read(OLD / "results/continuous.json")
    logs = []
    outputs = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i, bits in enumerate(bits_only):
            stop()
            end = len(bits) // H * H
            jobs = [pool.submit(batch, b, bits[b - H : min(b + 10 * H, end)], end - H) for b in range(H, end, 10 * H)]
            stream = [v for job in jobs for v in job.result()]
            check([v["start"] for v in stream] == list(range(H, end, H)), "block schedule")
            for v, w in zip(stream, load_old(old[i]), strict=True):
                compare_flags(v, w)
            logs.append(stream)
            outputs.append(store_log(f"continuous-{i}.json.gz", stream, verify))
            print("continuous", i, len(stream), flush=True)
    # The pool has terminated before the first child CLI invocation.
    cli = [cli_check(x[:H], x[H : 2 * H], logs[i][0], stdin=i == 0) for i, x in enumerate(bits_only)]
    locked = save(RAW / "continuous.json", encode({"logs": outputs, "cli_sha256": cli}), verify)
    print("continuous sealed", locked, flush=True)
    return logs, locked


def after_seal(records, logs, verify):
    old = read(OLD / "results/manifest.json")["windows"]
    rows = []
    outputs = []
    for i, (record, blocks) in enumerate(zip(records, logs, strict=True)):
        stop()
        markers = join(record, blocks, load_old(old[i]))
        rows.append(markers)
        outputs.append(store_log(f"windows-{i}.json.gz", markers, verify))
        print("planned", i, len(markers), flush=True)
    return rows, outputs


def main(verify, pilot_only):
    stop()
    if not verify:
        check(digest(HERE / "README.md") == PROTOCOL, "original E239 card required for first run")
        RAW.mkdir(exist_ok=True)
        save(RAW / "protocol.md", (HERE / "README.md").read_bytes(), False)
    preflight = gate(verify)
    if pilot_only:
        return
    stop()
    begin = clock()
    t0 = perf_counter()
    records, meta, source = fields()
    t1 = perf_counter()
    logs, locked = continuous_phase([r[0] for r in records], verify)
    t2 = perf_counter()
    rows, outputs = after_seal(records, logs, verify)
    s = summarize(meta, logs, rows)
    t3 = perf_counter()
    check(inputs() == preflight["inputs"], "inputs changed")
    identity = {
        "inputs": preflight["inputs"],
        "files": meta,
        "original": source,
        "workers": 3,
        "pilot_sha256": digest(RAW / "pilot.json"),
        "pilot_seconds": preflight["seconds"],
        "continuous_sha256": locked,
        "windows": outputs,
    }
    target = RAW / "manifest.json"
    if verify or target.exists():
        m = read(target)
        check(all(m[k] == v for k, v in identity.items()), "input or output drift")
    else:
        m = {
            **identity,
            "start": begin,
            "end": clock(),
            "seconds": {"load": t1 - t0, "continuous": t2 - t1, "planned": t3 - t2, "total": t3 - t0},
        }
        save(target, encode(m), False)
    if not verify:
        REPORT.mkdir(exist_ok=True)
    stamps = {
        "results/manifest.json": digest(target),
        "report/summary.json": save(REPORT / "summary.json", encode(s), verify),
        "report/REPORT.md": save(REPORT / "REPORT.md", render(s, m).encode(), verify),
    }
    save(REPORT / "sha256.json", encode(stamps), verify)
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    check(size < LIMIT, "size limit")
    print(
        json.dumps(
            {
                "bytes": size,
                "elapsed": t3 - t0,
                "primary_pass": s["primary_pass"],
                "by_source": {
                    name: {
                        "markers": r["markers"],
                        "or": r["alerts"]["or"],
                        "standalone": r["alerts"]["standalone"]["hits"],
                        "OR_by_cut": {c: p["rules"]["or"]["hits"] for c, p in r["planned"].items()},
                    }
                    for name, r in s["by_source"].items()
                },
            },
            indent=2,
        )
    )
    print("E239 verified." if verify else "E239 complete.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--pilot-only", action="store_true")
    args = cli.parse_args()
    main(args.verify or (REPORT / "sha256.json").exists(), args.pilot_only)
