"""Reproduce the registered E232 archive and paired-stress tables."""

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from importlib import import_module
from importlib.metadata import version
from itertools import pairwise
from pathlib import Path

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[variable] = "1"
os.environ["NUMBA_CACHE_DIR"] = str(Path(__file__).resolve().with_name("__pycache__") / "numba")

import numpy as np

from fleetcal.block_flags import BlockFlags
from fleetcal.block_tail import tail
from fleetcal.demo import panels

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = ROOT.parent
CODE = EXPERIMENTS.parent
ARCHIVE = CODE.parent / "tmp" / "production-holdout" / "siemens-aoi-99jzmh9658-v1.zip"
SCADA = CODE / "fleetcal" / "live_scada.json"
SCADA_METADATA = EXPERIMENTS / "E210-live-scada" / "results" / "input.json"
SIEMENS = EXPERIMENTS / "E207-siemens-paired" / "reproduce.py"
ENGINE = EXPERIMENTS / "E231-block-check" / "block_engine.py"
PROTOCOL_SHA = "ae462d6ce967c6659307e8051c8d6860726053d921a6b949b8f48ee39ad91a56"
HORIZON, ONSET, DEADLINE = 720, 241, 432
SEEDS = (23201, 23202)
DETECTORS = ("adwin", "ddm", "ph", "or")
POLICIES = [f"{mode}.{detector}" for mode in ("raw", "strict", "confirm") for detector in DETECTORS] + ["mean"]


@dataclass(frozen=True)
class PathPair:
    source: str
    address: str
    period: int
    reference: list[int]
    query: list[int]
    calendar: dict


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def scada_paths():
    metadata = json.loads(SCADA_METADATA.read_bytes())
    paths = []
    for site, panel in panels().items():
        for period, (clock, columns) in enumerate(zip(panel["clocks"], panel["cases"]["original"], strict=True), 1):
            hours = [datetime.fromisoformat(time) for time in clock]
            assert all(a < b for a, b in pairwise(hours))
            span = (hours[-1] - hours[0]).total_seconds() // 3600 + 1
            missing = int(span) - HORIZON
            period_metadata = metadata[site]["periods"][period - 1]
            assert (clock[0], clock[-1], missing) == (
                period_metadata["first_fact"],
                period_metadata["close"],
                period_metadata["missing_hours"],
            )
            for address, query in zip(panel["addresses"], columns, strict=True):
                paths.append(
                    PathPair(
                        site,
                        address,
                        period,
                        list(map(int, panel["references"][address])),
                        list(map(int, query)),
                        {
                            "reference": metadata[site]["reference"],
                            "first_fact": clock[0],
                            "last_fact": clock[-1],
                            "missing_hours": missing,
                            "stress_onset_fact": clock[ONSET - 1],
                            "stress_deadline_fact": clock[DEADLINE - 1],
                        },
                    )
                )
    return paths


def siemens_bits(module, model, groups):
    prediction = module.predict(model, groups)
    starts = np.r_[0, prediction.sizes.cumsum()[:-1]]
    errors = (prediction.probability >= 0.5) != prediction.labels
    bits = np.logical_or.reduceat(errors, starts).astype(int).tolist()
    summary = {
        "first_fact": groups[0].timestamp,
        "last_fact": groups[-1].timestamp,
        "groups": len(groups),
        "label_0": int((prediction.labels == 0).sum()),
        "label_1": int((prediction.labels == 1).sum()),
        "row_errors": int(errors.sum()),
    }
    return bits, summary


def siemens_paths():
    module = load_module("e232_siemens_loader", SIEMENS)
    groups = module.load(ARCHIVE)
    paths = []
    for address in module.ADDRESSES:
        train, ref, query = (groups[role][address] for role in ("train", "reference", "test"))
        model = module.fit(train, len(module.FEATURES))
        reference, reference_dates = siemens_bits(module, model, ref)
        test, test_dates = siemens_bits(module, model, query)
        paths.append(
            PathPair(
                "Siemens AOI",
                address,
                1,
                reference,
                test,
                {
                    "reference": reference_dates,
                    "test": test_dates,
                    "stress_onset_fact": query[ONSET - 1].timestamp,
                    "stress_deadline_fact": query[DEADLINE - 1].timestamp,
                },
            )
        )
    return paths


def stress(query, rng):
    mask = rng.integers(0, 17, size=HORIZON - ONSET + 1) < 6
    post = np.maximum(query[ONSET - 1 :], mask).astype(int).tolist()
    return list(query[: ONSET - 1]) + post


def first_times(result):
    return {
        **{f"raw.{name}": next(iter(result["flags"][name]), None) for name in DETECTORS},
        **{f"{mode}.{name}": result[mode][name] for mode in ("strict", "confirm") for name in DETECTORS},
        "mean": result["mean"],
    }


def timely(tick):
    return tick is not None and ONSET <= tick <= DEADLINE


def summarize(records):
    sources = defaultdict(list)
    for record in records:
        sources[record["source"]].append(record)
    output = {}
    for source, rows in sources.items():
        original = {policy: sum(row["original"]["first"][policy] is not None for row in rows) for policy in POLICIES}
        source_summary = {
            "paths": len(rows),
            "original_first": original,
            "original_flags": {name: sum(len(row["original"]["flags"][name]) for row in rows) for name in DETECTORS},
            "native_deterioration_annotations": None,
            "stress": {},
        }
        for seed in SEEDS:
            seed_rows = [row["stress"][str(seed)] for row in rows]
            methods = {}
            for policy in POLICIES:
                first = [event["first"][policy] for event in seed_rows]
                matched = [timely(tick) for tick in first]
                original_hits = [timely(row["original"]["first"][policy]) for row in rows]
                methods[policy] = {
                    "timely": sum(matched),
                    "new_timely": sum(hit and not old for hit, old in zip(matched, original_hits, strict=True)),
                    "lost_timely": sum(old and not hit for hit, old in zip(matched, original_hits, strict=True)),
                    "early": sum(tick is not None and tick < ONSET for tick in first),
                    "late": sum(tick is not None and tick > DEADLINE for tick in first),
                    "absent": first.count(None),
                    "missed_deadline": len(first) - sum(matched),
                    "flagless_paths": sum(not event["flags"][policy.rsplit(".", 1)[-1]] for event in seed_rows)
                    if policy != "mean"
                    else None,
                    "timely_delays": [tick - ONSET for tick, hit in zip(first, matched, strict=True) if hit],
                    "penalized_delay_sum": sum(
                        tick - ONSET if hit else DEADLINE - ONSET + 1 for tick, hit in zip(first, matched, strict=True)
                    ),
                }
            confirm = methods["confirm.or"]
            original_raw = original["raw.or"]
            source_summary["stress"][str(seed)] = {
                "new_errors": sum(event["new_errors"] for event in seed_rows),
                "flags": {name: sum(len(event["flags"][name]) for event in seed_rows) for name in DETECTORS},
                "policies": methods,
                "screen": {
                    "timely_80_percent": 5 * confirm["timely"] >= 4 * len(rows),
                    "new_timely": confirm["new_timely"] >= 1,
                    "original_workload_halved": 2 * original["confirm.or"] <= original_raw if original_raw else None,
                },
            }
        output[source] = source_summary
    return output


def calculate(evaluate):
    protocol = (ROOT / "README.md").read_text(encoding="utf-8").split("<!-- end-protocol -->", 1)[0].encode("utf-8")
    if hashlib.sha256(protocol).hexdigest() != PROTOCOL_SHA:
        raise ValueError("the protocol preceding the archive run has changed")
    paths = sorted([*scada_paths(), *siemens_paths()], key=lambda p: (p.source, p.period, p.address))
    generators = {seed: np.random.Generator(np.random.PCG64(seed)) for seed in SEEDS}
    records = []
    for path in paths:
        assert len(path.reference) == len(path.query) == HORIZON
        assert set(path.reference + path.query) <= {0, 1}
        original = evaluate(path.reference, path.query)
        record = {
            "source": path.source,
            "address": path.address,
            "period": path.period,
            "calendar": path.calendar,
            "reference_errors": sum(path.reference),
            "original_errors": sum(path.query),
            "original_errors_at_241_to_432": sum(path.query[ONSET - 1 : DEADLINE]),
            "original": {"first": first_times(original), "flags": original["flags"]},
            "stress": {},
        }
        for seed, generator in generators.items():
            changed = stress(path.query, generator)
            assert changed[: ONSET - 1] == path.query[: ONSET - 1]
            assert all(a <= b for a, b in zip(path.query, changed, strict=True))
            result = evaluate(path.reference, changed)
            record["stress"][str(seed)] = {
                "first": first_times(result),
                "flags": result["flags"],
                "new_errors": sum(changed) - sum(path.query),
                "new_errors_at_241_to_432": sum(changed[ONSET - 1 : DEADLINE])
                - record["original_errors_at_241_to_432"],
            }
        records.append(record)
    summary = summarize(records)
    gates = [
        value for site in summary.values() for cell in site["stress"].values() for value in cell["screen"].values()
    ]
    tracked = [
        SCADA,
        SCADA_METADATA,
        SIEMENS,
        ARCHIVE,
        ENGINE,
        ROOT / "run.py",
        CODE / "fleetcal" / "block_tail.py",
        CODE / "fleetcal" / "block_flags.py",
        CODE / "fleetcal" / "native.py",
    ]
    return {
        "design": {
            "horizon": HORIZON,
            "onset": ONSET,
            "deadline": DEADLINE,
            "quota": "1/2000",
            "block": 1,
            "periods_per_path": 1,
            "confirm_every": 24,
            "seeds": SEEDS,
        },
        "versions": {
            "python": sys.version.split()[0],
            "numpy": version("numpy"),
            "river": version("river"),
            "scipy": version("scipy"),
        },
        "protocol_sha256": PROTOCOL_SHA,
        "input_sha256": {file.relative_to(CODE.parent).as_posix(): sha(file) for file in tracked},
        "screen": "failed" if False in gates else "unresolved" if None in gates else "passed",
        "summary": summary,
        "records": records,
    }


def pilot(evaluate):
    reference = [1] * 36 + [0] * 684
    fixtures = {
        "no_flags": [0] * HORIZON,
        "known_ph": [0] * 144 + [1] * 9 + [0] * 567,
        "step": [0] * 240 + [1] * 480,
    }
    refs = {"target": reference, **{f"unused-{i}": [0] * HORIZON for i in range(99)}}
    for query in fixtures.values():
        expected = evaluate(reference, query)
        assert expected["mean"] == (HORIZON if tail(reference + query, HORIZON) <= Fraction(1, 2000) else None)
        for mode, interval in (("strict", None), ("confirm", 24)):
            monitor = BlockFlags(refs, confirm_every=interval)
            first = None
            flags = {name: [] for name in DETECTORS}
            for tick, value in enumerate(query, 1):
                for row in monitor.update((value, *([0] * 99)), period=1, tick=tick):
                    assert row["address"] == "target"
                    if row["flags"]:
                        for name in (*row["flags"], "or"):
                            flags[name].append(tick)
                    if row["alert"]:
                        assert first is None
                        first = tick
            assert flags == expected["flags"]
            assert first == expected[mode]["or"]
            assert monitor.complete
    assert evaluate(reference, fixtures["known_ph"])["strict"]["or"] == 153
    return {"fixtures": list(fixtures), "status": "passed"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--pilot", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    sys.path.insert(0, str(ENGINE.parent))
    engine = import_module("block_engine")
    if args.pilot:
        print(json.dumps(pilot(engine.evaluate)))
        return
    data = calculate(engine.evaluate)
    encoded = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8") + b"\n"
    output = ROOT / "results" / "summary.json"
    if args.verify:
        if encoded != output.read_bytes():
            raise SystemExit("E232 JSON differs from saved result")
        print("E232 JSON verified")
    else:
        output.parent.mkdir(exist_ok=True)
        with output.open("xb") as file:
            file.write(encoded)
        print(json.dumps({"screen": data["screen"], "paths": len(data["records"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
