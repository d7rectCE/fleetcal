"""Replay a fallback rule and calibrate its complete transformed paths."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "E129-wind-conditional-banks"
E129 = runpy.run_path(str(PREVIOUS / "replay.py"))
E128, E127, E124, E122, E120, E115, E113, E110, E108, E107, E116 = (
    E129[k] for k in ("E128", "E127", "E124", "E122", "E120", "E115", "E113", "E110", "E108", "E107", "E116")
)


def route(preferred, fallback):
    return np.where(np.isfinite(preferred), preferred, fallback)


def recalibrate(paths, offset, role, groups, ticks, divisor):
    available = np.isfinite(offset)
    # Exclude no data from the fixed bank: an unavailable path has score -infinity.
    adjusted = paths - offset[..., None]
    first, cutoff, rows = E128["fit"](adjusted, role, groups, ticks, divisor)
    effective = np.full(offset.shape, np.inf)
    np.add(offset, cutoff, out=effective, where=available)
    # The monitor compares the transformed scores. Near ties can differ from
    # comparing the raw score to a threshold reconstructed by floating-point addition.
    np.testing.assert_array_equal(first, E127["first_crossing"](adjusted, cutoff, ticks))
    return (first, effective, rows), cutoff


def checks():
    E129["checks"]()
    offset = route(np.array([[2.0, np.inf, np.inf]]), np.array([[3.0, 3.0, np.inf]]))
    path = np.array([[[3.0], [4.0], [99.0]]])
    fitted, _ = recalibrate(path, offset, np.array([[True, False, False]]), np.zeros(3, int), np.array([1]), 2)
    np.testing.assert_array_equal(fitted[0], [[0, 0, 0]])
    path[0, 1, 0] = 4.25
    fitted, _ = recalibrate(path, offset, np.array([[True, False, False]]), np.zeros(3, int), np.array([1]), 2)
    np.testing.assert_array_equal(fitted[0], [[0, 1, 0]])
    assert np.isinf(fitted[1][0, -1])


def compare(paths, calendar, healthy, forced, members, events, years, ticks, cases):
    cells = {
        key: E129["audit_cell"](paths, calendar, members, healthy, forced, events, years, ticks, fitted)
        for key, fitted in cases.items()
    }
    comparisons = {}
    for key in ("fallback", "recalibrated"):
        cell = cells[key]
        changes = {
            prior: E120["E119"]["scada_delta"](cells[prior]["events"], cell["events"])
            for prior in ("wind_intersection", "half")
        }
        wanted = [row for row in cell["coverage"]["events"] if row["kind"] == "forced"]
        attained = cell["risk"]["criteria"]["within_risk"]
        covered = bool(wanted) and all(row["available"]["24"] for row in wanted)
        retains = all(not row["target"]["lost"] for row in changes["wind_intersection"]["forced"].values())
        full_normal = not any(cell["coverage"]["normal_unavailable"])
        comparisons[key] = {
            "changes": changes,
            "all_normal_supported": full_normal,
            "all_goals_covered_24h": covered,
            "observed_pass": attained and full_normal and covered and retains,
        }
    return cells, comparisons


def replay(farm, data, fold, wind, prior, saved, smoke):
    members, calendar, losses, healthy, forced, events = data
    earlier, later, years = E129["FOLDS"][fold]
    early = calendar.year == earlier
    second = calendar.year == later
    test = np.isin(calendar.year, years)
    assert not np.any((early & second) | (test & (early | second)))
    context = E129["wind_categories"](wind)
    groups = E110["groups"](calendar)["all"]
    divisor = 20 * len(members)
    schedules = {}
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        path = E122["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        yearly_left = E128["fit"](path, healthy & early, groups, ticks, divisor)
        yearly_right = E128["fit"](path, healthy & second, groups, ticks, divisor)
        all_banks = E127["intersection"](path, yearly_left, yearly_right, ticks)
        wind_left = E129["conditional_bank"](path, healthy & early, context, ticks, divisor)
        wind_right = E129["conditional_bank"](path, healthy & second, context, ticks, divisor)
        winds = E127["intersection"](path, wind_left, wind_right, ticks)
        key = f"{farm}_{fold}_{clock}"
        half = tuple(prior[f"{key}_half_{field}"] for field in ("first", "threshold"))
        if smoke:
            np.testing.assert_array_equal(E127["first_crossing"](path, half[1], ticks), half[0])
        for label, control in (("all", all_banks), ("wind_intersection", winds)):
            for j, field in enumerate(("first", "threshold")):
                np.testing.assert_array_equal(control[j], prior[f"{key}_{label}_{field}"])
        simple_limit = route(winds[1], all_banks[1])
        simple = E127["first_crossing"](path, simple_limit, ticks)
        branches = np.isfinite(winds[1])
        np.testing.assert_array_equal(simple, np.where(branches, winds[0], all_banks[0]))
        offset = route(wind_left[1], yearly_left[1])
        calibrated, cutoff = recalibrate(path, offset, healthy & second, groups, ticks, divisor)
        if smoke:
            continue
        cases = {
            "all": all_banks,
            "half": (*half, []),
            "wind_intersection": winds,
            "fallback": (simple, simple_limit, []),
            "recalibrated": calibrated,
        }
        cells, comparisons = compare(path, calendar, healthy, forced, members, events, years, ticks, cases)
        schedules[clock] = {
            "policies": cells,
            "comparisons": comparisons,
            "test_days_using_reserve": ((~branches) & test).sum(axis=1).tolist(),
        }
        for label in ("fallback", "recalibrated"):
            first, threshold, _ = cases[label]
            saved[f"{key}_{label}_first"] = first
            saved[f"{key}_{label}_threshold"] = threshold
        saved[f"{key}_offset"], saved[f"{key}_residual_threshold"] = offset, cutoff
    return schedules


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    load = E124["read_json"]
    specs = load(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    weather = HERE.parent / "E109-scada-wind-scale/results/paths.npz"
    result, saved = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(E116 / "paths.npz", allow_pickle=False) as others,
        np.load(weather, allow_pickle=False) as winds,
        np.load(PREVIOUS / "results/paths.npz", allow_pickle=False) as prior,
    ):
        for farm, members, calendar, losses, healthy, forced, events in E128["farms"](
            specs, reports, source, status, others
        ):
            if farm == "Penmanshiel_other":
                wind = E129["additional_wind"](members, calendar)
            else:
                np.testing.assert_array_equal(winds[f"{farm}_calendar"][: len(calendar)], calendar.asi8)
                wind = winds[f"{farm}_lagged_wind"][:, : len(calendar), 0, 0]
            data = members, calendar, losses, healthy, forced, events
            output = {"early": replay(farm, data, "early", wind, prior, saved, args.smoke)}
            if farm != "Penmanshiel_other":
                calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, status)
                np.testing.assert_array_equal(winds[f"{farm}_calendar"], calendar.asi8)
                late = E115["event_rows"](farm, reports, "through_2022", E129["FOLDS"]["late"][2])
                data = members, calendar, losses, healthy, forced, late
                output["late"] = replay(
                    farm, data, "late", winds[f"{farm}_lagged_wind"][:, :, 0, 0], prior, saved, args.smoke
                )
            result[farm] = {"members": members, "folds": output}
            print(f"{farm}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()
