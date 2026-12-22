"""Replay the eight frozen E248 dates. --verify is offline and read-only."""

import argparse
import gzip
import json
from collections import Counter
from itertools import chain
from time import perf_counter

from forward_decision import episode, summarize
from forward_fetch import inventory, records
from forward_gate import gate, signatures
from forward_grid import CACHE, CODE, DAYS, HERE, INDEXES, PROTOCOL, RAW, REPORT, ROOT, H, T, grid, stop, validate
from forward_report import render
from forward_rule import ARMS, RATE, THRESHOLD, replay
from schedule import RIGHTS, check, encode, read, save, sha, utc


def disk(folder):
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())


def clock_info(items):
    first = min(utc(m["requested"]) for m in items)
    last = max(utc(m["downloaded"]) for m in items)
    return {
        "count": len(items),
        "index_sha256": sha(CACHE / "index.json"),
        "datasets": dict(Counter(m["dataset"] for m in items)),
        "attempts_before_success": sum(len(m["attempts_before_success"]) for m in items),
        "rows": sum(m["rows"] for m in items),
        "raw_bytes": sum(m["raw_bytes"] for m in items),
        "gz_bytes": sum(m["gz_bytes"] for m in items),
        "first_request_utc": first.isoformat(),
        "last_response_utc": last.isoformat(),
        "elapsed_s": (last - first).total_seconds(),
        "transfer_us": sum(m["duration_us"] for m in items),
    }


def journal(day, items):
    stop()
    daily = [x for x in items if x["episode"] == str(day)]
    check(len(daily) == (33 if day.month < 4 else 35), "day count")
    rows, cov = grid(day, chain.from_iterable(records(x) for x in daily))
    usable = validate(day, rows, cov)
    paths = {a: replay(usable, a) for a in ARMS}
    check(all(len(p["events"]) == cov["prefix"] for p in paths.values()), "short path")
    check(paths["current"]["events"][:144] == paths["switched"]["events"][:144], "change leaked")
    return {"rights": RIGHTS, "day": str(day), "coverage": cov, "rows": rows, "paths": paths}


def main(verify):
    start = perf_counter()
    # Until all 276 checks have passed, no E248 observation enters the decision code.
    items = inventory(verify)
    check(len(items) == 276 and items == read(CACHE / "index.json")["items"], "inventory incomplete")
    check(disk(CACHE) + disk(HERE) < 70_000_000, "storage")
    t0 = perf_counter()
    network = clock_info(items)
    outputs = {"results/" + k: sha(RAW / k) for k in ("pilot.json", "protocol.md", "requests.json")}
    pinning = read(RAW / "pilot.json")["sha256_relative_to_code"]
    check(pinning == signatures(), "statistic pins")
    inputs = pinning | {
        (HERE / k).relative_to(CODE).as_posix(): sha(HERE / k)
        for k in ("forward_report.py", "reproduce.py", "test_forward.py")
    }
    if not verify:
        REPORT.mkdir(exist_ok=True)
    cases = []
    for day in DAYS:
        data = journal(day, items)
        case = episode(data)
        stop()
        raw = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
        key = f"results/{day}.json.gz"
        outputs[key] = save(HERE / key, gzip.compress(raw, compresslevel=5, mtime=0), verify)
        cases.append(case)
    totals = summarize(cases)
    check(sum(totals["reasons"].values()) == 8 and totals["successes"] <= totals["available"], "counts")
    summary = {
        "rights": RIGHTS,
        "protocol": PROTOCOL,
        "H": H,
        "T": T,
        "C": 145,
        "rate_per_MW": str(RATE),
        "threshold": THRESHOLD,
        "q": "1/2000",
        "K": 100,
        "alpha": "1/20",
        "network": network,
        "primary": "switched current OR, one issue, no current issue through T",
        "standalone": "timing diagnostic only",
        "deviations": [],
        "totals": totals,
    }
    source = {
        "rights": RIGHTS,
        "protocol": PROTOCOL,
        "archive": "tmp/elexon-mae-forward",
        "previous_index_sha256": {k: x[0] for k, x in INDEXES.items()},
        "cache_index_sha256": network["index_sha256"],
        "items": items,
    }
    products = {
        "results/episodes.json": encode({"rights": RIGHTS, "episodes": cases}),
        "results/inputs.json": encode(source),
        "report/summary.json": encode(summary),
        "report/REPORT.md": render(summary, cases).encode(),
    }
    stop()
    for path, expected in inputs.items():
        check(sha(CODE / path) == expected, "input changed")
    for path, (pin, _) in INDEXES.items():
        check(sha(ROOT / path) == pin, "prior index changed")
    check(sha(CACHE / "index.json") == network["index_sha256"], "cache index changed")
    for key, body in products.items():
        outputs[key] = save(HERE / key, body, verify)
    manifest = {
        "rights": RIGHTS,
        "protocol": PROTOCOL,
        "inputs_relative_to_code": inputs,
        "index_sha256_relative_to_root": source["previous_index_sha256"]
        | {"tmp/elexon-mae-forward/index.json": network["index_sha256"]},
        "outputs_relative_to_experiment": outputs,
    }
    digest = save(RAW / "manifest.json", encode(manifest), verify)
    data_bytes = disk(CACHE)
    exp_bytes = disk(HERE)
    check(data_bytes + exp_bytes < 70_000_000, "storage")
    print(
        json.dumps(
            {
                "verify": verify,
                "totals": totals,
                "manifest": digest,
                "cache_bytes": data_bytes,
                "experiment_bytes": exp_bytes,
                "elapsed_s": round(perf_counter() - start, 4),
                "post_inventory_s": round(perf_counter() - t0, 4),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="Recompute all results offline without writing")
    mode.add_argument("--pilot", action="store_true", help="Verify prior commitments without new HTTP requests")
    args = cli.parse_args()
    if args.pilot:
        print("requests", len(gate()), "pilot SHA-256", sha(RAW / "pilot.json"))
    else:
        main(args.verify)
