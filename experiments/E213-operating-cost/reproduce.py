"""Run or verify the paired E213 replay without changing external inputs."""

import argparse
import csv
import gzip
import io
import json
import platform

import matplotlib
import numpy as np
import pandas as pd
import river
import scipy
from evaluate import (
    CASES,
    DELTAS,
    E170,
    E210,
    FOLLOWUP,
    HERE,
    METHODS,
    PERIODS,
    ROOT,
    SITES,
    Panel,
    deadline_metrics,
    load_panel,
    make_monitors,
    previous_inputs,
    replay_case,
    sha256,
)
from scipy.stats import beta
from summarize import chart, criteria, price_map, report, summarize

SEEDS = (213014, 213114)
FAMILIES = 24
ADDRESSES = ["a", "b"]


def reject(update, address, period, tick):
    try:
        update(address, 0, period=period, tick=tick)
    except ValueError:
        return
    raise AssertionError(f"Accepted invalid observation at {address}, {period}, {tick}")


def synthetic(reference, bits):
    periods, horizon, _ = bits.shape
    clock = np.arange(1, periods * horizon + 1).reshape(periods, horizon)
    return Panel("synthetic", ADDRESSES, reference, clock, {"original": bits}, {})


def pilot():
    for model in make_monitors(ADDRESSES, np.zeros((12, 2), dtype=int), 2, 6, 3).values():
        reject(model.update, "a", 1, 2)
        for tick in range(1, 7):
            model.update("a", 0, period=1, tick=tick)
        reject(model.update, "a", 2, 1)
        for tick in range(1, 7):
            model.update("b", 0, period=1, tick=tick)
        for tick in range(1, 7):
            for name in ADDRESSES:
                reading = model.update(name, 0, period=2, tick=tick)
                if reading.flags or reading.last_flag is not None or reading.alert:
                    raise AssertionError("Quiet synthetic period unexpectedly fired")
        if not model.complete or model.cumulative_alerts:
            raise AssertionError("Quiet synthetic periods failed to close")
        reject(model.update, "a", 3, 1)
    endpoints = [deadline_metrics(delay, 24) for delay in (None, -1, 0, 1, 24, 25)]
    expected = [("none", 25), ("early", 25), ("early", 25), ("timely", 1), ("timely", 24), ("late", 25)]
    if endpoints != expected:
        raise AssertionError("Calendar endpoint logic changed")

    step = np.zeros((2, 240, 2), dtype=int)
    step[:, 36:, 0] = 1
    known, boundaries = replay_case(synthetic(np.zeros((144, 2), dtype=int), step), "original", stride=8)
    known_counts = {m: sum(r["method"] == m and r["first_tick"] is not None for r in known) for m in METHODS}
    if any(known_counts[method] != 2 for method in DELTAS) or boundaries != {0, FOLLOWUP, FOLLOWUP + 1}:
        raise AssertionError(f"Known step or flag boundaries failed: {known_counts}, {boundaries}")

    null = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        totals = dict.fromkeys(METHODS, 0)
        any_release = dict.fromkeys(METHODS, 0)
        for _ in range(FAMILIES):
            reference = rng.binomial(1, 0.15, (60, 2))
            quiet = rng.binomial(1, 0.15, (2, 60, 2))
            paths, _ = replay_case(synthetic(reference, quiet), "original", stride=8)
            for method in METHODS:
                count = sum(r["method"] == method and r["first_tick"] is not None for r in paths)
                totals[method] += count
                any_release[method] += count > 0
        null.append(
            {
                "seed": seed,
                "families": FAMILIES,
                "periods_per_family": 2,
                "addresses": 2,
                "horizon": 60,
                "total_releases": totals,
                "families_with_release": any_release,
                "observed_releases_per_period": {method: count / (2 * FAMILIES) for method, count in totals.items()},
                "conservative_95_ev_per_period": {
                    method: null_ev_interval(count) for method, count in any_release.items()
                },
            }
        )
    return {
        "invalid_transitions_rejected": True,
        "known_step_releases": known_counts,
        "flag_ages_checked": sorted(boundaries),
        "null": null,
    }


def null_ev_interval(positive):
    lower = float(beta.ppf(0.025, positive, FAMILIES + 1 - positive)) if positive else 0.0
    upper = float(beta.ppf(0.975, positive + 1, FAMILIES - positive)) if positive < FAMILIES else 1.0
    return [lower / 2, 2 * upper]


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def csv_bytes(rows):
    with io.StringIO(newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue().encode("utf-8")


def protocol_hash():
    card = (HERE / "README.md").read_text(encoding="utf-8")
    return sha256(card.split("\n## Результат", 1)[0].rstrip().encode("utf-8"))


def source_hashes(metadata):
    raw_dir = E170.parent / "E03-scada-residuals/results"
    files = [
        *(HERE / name for name in ("evaluate.py", "reproduce.py", "summarize.py")),
        E210 / "replay.py",
        E210 / "results/input.json",
        E210 / "results/status.json",
        E170 / "scada_inputs.py",
        ROOT / "uv.lock",
        *(ROOT / "fleetcal" / name for name in ("incidents.py", "live.py", "online.py", "risk.py")),
        raw_dir / "manifest.json",
        *(raw_dir / name for meta in metadata.values() for name in meta["source"]["files"]),
    ]
    return {path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()) for path in files}


def calculate(check):
    previous, e210_status = previous_inputs()
    paths, evidence, metadata = [], [], {}
    for site in SITES:
        panel = load_panel(site, previous[site], e210_status)
        metadata[site] = panel.metadata
        for case in CASES:
            records, _ = replay_case(panel, case, evidence)
            paths.extend(records)
        print(f"E213: {site} finished", flush=True)
    expected_paths = len(SITES) * PERIODS * 5 * len(CASES) * len(METHODS)
    if len(paths) != expected_paths:
        raise AssertionError(f"Expected {expected_paths} address-policy paths, got {len(paths)}")
    rows, workload = summarize(paths)
    price = price_map(rows)
    output = {
        "results/input.json": json_bytes(metadata),
        "results/pilot.json": json_bytes(check),
        "results/paths.csv": csv_bytes(paths),
        "results/decisions.csv.gz": gzip.compress(csv_bytes(evidence), mtime=0),
        "report/summary.csv": csv_bytes(rows),
        "report/workload.csv": csv_bytes(workload),
        "report/price-map.csv": csv_bytes(price),
        "report/comparison.png": chart(rows),
        "report/REPORT.md": report(rows, workload, price, metadata, check),
    }
    output["results/status.json"] = json_bytes(
        {
            "state": "complete",
            "protocol_sha256": protocol_hash(),
            "inputs": source_hashes(metadata),
            "versions": {
                "python": platform.python_version(),
                "river": river.__version__,
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "pandas": pd.__version__,
                "matplotlib": matplotlib.__version__,
            },
            "counts": {
                "paths": len(paths),
                "eligible_decision_rows": len(evidence),
                "summary": len(rows),
                "price_intervals_and_points": len(price),
            },
            "criteria": criteria(rows),
            "outputs": {name: sha256(value) for name, value in output.items()},
        }
    )
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true", help="run the three technical pilot configurations only")
    mode.add_argument("--verify", action="store_true", help="reproduce and compare all files without writing")
    args = cli.parse_args()
    if river.__version__ != "0.26.1":
        raise ValueError(f"River 0.26.1 is required, found {river.__version__}")
    check = pilot()
    if args.pilot:
        print(json_bytes(check).decode("utf-8"), end="")
        return
    output = calculate(check)
    if args.verify:
        changed = [
            name
            for name, content in output.items()
            if not (HERE / name).is_file() or (HERE / name).read_bytes() != content
        ]
        if changed:
            raise SystemExit("E213 verification failed: " + ", ".join(changed))
        print(f"E213 verified {len(output)} byte-identical artifacts, including the manifest")
        return
    for name, content in output.items():
        target = HERE / name
        target.parent.mkdir(exist_ok=True, parents=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_bytes(content)
        temporary.replace(target)
    print(f"E213: wrote {len(output)} artifacts, including the manifest")


if __name__ == "__main__":
    main()
