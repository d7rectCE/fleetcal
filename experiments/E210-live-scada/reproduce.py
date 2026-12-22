"""Reproduce E210 entirely from local inputs, or verify its saved bytes."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import platform
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import river
import scipy
from replay import CASES, E170, HERE, LIVE, ROOT, SITES, live_monitors, load_panel, replay_case
from reporting import chart, report, scores, timely
from scipy.stats import beta

PILOT_SEEDS = (210014, 210114)
PILOT_FAMILIES = 24
ADDRESSES = ["a", "b"]


def must_reject(action, *args, **kwargs):
    try:
        action(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError("Unexpected update accepted")


def pilot_period_boundary():
    modes = live_monitors(ADDRESSES, np.zeros((12, 2), dtype=int), 2, 6, 3)
    for model in modes.values():
        must_reject(model.update, "a", 0, period=1, tick=2)
        for tick in range(1, 7):
            model.update("a", 0, period=1, tick=tick)
        must_reject(model.update, "a", 0, period=2, tick=1)
        for tick in range(1, 7):
            model.update("b", 0, period=1, tick=tick)
        for tick in range(1, 7):
            for name in ADDRESSES:
                row = model.update(name, 0, period=2, tick=tick)
                if row.flags or row.last_flag is not None or row.alert:
                    raise AssertionError("Quiet synthetic period unexpectedly fired")
        if not model.complete or model.cumulative_alerts:
            raise AssertionError("Incorrect quiet pilot closure")
        must_reject(model.update, "a", 0, period=3, tick=1)
    if [timely(d, 24) for d in (None, -1, 0, 1, 24, 25)] != [False, False, False, True, True, False]:
        raise AssertionError("Calendar endpoint logic changed")


def pilot_family(reference, data):
    periods, horizon, _ = data.shape
    models = live_monitors(ADDRESSES, reference, periods, horizon, 8)
    releases = dict.fromkeys(LIVE, 0)
    flags = 0
    for period, path in enumerate(data.tolist(), start=1):
        track = {a: None for a in ADDRESSES}
        for tick, observations in enumerate(path, start=1):
            for name, value in zip(ADDRESSES, observations, strict=True):
                current = {m: model.update(name, value, period=period, tick=tick) for m, model in models.items()}
                if current["standalone"].flags:
                    flags += 1
                    track[name] = tick
                    if len({r.p_value for r in current.values()}) != 1:
                        raise AssertionError("The same flag tick yielded different risk p-values")
                if current["flags+96"].alert and (track[name] is None or tick - track[name] > 96):
                    raise AssertionError("Follow-up alert without a recent flag")
                if current["flags+0"].alert and not current["flags+0"].flags:
                    raise AssertionError("Immediate alert without a flag")
                for method, row in current.items():
                    releases[method] += row.alert
    for method, model in models.items():
        if not model.complete or model.cumulative_alerts != releases[method]:
            raise AssertionError("Family closure inconsistent with release ledger")
    return releases, flags


def pilot():
    pilot_period_boundary()
    shift_data = np.zeros((2, 144, 2), dtype=int)
    shift_data[:, 36:, 0] = 1
    shift, flags = pilot_family(np.zeros((144, 2), dtype=int), shift_data)
    if not flags or shift["flags+96"] != 2 or shift["standalone"] != 2:
        raise AssertionError(f"Known step failed: {shift}, flags={flags}")
    out = []
    for seed in PILOT_SEEDS:
        rng = np.random.default_rng(seed)
        counts = dict.fromkeys(LIVE, 0)
        for _ in range(PILOT_FAMILIES):
            reference = rng.binomial(1, 0.15, (60, 2))
            data = rng.binomial(1, 0.15, (2, 60, 2))
            releases, _ = pilot_family(reference, data)
            for method, count in releases.items():
                counts[method] += count > 0
        out.append(
            {
                "seed": seed,
                "families": PILOT_FAMILIES,
                "family_with_alert": counts,
                "upper_95_probability_any_alert": {
                    method: float(beta.ppf(0.95, k + 1, PILOT_FAMILIES - k)) if k < PILOT_FAMILIES else 1.0
                    for method, k in counts.items()
                },
            }
        )
    return {
        "invalid_transitions_rejected": True,
        "synthetic_step_flags": flags,
        "synthetic_step_alerts": shift,
        "null": out,
    }


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def csv_bytes(rows):
    with io.StringIO(newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue().encode("utf-8")


def protocol_hash():
    raw = (HERE / "README.md").read_text(encoding="utf-8")
    return sha256(raw.split("\n## Результат", 1)[0].rstrip().encode("utf-8"))


def sources(metadata):
    code = [HERE / name for name in ("reproduce.py", "replay.py", "reporting.py")]
    dependencies = [
        E170 / "scada_inputs.py",
        ROOT / "uv.lock",
        *(ROOT / "fleetcal" / name for name in ("incidents.py", "live.py", "online.py", "risk.py")),
    ]
    raw_dir = E170.parent / "E03-scada-residuals" / "results"
    raw = [
        raw_dir / "manifest.json",
        *(raw_dir / name for meta in metadata.values() for name in meta["source"]["files"]),
    ]
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()) for p in (*code, *dependencies, *raw)}


def calculate(check):
    events, paths, metadata = [], [], {}
    for site in SITES:
        panel = load_panel(site)
        metadata[site] = panel.metadata
        for case in CASES:
            paths.extend(replay_case(panel, case, events))
    summary, workload = scores(paths)
    output = {
        "results/input.json": json_bytes(metadata),
        "results/pilot.json": json_bytes(check),
        "results/paths.csv": csv_bytes(paths),
        "results/decisions.csv.gz": gzip.compress(csv_bytes(events), mtime=0),
        "report/summary.csv": csv_bytes(summary),
        "report/workload.csv": csv_bytes(workload),
        "report/comparison.png": chart(summary, workload),
        "report/REPORT.md": report(summary, workload, metadata, check),
    }
    manifest = {
        "state": "complete",
        "protocol_sha256": protocol_hash(),
        "inputs": sources(metadata),
        "versions": {
            "python": platform.python_version(),
            "river": river.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "counts": {"paths": len(paths), "diagnostic_rows": len(events)},
        "outputs": {name: sha256(value) for name, value in output.items()},
    }
    output["results/status.json"] = json_bytes(manifest)
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true", help="run only the small synthetic technical pilot")
    mode.add_argument("--verify", action="store_true", help="recompute and compare every output without writing")
    args = cli.parse_args()
    if river.__version__ != "0.26.1":
        raise ValueError(f"River 0.26.1 is required, found {river.__version__}")
    check = pilot()
    if args.pilot:
        print(json_bytes(check).decode("utf-8"), end="")
        return

    output = calculate(check)
    if args.verify:
        missing_or_changed = [name for name, data in output.items() if not same_file(HERE / name, data)]
        if missing_or_changed:
            raise SystemExit("Verification failed: " + ", ".join(missing_or_changed))
        print(f"E210 verified {len(output)} byte-identical artifacts, including the manifest")
        return
    for name, data in output.items():
        target = HERE / name
        target.parent.mkdir(exist_ok=True, parents=True)
        scratch = target.with_suffix(target.suffix + ".tmp")
        scratch.write_bytes(data)
        scratch.replace(target)
    print(f"E210: wrote {len(output)} artifacts, including the manifest")


def same_file(path: Path, data: bytes) -> bool:
    return path.is_file() and sha256(path.read_bytes()) == sha256(data)


if __name__ == "__main__":
    main()
