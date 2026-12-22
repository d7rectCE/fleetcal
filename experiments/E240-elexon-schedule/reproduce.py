"""Run E240 on fixed BMRS calendar, or fully replay local responses with --verify."""

import argparse
import gzip
import json
import platform
from collections import Counter
from datetime import UTC, datetime
from importlib.metadata import version
from itertools import chain
from time import perf_counter

from download import inventory, records
from field_report import aggregate, report, summary_of
from policies import episode
from preflight import source
from reconcile import decision_check, publication_check
from schedule import (
    CACHE,
    CALENDAR,
    CODE,
    HERE,
    PROTOCOL,
    RAW,
    RIGHTS,
    N,
    check,
    encode,
    iso,
    join,
    read,
    save,
    sha,
    stop,
    utc,
)

REPORT = HERE / "report"


def runtime():
    actual = (platform.python_version(), version("river"), version("numpy"))
    check(actual == ("3.12.10", "0.26.1", "2.3.5"), "wrong runtime")
    return dict(zip(("python", "river", "numpy"), actual, strict=True))


def disk(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def pinned_inputs(items):
    raw = read(RAW / "pilot.json")
    check(raw["inputs"] == source(), "pilot inputs")
    # The pilot already pins the five preflight files. Later independent audits
    # may add their own scripts alongside these four calculation files.
    programs = [HERE / name for name in ("field_report.py", "reconcile.py", "reproduce.py", "test_replay.py")]
    programs.append(RAW / "pilot.json")
    hashes = {**raw["inputs"], **{p.relative_to(CODE).as_posix(): sha(p) for p in programs}}
    return {
        "protocol": PROTOCOL,
        "cache_index": sha(CACHE / "index.json"),
        "responses": len(items),
        "datasets": dict(Counter(r["dataset"] for r in items)),
        "http_retries": sum(len(r["retries"]) for r in items),
        "pilot_seconds": raw["seconds"],
        "started_utc": min((x["requested"] for x in items), key=utc),
        "finished_utc": max((x["downloaded"] for x in items), key=utc),
        "raw_bytes": sum(r["raw_bytes"] for r in items),
        "gzip_bytes": sum(r["gz_bytes"] for r in items),
        "runtime": runtime(),
        "sha256_relative_to_code": hashes,
        "rights": RIGHTS,
    }


def summarize_case(day, items, cli):
    rows, cov = join(day, chain.from_iterable(map(records, items)))
    fields = publication_check(day, rows, chain.from_iterable(map(records, items)))
    run_cli = cli and cov["prefix"] == N
    result = episode(rows, cov, compare_cli=run_cli)
    checks = decision_check(result, rows)
    checks.update({"publication_choices": fields, "cli_arms_modes": 4 if run_cli else 0})
    result["checks"] = checks
    return rows, result, run_cli


def main(verify):
    start = perf_counter()
    stop()
    runtime()
    items = inventory(verify)
    check(len(items) == 512, "all requests required")
    loaded = perf_counter()
    inputs = pinned_inputs(items)
    outputs = {}
    if not verify:
        REPORT.mkdir(exist_ok=True)

    def artifact(path, body):
        outputs[path.relative_to(HERE).as_posix()] = save(path, body, verify)

    artifact(RAW / "inputs.json", encode(inputs))
    cases = []
    first_full = None
    for day in CALENDAR:
        stop()
        request_list = [r for r in items if r["episode"] == str(day)]
        artifact(
            RAW / f"inputs-{day}.json",
            encode(
                {"rights": RIGHTS, "cache_index": inputs["cache_index"], "protocol": PROTOCOL, "requests": request_list}
            ),
        )
        grid, result, cli = summarize_case(day, request_list, first_full is None)
        if cli:
            first_full = str(day)
        log = {"rights": RIGHTS, "day": str(day), "rows": grid, "result": result}
        artifact(RAW / f"{day}.json.gz", gzip.compress(encode(log), compresslevel=5, mtime=0))
        cases.append(summary_of(result))
        check(disk(HERE) + disk(CACHE) < 199_900_000, "storage limit")
        print(day, "coverage", result["coverage"]["prefix"], "primary", result["primary"], "cli", cli, flush=True)
    expected = next((x["coverage"]["day"] for x in cases if x["coverage"]["prefix"] == N), None)
    check(first_full == expected, "CLI comparison missing")
    summary = aggregate(cases)
    summary["inputs"] = {k: v for k, v in inputs.items() if k != "sha256_relative_to_code"}
    summary["first_full_cli"] = first_full
    summary["checks"] = {k: sum(c["checks"][k] for c in cases) for k in cases[0]["checks"]}
    artifact(REPORT / "summary.json", encode(summary))
    artifact(REPORT / "REPORT.md", report(summary))
    check(inputs == pinned_inputs(items), "inputs changed during run")
    manifest = RAW / "manifest.json"
    if verify or manifest.exists():
        metrics = read(manifest)["measurements"]
    else:
        metrics = {
            "created_utc": iso(datetime.now(UTC)),
            "pilot_s": inputs["pilot_seconds"],
            "retrieval_span_s": (utc(inputs["finished_utc"]) - utc(inputs["started_utc"])).total_seconds(),
            "inventory_this_run_s": loaded - start,
            "analysis_s": perf_counter() - loaded,
            "cache_bytes": disk(CACHE),
            "files_before_manifest_bytes": disk(HERE),
        }
    manifest_hash = save(
        manifest,
        encode(
            {
                "inputs": inputs,
                "outputs_sha256": outputs,
                "measurements": metrics,
                "verification": "Recompute all outputs from local raw bytes. Do not compare measured durations.",
            }
        ),
        verify,
    )
    check(disk(HERE) + disk(CACHE) < 200_000_000, "storage limit")
    final = {
        k: summary[k]
        for k in (
            "conditions",
            "available_T",
            "complete_H",
            "verdict",
            "coverage",
            "D_star",
            "checks",
            "first_full_cli",
        )
    }
    final.update(
        {
            "verify": verify,
            "measurements": metrics,
            "this_run_s": perf_counter() - start,
            "bytes_including_cache": disk(CACHE) + disk(HERE),
            "manifest_sha256": manifest_hash,
        }
    )
    print(json.dumps(final, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify", action="store_true", help="Reconstruct all journals, gates and reports with no HTTP"
    )
    main(parser.parse_args().verify)
