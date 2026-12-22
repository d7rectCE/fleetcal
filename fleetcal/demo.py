"""Replay the frozen E210 inputs or export them as real JSONL service requests."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import asdict
from importlib.resources import files
from pathlib import Path

import numpy as np

from fleetcal.live import LiveFleet

MODES = ("flags+96", "flags+0", "standalone")
CASES = ("original", "moderate", "strong")
SITES = ("Kelmarsh", "Penmanshiel")


def _text(name):
    return files("fleetcal").joinpath(name).read_text(encoding="utf-8")


def panels():
    return json.loads(_text("live_scada.json"))["panels"]


def plan(panel, mode, *, resample=0, block=24):
    refs = {a: list(map(int, v)) for a, v in panel["references"].items()}
    options = {
        "detectors": ["adwin", "ddm", "ph"],
        "mode": "standalone" if mode == "standalone" else "flags",
        "periods": len(panel["clocks"]),
        "horizon": len(panel["clocks"][0]),
        "stride": 24,
        "delta": 0.0,
        "followup": 96 if mode == "flags+96" else 0,
        "decision": "risk",
        "references": refs,
        "fleet_budget": 0.05,
        "fdr": 0.05,
    }
    if resample:
        options["calibration_periods"] = block_replay(refs, resample, block)
        options["bank_basis"] = "empirical"
    return options


def block_replay(refs, n, block):
    """Circular block bootstrap of the frozen reference. Descriptive ranks only."""
    x = np.array(list(refs.values()), dtype=np.int8)
    width = x.shape[1]
    if not 1 <= block <= width or n < 1:
        raise ValueError("the block must fit in the reference and the bank size must be positive")
    rng = np.random.default_rng(210217)
    starts = rng.integers(0, width, (n, (width + block - 1) // block, 1))
    idx = ((starts + np.arange(block)) % width).reshape(n, -1)[:, :width]
    # One calendar for all addresses. Preserve cross-sectional relationships.
    return {key: x[i, idx].tolist() for i, key in enumerate(refs)}


def events(panel, case):
    for p, (clock, data) in enumerate(zip(panel["clocks"], panel["cases"][case], strict=True), 1):
        for t, (when, bits) in enumerate(zip(clock, zip(*data, strict=True), strict=True), 1):
            for address, bit in zip(panel["addresses"], bits, strict=True):
                yield {
                    "event_id": f"{address}/{case}/{when}",
                    "address": address,
                    "period": p,
                    "tick": t,
                    "loss": int(bit),
                }


def replay(site, panel, case, mode, **opts):
    monitor = LiveFleet(**plan(panel, mode, **opts))
    rows = []
    for event in events(panel, case):
        event.pop("event_id")
        row = monitor.update(**event)
        if row.flags or row.alert:
            rows.append(asdict(row))
    if not monitor.complete:
        raise ValueError("incomplete replay")
    return {
        "site": site,
        "case": case,
        "mode": mode,
        "periods": len(panel["clocks"]),
        "horizon": len(panel["clocks"][0]),
        "addresses": panel["addresses"],
        "clocks": panel["clocks"],
        "rows": rows,
    }


def describe(dataset):
    rows = dataset["rows"]
    counts = Counter(name for r in rows for name in r["flags"])
    alerted = [r for r in rows if r["alert"]]
    return {
        "site": dataset["site"],
        "case": dataset["case"],
        "mode": dataset["mode"],
        "observations": dataset["horizon"] * len(dataset["addresses"]) * dataset["periods"],
        "raw_flags": dict(sorted(counts.items())),
        "flagged_ticks": sum(bool(r["flags"]) for r in rows),
        "alerts": len(alerted),
        "first_alerts": [
            {k: r[k] for k in ("period", "address", "tick", "last_flag", "p_value", "level")} for r in alerted
        ],
    }


def export(folder, panel, case, mode, **opts):
    settings = plan(panel, mode, **opts)
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "plan.json").write_text(json.dumps(settings, allow_nan=False) + "\n", encoding="utf-8")
    with (folder / "events.jsonl").open("x", encoding="utf-8", newline="\n") as out:
        for record in events(panel, case):
            out.write(json.dumps(record, separators=(",", ":")) + "\n")


def save_view(path, all_panels):
    template = _text("live_view.html")
    if template.count("__FLEETCAL_TRACE__") != 1:
        raise ValueError("invalid view template")
    trace = {"sets": [replay(site, all_panels[site], case, mode) for site in SITES for case in CASES for mode in MODES]}
    encoded = json.dumps(trace, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    html = template.replace("__FLEETCAL_TRACE__", encoded).encode()
    if path.exists():
        if path.read_bytes().replace(b"\r\n", b"\n") != html:
            raise ValueError("destination differs, choose a new HTML path")
    else:
        with path.open("xb") as f:
            f.write(html)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--site", choices=SITES)
    cli.add_argument("--case", choices=CASES)
    cli.add_argument("--mode", choices=MODES)
    cli.add_argument("--resample", type=int, default=0, help="include N descriptive circular bootstrap periods")
    cli.add_argument("--block", type=int, help="bootstrap block length in observations (default 24)")
    view = cli.add_mutually_exclusive_group()
    view.add_argument("--export", type=Path, help="write plan.json and events.jsonl to a new directory")
    view.add_argument("--html", type=Path, help="write or verify a standalone HTML comparison of all E210 modes")
    view.add_argument("--trace", action="store_true", help="emit all flag and release readings as JSONL")
    args = cli.parse_args(argv)
    if args.html and (args.site or args.case or args.mode or args.resample or args.block is not None):
        cli.error("--html runs all sites, cases and modes without resampling")
    if args.resample < 0 or (args.block is not None and not args.resample):
        cli.error("set --resample to a positive size when using --block")
    data = panels()
    site = args.site or SITES[0]
    panel = data[site]
    case = args.case or CASES[0]
    mode = args.mode or MODES[0]
    opts = {"resample": args.resample, "block": 24 if args.block is None else args.block}
    try:
        if args.html:
            save_view(args.html, data)
        elif args.export:
            export(args.export, panel, case, mode, **opts)
        else:
            dataset = replay(site, panel, case, mode, **opts)
            if args.trace:
                for row in dataset["rows"]:
                    print(json.dumps(row, allow_nan=False))
            else:
                print(json.dumps(describe(dataset), indent=2, allow_nan=False))
    except (OSError, ValueError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
