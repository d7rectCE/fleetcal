"""Audit the frozen fallback on its selected role and replay conditional banks."""

import argparse
import json
import math
import runpy
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E130-conditional-fallback"
E130 = runpy.run_path(str(SOURCE / "replay.py"))
E129, E128, E127, E124, E122, E120, E115, E113, E110, E108, E107, E116 = (
    E130[k] for k in ("E129", "E128", "E127", "E124", "E122", "E120", "E115", "E113", "E110", "E108", "E107", "E116")
)


def upper_bound(false, count, delta):
    if count == 0:
        return None
    if false == count:
        return 1.0
    return float(beta.ppf(1 - delta, false + 1, count - false))


def local_audit(release, eligible, members, divisor):
    false = (eligible & (release > 0)).sum(axis=1)
    counts = eligible.sum(axis=1)
    return [
        {
            "address": member,
            "n": int(n),
            "false": int(f),
            "upper_individual": upper_bound(f, n, 0.05),
            "upper_joint": upper_bound(f, n, 0.05 / len(members)),
            "observed_within": bool(f * divisor <= n) if n else None,
        }
        for member, f, n in zip(members, false, counts, strict=True)
    ]


def route_audit(releases, healthy, forced, reserve, calendar, years, members, divisor):
    report = {}
    for year in (*years, "pooled"):
        scope = np.isin(calendar.year, years) if year == "pooled" else calendar.year == year
        normal = healthy & scope
        shared = healthy.all(axis=0) & scope
        mixed = forced.any(axis=0) & healthy.any(axis=0) & scope
        roles = {}
        for name, route in (("wind", ~reserve), ("reserve", reserve)):
            part = normal & route
            roles[name] = {
                "local": local_audit(releases, part, members, divisor),
                "local_mixed": local_audit(releases, part & mixed, members, divisor),
                "global_count": int(((releases > 0) & part & shared).sum()),
                "mixed_count": int(((releases > 0) & part & mixed).sum()),
            }
        report[str(year)] = {"shared_days": int(shared.sum()), "mixed_days": int(mixed.sum()), "roles": roles}
    return report


def assess(farm, data, fold, wind, controls, saved, smoke):
    members, calendar, losses, healthy, forced, events = data
    earlier, later, years = E129["FOLDS"][fold]
    early, second = calendar.year == earlier, calendar.year == later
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
        wind_left = E129["conditional_bank"](path, healthy & early, context, ticks, divisor)
        wind_right = E129["conditional_bank"](path, healthy & second, context, ticks, divisor)
        winds = E127["intersection"](path, wind_left, wind_right, ticks)
        # Verify that in these archives the route depends only on context and bank sizes.
        for bank in (wind_left, wind_right):
            assert all(row["ready"] == (row["n"] >= divisor - 1) for row in bank[2])
        reserve = ~np.isfinite(winds[1])
        yearly_a = E128["fit"](path, healthy & early, groups, ticks, divisor)
        yearly_b = E128["fit"](path, healthy & second, groups, ticks, divisor)
        annual = E127["intersection"](path, yearly_a, yearly_b, ticks)
        key = f"{farm}_{fold}_{clock}"
        legacy = controls[f"{key}_fallback_first"]
        direct = E130["route"](winds[1], annual[1])
        np.testing.assert_array_equal(direct, controls[f"{key}_fallback_threshold"])
        np.testing.assert_array_equal(E127["first_crossing"](path, direct, ticks), legacy)

        left = E128["fit"](path, healthy & reserve & early, groups, ticks, divisor)
        right = E128["fit"](path, healthy & reserve & second, groups, ticks, divisor)
        intersection = E127["intersection"](path, left, right, ticks)
        pooled = E128["fit"](path, healthy & reserve & (early | second), groups, ticks, divisor)
        if smoke:
            continue
        old = E129["audit_cell"](path, calendar, members, healthy, forced, events, years, ticks, (legacy, direct, []))
        output = {}
        for label, conditional in (("conditional_intersection", intersection), ("conditional_pooled", pooled)):
            threshold = E130["route"](winds[1], conditional[1])
            first = E127["first_crossing"](path, threshold, ticks)
            np.testing.assert_array_equal(first, np.where(reserve, conditional[0], winds[0]))
            cell = E129["audit_cell"](
                path, calendar, members, healthy, forced, events, years, ticks, (first, threshold, [])
            )
            change = E120["E119"]["scada_delta"](old["events"], cell["events"])
            windows = [e["available"]["24"] for e in cell["coverage"]["events"] if e["kind"] == "forced"]
            cell["reserve_rank"] = conditional[2]
            cell["changes"] = change
            cell["observed_pass"] = (
                bool(windows)
                and all(windows)
                and not any(cell["coverage"]["normal_unavailable"])
                and all(r["ready"] for r in conditional[2])
                and cell["risk"]["criteria"]["within_risk"]
                and all(not row["target"]["lost"] for row in change["forced"].values())
            )
            output[label] = cell
            saved[f"{key}_{label}_first"], saved[f"{key}_{label}_threshold"] = first, threshold
        audits = {
            name: route_audit(first, healthy, forced, reserve, calendar, years, members, divisor)
            for name, first in (("direct", legacy), ("yearly", annual[0]), ("wind", winds[0]))
        }
        schedules[clock] = {
            "direct": old,
            "conditional": output,
            "role_audit": audits,
            "calibration_counts": [[row["n"] for row in case[2]] for case in (left, right, pooled)],
            "route_readiness_depends_only_on_counts": True,
        }
        saved[f"{key}_reserve"] = reserve
    target = 1 / divisor
    return {
        "rank_minimum": divisor - 1,
        "test_zero_minimum_individual": math.ceil(math.log(0.05) / math.log1p(-target)),
        "test_zero_minimum_joint": math.ceil(math.log(0.05 / len(members)) / math.log1p(-target)),
        "schedules": schedules,
    }


def checks():
    E130["checks"]()
    assert upper_bound(0, 0, 0.05) is None and upper_bound(4, 4, 0.05) == 1.0
    assert np.isclose(upper_bound(0, 40, 0.05), 1 - 0.05 ** (1 / 40))
    fit = E128["fit"](np.ones((1, 4, 1)), np.zeros((1, 4), bool), np.zeros(4, int), np.array([1]), 2)
    assert np.isinf(fit[1]).all() and not fit[0].any()
    local = local_audit(np.array([[0, 1], [1, 0]]), np.array([[False, True], [False, False]]), [1, 2], 40)
    assert local[0]["false"] == 1 and local[1]["upper_individual"] is None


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
        np.load(SOURCE / "results/paths.npz", allow_pickle=False) as controls,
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
            folds = {"early": assess(farm, data, "early", wind, controls, saved, args.smoke)}
            if farm != "Penmanshiel_other":
                calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, status)
                np.testing.assert_array_equal(winds[f"{farm}_calendar"], calendar.asi8)
                events = E115["event_rows"](farm, reports, "through_2022", E129["FOLDS"]["late"][2])
                data = members, calendar, losses, healthy, forced, events
                folds["late"] = assess(
                    farm, data, "late", winds[f"{farm}_lagged_wind"][:, :, 0, 0], controls, saved, args.smoke
                )
            result[farm] = {"members": members, "folds": folds}
            print(f"{farm}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()
