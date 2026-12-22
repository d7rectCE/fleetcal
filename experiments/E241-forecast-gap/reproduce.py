"""Reproduce E241. --verify uses only the frozen response caches and compares every journal."""

import argparse
import gzip
import json
from collections import Counter
from datetime import UTC, datetime
from itertools import chain
from time import perf_counter

from acquire import inventory, previous_pins, records
from gap_grid import CACHE, CODE, DAYS, HERE, OLD, PROTOCOL, RAW, H, check, grid, iso, serialize, stop, utc
from gap_path import ARMS, history, replay, version
from gap_report import report
from gap_summary import aggregate, compare, summary
from pilot import inputs
from schedule import CALENDAR, RIGHTS, encode, read, save, sha

REPORT = HERE / "report"


def size(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def old_grid(day):
    raw = json.loads(gzip.decompress((OLD / f"results/{day}.json.gz").read_bytes()))
    result = raw["result"]
    previous = result["coverage"]
    check(raw["day"] == str(day) and len(raw["rows"]) == 2 * H, "old calendar")
    rows = []
    for i, r in enumerate(raw["rows"][H:], 1):
        rows.append(
            {
                "tick": i,
                "start": r["start"],
                "end": r["end"],
                "date": r["settlement_date"],
                "period": r["period"],
                "N": r["now"],
                "F": r["far"],
                "Y": r["actual"],
                "early_INDO": r["early_INDO"],
                "errors": r["errors"],
            }
        )
    cov = serialize(rows, utc(previous["anchor"]), {})
    check(cov["prefix"] == previous["through_H"], "old prefix")
    for t, r in enumerate(rows[: cov["prefix"]], 1):
        for arm in ARMS:
            check(r[version(t, arm)]["bit"] == raw["rows"][H + t - 1][arm], "old bit")
    return rows, cov, {k: result["arms"][k]["flags"] for k in ARMS}


def evaluate(day, rows, cov, old, compare_cli):
    usable = rows[: cov["prefix"]]
    flag_logs = {arm: history(usable, arm) for arm in ARMS}
    if old is not None:
        for arm in ARMS:
            check([[i, v] for i, v in enumerate(flag_logs[arm], 1) if v] == old[arm], "E240 reference flags")
    log = {}
    cases = {}
    for control in ("N",) if old is not None else ("B", "N"):
        runs = {
            arm: replay(usable, arm, control, flag_logs[arm], check_cli=compare_cli and control == "B") for arm in ARMS
        }
        comparison = compare(usable, cov, runs, control)
        tag = ("old_" if old is not None else "new_") + control
        log[tag] = runs
        cases[tag] = {"day": str(day), "coverage": cov, **comparison}
    return cases, {"rights": RIGHTS, "day": str(day), "coverage": cov, "rows": rows, "runs": log}


def signatures(items):
    paths = [
        RAW / "pilot.json",
        *(HERE / (n + ".py") for n in ("reproduce", "gap_summary", "gap_report", "test_gap_replay")),
    ]
    return {
        "protocol": PROTOCOL,
        "cache_index": sha(CACHE / "index.json"),
        "pilot_inputs": inputs(),
        "sha256_relative_to_code": {p.relative_to(CODE).as_posix(): sha(p) for p in paths},
        "old_sha256_relative_to_workspace": previous_pins(),
        "new_requests": len(items),
        "new_datasets": dict(Counter(x["dataset"] for x in items)),
        "new_rows": sum(x["rows"] for x in items),
        "retries": sum(len(x["attempts_before_success"]) for x in items),
        "start_utc": min((x["requested"] for x in items), key=utc),
        "finish_utc": max((x["downloaded"] for x in items), key=utc),
        "rights": RIGHTS,
    }


def main(verify):
    started = perf_counter()
    items = inventory(verify)
    check(len(items) == 272, "incomplete inventory")
    pins = signatures(items)
    outputs = {}
    if not verify:
        REPORT.mkdir(exist_ok=True)

    def write(path, data):
        outputs[path.relative_to(HERE).as_posix()] = save(path, data, verify)

    write(RAW / "inputs.json", encode(pins))
    write(RAW / "requests.json", encode({"rights": RIGHTS, "cache_index": pins["cache_index"], "items": items}))
    loaded = perf_counter()
    cases = {k: [] for k in ("new_B", "new_N", "old_N")}
    first_full = None
    for i, day in enumerate((*DAYS, *CALENDAR)):
        stop()
        if i < len(DAYS):
            queries = [r for r in items if r["episode"] == str(day)]
            rows, cov = grid(day, chain.from_iterable(map(records, queries)))
            old = None
        else:
            rows, cov, old = old_grid(day)
        compare_cli = old is None and cov["prefix"] == H and first_full is None
        result, log = evaluate(day, rows, cov, old, compare_cli)
        if compare_cli:
            first_full = str(day)
        write(RAW / f"{day}.json.gz", gzip.compress(encode(log), compresslevel=5, mtime=0))
        for tag, case in result.items():
            cases[tag].append(case)
        check(size(CACHE) + size(HERE) < 149_950_000, "storage limit")
        print(day, cov["prefix"], "CLI", compare_cli, round(perf_counter() - loaded, 1), "s", flush=True)
    check(first_full == next((c["day"] for c in cases["new_B"] if c["coverage"]["prefix"] == H), None), "CLI gate")
    groups = {k: aggregate(v) for k, v in cases.items()}
    s = summary(groups)
    s["checks"] = {
        "cli_day": first_full,
        "cli_runs": 4 if first_full else 0,
        "E240_flag_paths": len(cases["old_N"]) * 2,
        "pair_ticks": sum(c["coverage"]["prefix"] * 2 for group in cases.values() for c in group),
        "new_inputs": pins["cache_index"],
        "protocol": PROTOCOL,
    }
    write(REPORT / "summary.json", encode(s))
    write(REPORT / "REPORT.md", report(s))
    check(signatures(items) == pins, "input drift")
    manifest = RAW / "manifest.json"
    if verify or manifest.exists():
        metrics = read(manifest)["measurements"]
    else:
        metrics = {
            "created_utc": iso(datetime.now(UTC)),
            "pilot_s": read(RAW / "pilot.json")["seconds"],
            "retrieval_span_s": (utc(pins["finish_utc"]) - utc(pins["start_utc"])).total_seconds(),
            "input_checks_this_run_s": loaded - started,
            "analysis_s": perf_counter() - loaded,
            "new_cache_bytes": size(CACHE),
            "before_manifest_bytes": size(HERE),
        }
    h = save(manifest, encode({"inputs": pins, "outputs_sha256": outputs, "measurements": metrics}), verify)
    check(size(HERE) + size(CACHE) < 150_000_000, "storage")
    print(
        json.dumps(
            {
                "verify": verify,
                "primary": s["primary"],
                "checks": s["checks"],
                "groups": {
                    k: {
                        "conditions": g["conditions"],
                        "gap_OR": g["scores"]["gap"]["flags"]["counts"],
                        "losses": g["scores"]["gap"]["flags"]["losses"],
                    }
                    for k, g in groups.items()
                },
                "measurements": metrics,
                "this_run_s": perf_counter() - started,
                "bytes": size(HERE) + size(CACHE),
                "manifest_sha256": h,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Recompute from local caches without HTTP or overwrites")
    main(parser.parse_args().verify)
