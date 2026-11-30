"""Integrate a shared daily random rank for the reserved SCADA paths."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "E131-reserve-role-audit"
E131 = runpy.run_path(str(PRIOR / "replay.py"))
E129, E128, E127, E124, E122, E115, E113, E110, E108, E107, E116 = (
    E131[k] for k in ("E129", "E128", "E127", "E124", "E122", "E115", "E113", "E110", "E108", "E107", "E116")
)
E88 = E124["E88"]
HOUR = pd.Timedelta(hours=1).value


def marginals(path, sample, divisor):
    values = np.sort(sample)
    if not np.isfinite(values).any():
        return np.zeros_like(path)
    low = np.searchsorted(values, path, side="left")
    high = np.searchsorted(values, path, side="right")
    allowance = ((len(values) + 1) - divisor * (len(values) - high)) / (divisor * (1 + high - low))
    return np.where(np.isfinite(path), np.clip(allowance, 0.0, 1.0), 0.0)


def event_probability(prob, reviews, start, stop):
    if stop < start:
        return 0.0
    before = np.where(reviews < start, prob, 0.0).max(axis=-1)
    during = np.where((reviews >= start) & (reviews <= stop), prob, 0.0).max(axis=-1)
    per_day = np.maximum(during - before, 0.0)
    return float(1 - np.prod(1 - per_day))


def event_audit(allowed, times, events, members):
    found = []
    for e in events:
        if not e["target"] or e["excluded"] or e["outside_archive"]:
            continue
        start, end = (pd.Timestamp(e[key]).value for key in ("start", "end"))
        address = members.index(e["turbine"])
        scores = allowed[address]
        selected = (times[:, -1] >= start) & (times[:, 0] <= min(end, start + 24 * HOUR))
        probabilities = [
            event_probability(scores[selected], times[selected], start, min(end, start + h * HOUR)) for h in (12, 24)
        ]
        found.append(
            {
                "turbine": e["turbine"],
                "start": e["start"],
                "kind": e["kind"],
                "strong": e["strong"],
                "probabilities": probabilities,
            }
        )
    return found


def role_risk(calendar, healthy, forced, maxima, divisor):
    shared = healthy.all(axis=0)
    mixed = forced.any(axis=0) & healthy.any(axis=0)
    day_count = (maxima * healthy).sum(axis=0)
    groups = np.column_stack((shared, mixed))
    denominators = groups.sum(axis=0)
    totals = day_count @ groups
    local_n = healthy.sum(axis=1)
    mixed_n = (healthy & mixed).sum(axis=1)
    local = (maxima * healthy).sum(axis=1)
    local_mixed = (maxima * healthy * mixed).sum(axis=1)
    return {
        "counts": totals.tolist(),
        "days": denominators.tolist(),
        "park": E88["numbers"](E88["rate"](totals, denominators)),
        "intervals": E88["bootstrap"](calendar, day_count[:, None] * groups, groups),
        "local": local.tolist(),
        "local_days": local_n.tolist(),
        "local_mixed": local_mixed.tolist(),
        "local_mixed_days": mixed_n.tolist(),
        "park_within": bool(np.all((denominators > 0) & (20 * totals <= denominators + 1e-12))),
        "local_within": bool(np.all((local_n > 0) & (divisor * local <= local_n + 1e-12))),
    }


def evaluate(prob, calendar, healthy, forced, members, events, ticks, test_years, divisor):
    which = np.isin(calendar.year, test_years)
    reviews = calendar.asi8[which, None] + ticks * HOUR
    found = event_audit(prob[:, which], reviews, events, members)
    main = [x for x in found if x["kind"] == "forced"]
    vals = np.asarray([x["probabilities"] for x in main]).reshape(-1, 2)
    maxima = prob.max(axis=-1)
    years = {
        str(year): role_risk(calendar[scope], healthy[:, scope], forced[:, scope], maxima[:, scope], divisor)
        for year in test_years
        if (scope := calendar.year == year).any()
    }
    pooled = role_risk(calendar[which], healthy[:, which], forced[:, which], maxima[:, which], divisor)
    mixed_n, mixed_count = (np.asarray(pooled[key]) for key in ("local_mixed_days", "local_mixed"))
    valid = all(r["park_within"] and r["local_within"] for r in years.values())
    valid = valid and bool(np.all((mixed_n > 0) & (divisor * mixed_count <= mixed_n + 1e-12)))
    return {
        "events": found,
        "targets": len(main),
        "expected": vals.sum(axis=0).tolist(),
        "certain": (vals == 1).sum(axis=0).tolist(),
        "possible": (vals > 0).sum(axis=0).tolist(),
        "years": years,
        "pooled": pooled,
        "within_risk": valid,
    }


def run(farm, data, fold, wind, prior, stored, saved, smoke):
    members, calendar, losses, healthy, forced, events = data
    earlier, later, test_years = E129["FOLDS"][fold]
    left, right = (calendar.year == y for y in (earlier, later))
    test = np.isin(calendar.year, test_years)
    assert not np.any((left | right) & test)
    groups = E110["groups"](calendar)["all"]
    context = E129["wind_categories"](wind)
    divisor = 20 * len(members)
    schedules = {}
    for name, schedule, minimum in E110["SCORES"]:
        ticks = np.asarray(schedule)
        reset = E113["paths_for"](losses, schedule, minimum)["recent"]
        paths = E122["scada_carry"](losses, reset, calendar, schedule)[..., ticks - 1]
        wind_a = E129["conditional_bank"](paths, healthy & left, context, ticks, divisor)
        wind_b = E129["conditional_bank"](paths, healthy & right, context, ticks, divisor)
        winds = E127["intersection"](paths, wind_a, wind_b, ticks)
        reserve = ~np.isfinite(winds[1])
        key = f"{farm}_{fold}_{name}"
        np.testing.assert_array_equal(reserve, prior[f"{key}_reserve"])
        roles = healthy & reserve
        samples = [
            [row[mask & days].max(axis=-1) for row, mask in zip(paths, roles, strict=True)]
            for days in (left, right, left | right)
        ]
        smooth = [
            np.stack([marginals(row, bench, divisor) for row, bench in zip(paths, group, strict=True)])
            for group in samples
        ]
        fixed_bank = E128["fit"](paths, roles & (left | right), groups, ticks, divisor)
        limit = np.where(reserve, fixed_bank[1], winds[1])
        deterministic = E127["first_crossing"](paths, limit, ticks)
        np.testing.assert_array_equal(deterministic, prior[f"{key}_conditional_pooled_first"])
        if smoke:
            continue
        fixed_wind = paths > winds[1][..., None]
        probabilities = {
            "wind_only": fixed_wind.astype(float),
            "deterministic": (paths > limit[..., None]).astype(float),
            "smoothed_pooled": np.where(reserve[..., None], smooth[2], fixed_wind),
            "smoothed_intersection": np.where(reserve[..., None], np.minimum(smooth[0], smooth[1]), fixed_wind),
        }
        cells = {
            label: evaluate(allowed, calendar, healthy, forced, members, events, ticks, test_years, divisor)
            for label, allowed in probabilities.items()
        }
        before = {
            (r["turbine"], r["start"]): r["probabilities"]
            for r in cells["wind_only"]["events"]
            if r["kind"] == "forced"
        }
        for label in ("smoothed_pooled", "smoothed_intersection"):
            cell = cells[label]
            main = [r for r in cell["events"] if r["kind"] == "forced"]
            keeps = all(
                all(a + 1e-12 >= b for a, b in zip(r["probabilities"], before[r["turbine"], r["start"]], strict=True))
                for r in main
            )
            extra = cell["expected"][1] - cells["deterministic"]["expected"][1]
            cell.update(
                {
                    "retains_wind_ids": keeps,
                    "extra_vs_deterministic_24h": extra,
                    "passes": cell["within_risk"]
                    and keeps
                    and extra >= 1 - 1e-12
                    and bool(main)
                    and cell["expected"][1] >= 0.60 * len(main) - 1e-12,
                }
            )
            saved[f"{key}_{label}"] = probabilities[label]
        direct = stored[farm]["folds"][fold]["schedules"][name]["direct"]
        target = direct["targets"]["forced"]["summary"]
        schedules[name] = {
            "policies": cells,
            "bank_sizes": [list(map(len, role)) for role in samples],
            "direct_hits": [target["policies"]["check"]["primary"][str(d)]["hits"] for d in (12, 24)],
            "direct_false": [direct["risk"]["pooled"][k] for k in ("global_count", "mixed_count")],
        }
    return schedules


def checks():
    sample = np.array([2.0, 2.0, 1.0])
    np.testing.assert_allclose(marginals(np.array([0.0, 1.0, 2.0, 3.0, -np.inf]), sample, 2), [0, 0, 2 / 3, 1, 0])
    assert not marginals(np.array([1.0]), np.array([]), 2).any()
    g = np.array([[1, 2, 3], [4, 5, 6]])
    p = np.array([[0.2, 0.4, 0.6], [0.1, 0.3, 0.4]])
    assert np.isclose(event_probability(p, g, 2, 5), 0.58)
    assert event_probability(np.zeros((0, 3)), g[:0], 1, 2) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    load = E124["read_json"]
    specs = load(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    stored = load(PRIOR / "results/summary.json")
    weather = HERE.parent / "E109-scada-wind-scale/results/paths.npz"
    result, saved = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(E116 / "paths.npz", allow_pickle=False) as others,
        np.load(weather, allow_pickle=False) as winds,
        np.load(PRIOR / "results/paths.npz", allow_pickle=False) as prior,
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
            folds = {"early": run(farm, data, "early", wind, prior, stored, saved, args.smoke)}
            if farm != "Penmanshiel_other":
                calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, status)
                np.testing.assert_array_equal(winds[f"{farm}_calendar"], calendar.asi8)
                events = E115["event_rows"](farm, reports, "through_2022", E129["FOLDS"]["late"][2])
                data = members, calendar, losses, healthy, forced, events
                folds["late"] = run(
                    farm, data, "late", winds[f"{farm}_lagged_wind"][:, :, 0, 0], prior, stored, saved, args.smoke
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
