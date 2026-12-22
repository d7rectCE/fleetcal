"""E245 public BMRS replay. --verify uses only the existing cache and writes nothing."""

import argparse
import json
from collections import Counter
from time import perf_counter

from factor_cases import group, signatures
from factor_fetch import inventory
from factor_grid import CACHE, CODE, HERE, PROTOCOL, RAW, REPORT, stop
from factor_report import render
from factor_summary import PRIMARY, summarize
from schedule import RIGHTS, check, encode, save, sha, utc


def size(root):
    return sum(f.stat().st_size for f in root.rglob("*") if f.is_file())


def main(verify=False, resume=False):
    started = perf_counter()
    items = inventory(verify)
    check(len(items) == 272, "incomplete inventory")
    replay_start = perf_counter()
    if not verify:
        REPORT.mkdir(exist_ok=True)
    stats = {}
    episodes = {}
    outputs = {}
    times = {}
    for kind in ("new", "previous"):
        stop()
        s = group(kind, items if kind == "new" else None, verify=verify, resume=resume)
        stats[kind], episodes[kind] = summarize(kind)
        outputs["results/" + kind + ".json"] = sha(RAW / (kind + ".json"))
        outputs.update({"results/" + k: v for k, v in s["journals"].items()})
        times[kind] = round(sum(s["timings_s"].values()), 6)
    network = {
        "count": len(items),
        "index_sha256": sha(CACHE / "index.json"),
        "datasets": dict(Counter(x["dataset"] for x in items)),
        "attempts_before_success": sum(len(x["attempts_before_success"]) for x in items),
        "rows": sum(x["rows"] for x in items),
        "raw_bytes": sum(x["raw_bytes"] for x in items),
        "gz_bytes": sum(x["gz_bytes"] for x in items),
        "first_utc": min((x["requested"] for x in items), key=utc),
        "last_utc": max((x["downloaded"] for x in items), key=utc),
    }
    network["elapsed_s"] = (utc(network["last_utc"]) - utc(network["first_utc"])).total_seconds()
    summary = {
        "rights": RIGHTS,
        "primary": PRIMARY,
        "H": 720,
        "rho": 45,
        "quota": "1/2000",
        "network": network,
        "journal_seconds_without_network": times,
        "groups": stats,
    }
    for path, body in (
        (RAW / "episodes.json", encode({"rights": RIGHTS, "groups": episodes})),
        (REPORT / "summary.json", encode(summary)),
        (REPORT / "REPORT.md", render(summary, episodes)),
    ):
        outputs[path.relative_to(HERE).as_posix()] = save(path, body, verify)
    paths = [HERE / f for f in ("factor_summary.py", "factor_report.py", "reproduce.py", "test_factor.py")]
    paths.extend([CODE / "fleetcal/forecast_gap.py", CODE / "fleetcal/annotate_gap.py"])
    sources = signatures() | {p.relative_to(CODE).as_posix(): sha(p) for p in paths}
    manifest = {
        "rights": RIGHTS,
        "protocol": PROTOCOL,
        "cache": network,
        "inputs_relative_to_code": sources,
        "outputs_relative_to_experiment": outputs,
    }
    digest = save(RAW / "manifest.json", encode(manifest), verify)
    total_size = size(HERE) + size(CACHE)
    check(total_size <= 150_000_000, "storage limit")
    print(
        json.dumps(
            {
                "verify": verify,
                "resumed": resume,
                "elapsed_s": perf_counter() - started,
                "after_inventory_s": perf_counter() - replay_start,
                "bytes": total_size,
                "manifest": digest,
                "totals": {
                    key: {
                        "coverage": val["available"],
                        "prefix": val["prefix_per_branch"],
                        "growth": val["growth"],
                        "success": {k: p["reasons"]["success"] for k, p in val["policies"].items()},
                        "verdict": val["verdict"],
                        "unresolved": val["unresolved"],
                    }
                    for key, val in stats.items()
                },
            }
        )
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument(
        "--verify", action="store_true", help="Recompute both cohorts offline and compare the stored files"
    )
    mode.add_argument("--resume", action="store_true", help="Reuse already sealed groups after checking their pins")
    args = cli.parse_args()
    main(args.verify, args.resume)
