"""Protect final calibration ranks before selecting address quotas."""

import argparse
import json
import platform
import runpy
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E124-address-budget"
E124 = runpy.run_path(str(BASE / "replay.py"))
E120, E115, E113, E110, E108, E107, OLD = (E124[key] for key in ("E120", "E115", "E113", "E110", "E108", "E107", "OLD"))
BUDGET, DENOMINATOR, MINIMUM = (E124[key] for key in ("BUDGET", "DENOMINATOR", "MINIMUM"))
TEST = E124["TEST"]
POLICIES = ("one_rank", "equal_ranks")


def choose(rows, sizes, equal, preserve_equal):
    """Use development replays and final group sizes, without final scores."""
    options = []
    floors = []
    for choices, counts in zip(rows, sizes, strict=True):
        counts = np.asarray(counts)
        minimum = (counts + 1) * equal // DENOMINATOR if preserve_equal else 1
        required = np.maximum(minimum, 1)
        numerator = required * DENOMINATOR
        quota_floor = max(MINIMUM, int(np.max((numerator + counts) // (counts + 1))))
        floors.append(quota_floor)
        costs = {}
        for row in choices:
            quota = row["quota"]
            if quota < quota_floor:
                continue
            rate = max((Fraction(f, n) for f, n in row["counts"] if n), default=Fraction(0))
            excess = max(Fraction(0), rate - Fraction(quota, DENOMINATOR))
            costs[quota] = (excess, -row["hits24"], -row["hits12"], abs(quota - equal))
        options.append(costs)
    selected = E124["select"](options, BUDGET)
    vector = [equal] * len(options) if selected is None else list(selected[1])
    return vector, floors, selected is None


def evaluate_farm(farm, spec, source, flags, previous, controls, reports, arrays, smoke):
    members = spec["members"]
    calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, spec, True)
    groups = E110["groups"](calendar)["half"]
    fit = calendar.year == 2022
    sizes = [[int((known & fit & (groups == group)).sum()) for group in np.unique(groups)] for known in healthy]
    test = np.isin(calendar.year, TEST)
    assert not np.any(test & fit)
    physical = E115["event_rows"](farm, reports, "through_2022", TEST)
    equal = BUDGET // len(members)
    result = {}
    for clock, reviews, minimum in E110["SCORES"]:
        control = previous[clock]
        vectors = {
            name: choose(control["development"], sizes, equal, preserve_equal=name == "equal_ranks")
            for name in POLICIES
        }
        # Freeze every vector before using any 2022 score or evaluating 2023/24.
        candidates = {name: data["quota"] for name, data in control["policies"].items()}
        candidates.update({name: config[0] for name, config in vectors.items()})
        quotas = sorted({quota for vector in candidates.values() for quota in vector})
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        paths = OLD["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        tables = [
            E124["table_of_releases"](path, known & fit, groups, ticks, quotas)
            for path, known in zip(paths, healthy, strict=True)
        ]
        cells = {}
        for name, vector in candidates.items():
            first = np.stack([entry[0][q] for entry, q in zip(tables, vector, strict=True)])
            limit = np.stack([entry[1][q] for entry, q in zip(tables, vector, strict=True)])
            assert sum(vector) == BUDGET
            key = f"{farm}_{clock}_{name}"
            if name in control["policies"]:
                np.testing.assert_array_equal(first, controls[f"{key}_first"])
                np.testing.assert_array_equal(limit, controls[f"{key}_threshold"])
                continue
            _, floors, fallback = vectors[name]
            if not fallback:
                assert all(q >= floor for q, floor in zip(vector, floors, strict=True))
            # Check exact crossing monotonicity for the stronger rule on every calendar role.
            if name == "equal_ranks" and not fallback:
                assert np.all((controls[f"{farm}_{clock}_equal_first"] == 0) | (first > 0))
            if smoke:
                continue
            cell = E124["quality"](
                calendar, members, healthy, forced, physical, first, [row[2] for row in tables], vector
            )
            changes = E120["E119"]["scada_delta"](control["policies"]["equal"]["events"], cell["events"])
            keeps = all(not x["target"]["lost"] for x in changes["forced"].values())
            cell.update(
                {
                    "floors": floors,
                    "fallback": fallback,
                    "changes": changes,
                    "retains": keeps,
                    "observed_pass": not fallback
                    and keeps
                    and cell["criteria"]["attainable"]
                    and cell["criteria"]["observed_risk"],
                }
            )
            # Evaluate oracle overlap only after freezing and evaluating the selected vector.
            cell["in_e124_witnesses"] = any(row["quota"] == vector for row in control["minimum"]["joint_witnesses"])
            cells[name] = cell
            arrays[f"{key}_first"], arrays[f"{key}_threshold"] = first, limit
        result[clock] = cells
    return {"members": members, "final_sizes": sizes, "schedules": result}


def checks():
    E124["checks"]()
    rows = [[{"quota": q, "counts": [[0, 300]], "hits24": 0, "hits12": 0} for q in range(8, 29)] for _ in range(5)]
    count = [[144, 179], [179, 179], [174, 220], [190, 204], [140, 160]]
    assert choose(rows, count, 12, False)[1] == [9, 8, 8, 8, 9]
    assert choose(rows, count, 12, True)[1] == [9, 8, 11, 12, 9]
    assert choose(rows, [[9, 200]] * 5, 12, False)[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    read_json = E124["read_json"]
    prior = read_json(BASE / "results/summary.json")
    specs = read_json(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    result = {"versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    arrays = {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(BASE / "results/paths.npz", allow_pickle=False) as controls,
    ):
        for farm, spec in specs.items():
            result[farm] = evaluate_farm(farm, spec, source, flags, prior[farm], controls, reports, arrays, args.smoke)
            print(f"{farm}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **arrays)


if __name__ == "__main__":
    main()
