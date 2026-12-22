"""E238 pinned replay. Run once from code, append --verify for a read-only replay."""

import argparse
import gzip
import hashlib
import json
import platform
import runpy
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import river
import scipy
from field_checks import pilot
from field_monitor import CODE, E233, HERE, H, batch, check, compare_river, stop
from field_report import render, summary
from windows import SOURCES, join

RAW = HERE / "results"
REPORT = HERE / "report"
PROTOCOL = "d4628991b6fa57b9c1d6e61bb5df4c30570fcd901a6da15cc7faa6298d970392"
STATUS = "d6761924880962af10ac017817fdc72c39d4e74fd4953aa374bcff6b036dfea1"
PIN = {
    "experiments/E234-flag-ceiling/engine.py": "5d0ca6ab272b46b9536d4c846ac97ce254fa59fbd279337f306fe461e8b27de3",
    "experiments/E234-flag-ceiling/results/protocol.md": "6a0077b5c8583b41e78dd263474f95d87c167a140914d7d280c11d93868a589c",
    "experiments/E236-markov-stream/results/protocol.md": "3b3cad510d83ee34be7d37131aa802f3a20620bbd4435b368a5fdc4c6987395f",
    "tools/markov_charts.py": "e003bd03e5a9b265def0505ec104aa5d324a5dc0dd3644c90c69dcd70d613725",
    "fleetcal/markov.py": "5e168fcaae266040bbaef416b021b9519ea13934342f5cc1dbdd1c3d3a05d6f7",
    "fleetcal/_markov_exact.py": "1da28330a5050b0cac4c0e7d2b93eda994934151325d94b2d48082100b179b79",
}
LIMIT = 200_000_000


def clock():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def save(path, data, verify=False):
    """Exclusive creation, or compare the checkpoint without ever overwriting it."""
    if verify or path.exists():
        check(path.read_bytes() == data, f"content mismatch {path.name}")
    else:
        with path.open("xb") as f:
            f.write(data)
    return digest(path)


def archive(name, obj, verify):
    raw = json.dumps(obj, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode()
    path = RAW / name
    signature = save(path, gzip.compress(raw, compresslevel=5, mtime=0), verify)
    check(gzip.decompress(path.read_bytes()) == raw, "archive integrity")
    return {
        "file": name,
        "bytes": path.stat().st_size,
        "sha256": signature,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
    }


def sources():
    versions = [platform.python_version(), river.__version__, np.__version__, scipy.__version__]
    check(versions == ["3.12.10", "0.26.1", "2.3.5", "1.18.1"], "software versions")
    check(digest(RAW / "protocol.md") == PROTOCOL, "E238 snapshot")
    files = [
        RAW / "protocol.md",
        *(
            HERE / f"{s}.py"
            for s in ("reproduce", "field_checks", "field_report", "field_monitor", "losses", "windows", "test_field")
        ),
    ]
    for name, h in PIN.items():
        check(digest(CODE / name) == h, "source drift " + name)
        files.append(CODE / name)
    files.extend(CODE / f"tools/markov_{s}.py" for s in ("fiber", "terminal", "followup", "oracle"))
    return {
        "versions": dict(zip(("python", "river", "numpy", "scipy"), versions, strict=True)),
        "sha256": {p.relative_to(CODE).as_posix(): digest(p) for p in files},
    }


def gate(verify):
    path = RAW / "pilot.json"
    initial = sources()
    if verify or not path.exists():
        begin = clock()
        start = perf_counter()
        proof, seconds = pilot()
        forecast = 600 + 2 * 1449 * max(seconds)
        check(initial == sources(), "pilot inputs")
        if verify:
            check(proof == read(path)["checks"], "pilot replay")
        else:
            save(
                path,
                encoded(
                    {
                        "start": begin,
                        "end": clock(),
                        "inputs": initial,
                        "checks": proof,
                        "block_seconds": seconds,
                        "seconds": perf_counter() - start,
                        "forecast_seconds": forecast,
                    }
                ),
            )
    row = read(path)
    check(
        initial == row["inputs"]
        and len(row["checks"]["rows"]) == 6
        and row["forecast_seconds"] == 600 + 2 * 1449 * max(row["block_seconds"]),
        "pilot gate",
    )
    print("pilot", row["seconds"], "forecast", row["forecast_seconds"], flush=True)
    check(row["forecast_seconds"] <= 3600, "review forecast before loading archives")
    return row


def field_inputs():
    """Only invoked after the technical gate. Pinned E233 loaders also check member metadata and legacy code."""
    status_file = E233 / "results/status.json"
    check(digest(status_file) == STATUS, "E233 status")
    old = read(status_file)
    paths = {
        E233 / "README.md": old["source"]["protocol"],
        E233 / "run.py": old["source"]["run"],
        HERE.parent / "E231-block-check/block_engine.py": old["source"]["engine"],
    }
    paths.update({E233 / "results" / k: v for k, v in old["outputs"].items()})
    for path, sig in paths.items():
        check(digest(path) == sig, "E233 " + path.name)
    api = runpy.run_path(str(E233 / "run.py"))
    for source, folder in zip(SOURCES, ("E229E", "E229H"), strict=True):
        check(digest(api[folder] / "results/status.json") == old[source]["manifest"], "upstream manifest")
    data = api["DATA"]
    with ZipFile(data / "uci-322/uci-322.zip") as z:
        for spec in old["UCI gas"]["input"]["streams"].values():
            stop()
            with z.open(spec["member"]) as f:
                check(hashlib.file_digest(f, "sha256").hexdigest() == spec["sha256"], "UCI member digest")
    expected = read(E233 / "results/summary.json")
    records = []
    meta = []
    for source, func in zip(SOURCES, ("insects", "uci"), strict=True):
        provenance = {}
        for name, bits, marks, times in api[func](provenance):
            stop()
            check(provenance == old[source], "E233 input metadata")
            sig = hashlib.sha256(bits.tobytes()).hexdigest()
            info = expected[source][name]
            check(
                sig == info["loss_sha256"] and bits.ndim == 1 and bits.dtype == np.uint8 and np.all(bits < 2),
                "loss digest",
            )
            check(
                (len(bits), len(bits) // H - 1, len(bits) % H, len(marks))
                == (info["observations"], info["periods"], info["tail_observations"], info["markers"]),
                "E233 size",
            )
            check(marks == sorted(set(marks)) and all(0 <= i < len(bits) for i in marks), "marker order")
            check(times is None or (len(times) == len(bits) and np.all(np.diff(times) >= 0)), "time order")
            records.append((bits, marks, times))
            meta.append(
                {
                    "source": source,
                    "name": name,
                    "loss_sha256": sig,
                    "observations": len(bits),
                    "tail": len(bits) % H,
                    "blocks": len(bits) // H - 1,
                    "labels_sha256": hashlib.sha256(encoded(marks)).hexdigest(),
                    "times_sha256": None if times is None else hashlib.sha256(times.tobytes()).hexdigest(),
                }
            )
            print("pinned", source, name, len(bits), flush=True)
    paths[status_file] = STATUS
    for folder, files in (
        ("E229E", ("protocol.json", "replay.py", "results/status.json")),
        (
            "E229H",
            ("protocol.json", "sensor.py", "results/status.json", "results/markers.json", "results/summary.json"),
        ),
        ("E223", ("protocol.json", "results/insects.json")),
    ):
        for name in files:
            path = api[folder] / name
            paths[path] = digest(path)
    check(len(meta) == 7 and sum(r["blocks"] for r in meta) == 1449, "file inventory")
    return (
        records,
        meta,
        {
            "sha256": {p.relative_to(CODE).as_posix(): s for p, s in paths.items()},
            "archives": {s: old[s]["input"] for s in SOURCES},
        },
    )


def blocked(bits_only, verify):
    """No labels or timestamps in this interface or in worker arguments."""
    logs = []
    outputs = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for k, bits in enumerate(bits_only):
            stop()
            end = len(bits) // H * H
            jobs = [pool.submit(batch, b, bits[b - H : min(b + 12 * H, end)]) for b in range(H, end, 12 * H)]
            blocks = [v for job in jobs for v in job.result()]
            check([v["start"] for v in blocks] == list(range(H, end, H)), "block schedule")
            logs.append(blocks)
            outputs.append(archive(f"continuous-{k}.json.gz", blocks, verify))
            print("continuous", k, len(blocks), flush=True)
    locked = save(RAW / "continuous.json", encoded(outputs), verify)
    return logs, locked


def postprocess(records, meta, logs, verify):
    old = read(E233 / "results/details.json")
    joined = []
    outputs = []
    for i, ((bits, marks, times), info, blocks) in enumerate(zip(records, meta, logs, strict=True)):
        stop()
        past = old[info["source"]][info["name"]]
        for block, prev in zip(blocks, past["paths"], strict=True):
            compare_river(block, prev)
        rows = join(bits, marks, times, blocks, past["markers"])
        joined.append(rows)
        outputs.append(archive(f"windows-{i}.json.gz", rows, verify))
        print("markers", i, len(rows), flush=True)
    return joined, outputs


def main(verify, pilot_only):
    stop()
    if not verify:
        check(digest(HERE / "README.md") == PROTOCOL, "original E238 protocol required")
        RAW.mkdir(exist_ok=True)
        save(RAW / "protocol.md", (HERE / "README.md").read_bytes())
    proof = gate(verify)
    if pilot_only:
        return
    stop()
    start = clock()
    t0 = perf_counter()
    records, meta, original = field_inputs()
    t1 = perf_counter()
    logs, locked = blocked([r[0] for r in records], verify)
    t2 = perf_counter()
    joined, outputs = postprocess(records, meta, logs, verify)
    s = summary(meta, logs, joined)
    t3 = perf_counter()
    check(sources() == proof["inputs"], "code changed during run")
    identity = {
        "inputs": proof["inputs"],
        "replay": original,
        "files": meta,
        "pilot_sha256": digest(RAW / "pilot.json"),
        "continuous_sha256": locked,
        "windows": outputs,
        "workers": 3,
        "pilot_seconds": proof["seconds"],
    }
    target = RAW / "manifest.json"
    if verify or target.exists():
        manifest = read(target)
        check(all(manifest[k] == v for k, v in identity.items()), "input or output change")
    else:
        manifest = {
            **identity,
            "start": start,
            "end": clock(),
            "seconds": {"load": t1 - t0, "continuous": t2 - t1, "join": t3 - t2, "total": t3 - t0},
        }
        save(target, encoded(manifest))
    if not verify:
        REPORT.mkdir(exist_ok=True)
    hashes = {
        "results/manifest.json": digest(target),
        "report/summary.json": save(REPORT / "summary.json", encoded(s), verify),
        "report/REPORT.md": save(REPORT / "REPORT.md", render(s, manifest).encode(), verify),
    }
    save(REPORT / "sha256.json", encoded(hashes), verify)
    size = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    check(size < LIMIT, "size limit")
    print(
        json.dumps(
            {
                "bytes": size,
                "elapsed": t3 - t0,
                "primary_pass": s["primary_pass"],
                "sources": {
                    k: {
                        "markers": r["markers"],
                        "or": r["alerts"]["or"],
                        "standalone": r["alerts"]["standalone"]["hits"],
                        "stages": r["stage_hits"],
                        "planned": r["planned"],
                    }
                    for k, r in s["by_source"].items()
                },
            },
            indent=2,
        )
    )
    print("E238 verified read-only." if verify else "E238 complete.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--pilot-only", action="store_true")
    args = cli.parse_args()
    main(args.verify or (REPORT / "sha256.json").exists(), args.pilot_only)
