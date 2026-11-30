"""Choose address quotas using a separate chronology and replay fixed budgets."""

import argparse
import json
import platform
import runpy
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = runpy.run_path(str(HERE.parent / "E122-cross-period-memory/replay.py"))
E120, E115, E113, E110, E108, E88, E107 = (OLD[k] for k in ("E120", "E115", "E113", "E110", "E108", "E88", "E107"))
DENOMINATOR = 1200
BUDGET = 60
MINIMUM = 8
DEVELOPMENT = (2021,)
TEST = (2023, 2024)


def select(options, budget):
    """Minimize a sum of lexicographic costs under one integer budget."""
    states = {0: ((Fraction(0), 0, 0, 0), ())}
    for choices in options:
        following = {}
        for used, (cost, allocation) in states.items():
            for quota, increment in choices.items():
                total = quota + used
                if total <= budget:
                    objective = tuple(x + y for x, y in zip(cost, increment, strict=True))
                    candidate = (objective, (*allocation, quota))
                    if total not in following or candidate < following[total]:
                        following[total] = candidate
        states = following
    return states.get(budget)


def local_counts(first, healthy, forced, selected):
    observed = selected & healthy
    # The current address is healthy, so an outage anywhere makes this day mixed.
    applicable = (observed, observed & forced.any(axis=0))
    flagged = first > 0
    return [(int(np.count_nonzero(flagged & group)), int(group.sum())) for group in applicable]


def count_ok(count, total, quota):
    return total > 0 and count * DENOMINATOR <= quota * total


def table_of_releases(path, masks, groups, ticks, quotas):
    n = len(path)
    maxima = path.max(axis=-1)
    cutoffs = np.full((len(quotas), n), np.inf)
    supports = {q: [] for q in quotas}
    for group in np.unique(groups):
        scope = groups == group
        ordered = np.sort(maxima[masks & scope])
        for j, quota in enumerate(quotas):
            rank = (len(ordered) + 1) * quota // DENOMINATOR
            admissible = bool(rank and np.isfinite(ordered).any())
            cutoff = ordered[-rank] if admissible else np.inf
            cutoffs[j, scope] = cutoff
            if admissible:
                # Exact strict p <= q using integer counts, including all ties.
                counts = 1 + len(ordered) - np.searchsorted(ordered, maxima[scope], side="left")
                expected = counts * DENOMINATOR <= quota * (len(ordered) + 1)
                np.testing.assert_array_equal(maxima[scope] > cutoff, expected)
            supports[quota].append({"group": int(group), "n": len(ordered), "rank": rank, "ready": admissible})
    crossed = path[None, ...] > cutoffs[..., None]
    first = np.where(crossed.any(axis=-1), ticks[crossed.argmax(axis=-1)], 0).astype(np.uint8)
    return dict(zip(quotas, first, strict=True)), dict(zip(quotas, cutoffs, strict=True)), supports


def found_dates(calendar, first, events, years):
    applicable = np.isin(calendar.year, years)
    alarms = E88["hours_to_alarms"]({"check": first[None, applicable]}, calendar[applicable])["check"][0]
    hits = {12: set(), 24: set()}
    for event in events:
        if event["kind"] != "forced" or not event["target"] or event["excluded"] or event["outside_archive"]:
            continue
        delay = E113["first_delay"](alarms, event)
        if delay is not None:
            for deadline, events_found in hits.items():
                if delay <= deadline:
                    events_found.add((event["turbine"], event["start"]))
    return hits


def assess_fit(releases, supports, calendar, healthy, forced, events, quotas, equal):
    selected = np.isin(calendar.year, DEVELOPMENT)
    options = []
    audit = []
    for address, (replay, support, rows) in enumerate(zip(releases, supports, events, strict=True)):
        costs = {}
        records = []
        for q in quotas:
            if not all(g["ready"] for g in support[q]):
                continue
            first = replay[q]
            rates = local_counts(first, healthy[address], forced, selected)
            false_rate = max((Fraction(f, n) for f, n in rates if n), default=Fraction(0))
            effect = found_dates(calendar, first, rows, DEVELOPMENT)
            excess = max(Fraction(0), false_rate - Fraction(q, DENOMINATOR))
            costs[q] = (excess, -len(effect[24]), -len(effect[12]), abs(q - equal))
            records.append({"quota": q, "counts": rates, "hits12": len(effect[12]), "hits24": len(effect[24])})
        options.append(costs)
        audit.append(records)
    chosen = select(options, BUDGET)
    fallback = chosen is None
    vector = [equal] * len(options) if fallback else list(chosen[1])
    return vector, fallback, audit


def quality(calendar, members, healthy, forced, events, first, supports, vector):
    test = np.isin(calendar.year, TEST)
    by_year = {}
    for year in TEST:
        mask = calendar.year == year
        by_year[str(year)] = E108["labeled_summary"](calendar[mask], healthy[:, mask], forced[:, mask], first[:, mask])
    overall = E108["labeled_summary"](calendar[test], healthy[:, test], forced[:, test], first[:, test])
    ready = all(all(g["ready"] for g in available[q]) for available, q in zip(supports, vector, strict=True))
    found = E120["scada_findings"](events, first, calendar, TEST, members)
    targets = E115["summarize"](found, members)
    forced_targets = [targets["forced"]["members"][str(member)] for member in members]
    allowed = all(
        all(x is not None and x <= 0.05 for x in counts["park_observed"])
        and all(
            count_ok(f, n, q) for f, n, q in zip(counts["local_false"], counts["healthy_days"], vector, strict=True)
        )
        for counts in by_year.values()
    ) and all(
        count_ok(f, n, q)
        for f, n, q in zip(overall["local_mixed_false"], overall["healthy_mixed_days"], vector, strict=True)
    )
    criteria = {
        "attainable": ready,
        "observed_risk": allowed,
        "enough_normal": all(
            x["global_days"] >= 60 and x["mixed_days"] >= 30 and min(x["healthy_days"]) >= 39 for x in by_year.values()
        )
        and min(overall["healthy_mixed_days"]) >= 20,
        "enough_targets": all(x["targets"] >= 8 for x in forced_targets),
        "within_deadline": all(
            x["targets"] > 0 and x["policies"]["check"]["primary"]["24"]["hits"] / x["targets"] >= 0.60
            for x in forced_targets
        ),
    }
    return {
        "quota": vector,
        "years": by_year,
        "pooled": overall,
        "events": found,
        "targets": targets,
        "criteria": criteria,
        "complete": all(criteria.values()),
        "rank": [support[q] for q, support in zip(vector, supports, strict=True)],
    }


def empirical_floor(calendar, healthy, forced, events, releases, supports, quotas, equal):
    """Compute a diagnostic lower bound ignoring the reported park constraints."""
    test = np.isin(calendar.year, TEST)
    years = [calendar.year == year for year in TEST]
    available = []
    for i, (replay, bank, physical) in enumerate(zip(releases, supports, events, strict=True)):
        wanted = found_dates(calendar, replay[equal], physical, TEST)
        feasible = []
        for q in quotas:
            if not all(row["ready"] for row in bank[q]):
                continue
            counts = [local_counts(replay[q], healthy[i], forced, year)[0] for year in years] + [
                local_counts(replay[q], healthy[i], forced, test)[1]
            ]
            if not all(count_ok(f, n, q) for f, n in counts):
                continue
            hit = found_dates(calendar, replay[q], physical, TEST)
            if all(wanted[deadline] <= hit[deadline] for deadline in wanted):
                feasible.append(q)
        available.append(feasible)
    floor = sum(q[0] for q in available) if all(available) else None
    candidates, witnesses = 0, []
    if floor is not None and floor <= BUDGET:
        all_healthy = healthy.all(axis=0)
        mixed = forced.any(axis=0) & healthy.any(axis=0)
        park_roles = [year & role for year in years for role in (all_healthy, mixed)]
        sizes = [int(role.sum()) for role in park_roles]
        for vector in product(*available):
            if sum(vector) != BUDGET:
                continue
            candidates += 1
            addressed = np.stack([replay[q] > 0 for q, replay in zip(vector, releases, strict=True)]) & healthy
            counts = [int(addressed[:, role].sum()) for role in park_roles]
            if all(count_ok(f, n, BUDGET) for f, n in zip(counts, sizes, strict=True)):
                witnesses.append({"quota": vector, "park_counts": counts, "park_sizes": sizes})
    return {
        "feasible_local": available,
        "minimum_quota_sum": floor,
        "joint_candidates": candidates,
        "joint_witnesses": witnesses,
    }


def evaluate_farm(farm, spec, source, flags, reports, output, smoke):
    members = spec["members"]
    calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, spec, True)
    by_kind = {
        "development": E115["event_rows"](farm, reports, "fixed_2020", DEVELOPMENT),
        "test": E115["event_rows"](farm, reports, "through_2022", TEST),
    }
    by_member = {name: [[r for r in rows if r["turbine"] == m] for m in members] for name, rows in by_kind.items()}
    groups = E110["groups"](calendar)["half"]
    equal = BUDGET // len(members)
    quotas = tuple(range(MINIMUM, BUDGET - (len(members) - 1) * MINIMUM + 1))
    result = {}
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        paths = OLD["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        if smoke:
            table_of_releases(
                paths[0, :367],
                healthy[0, :367] & (calendar.year[:367] == 2020),
                groups[:367],
                ticks,
                quotas,
            )
            continue
        development = [
            table_of_releases(path, known & (calendar.year == 2020), groups, ticks, quotas)
            for path, known in zip(paths, healthy, strict=True)
        ]
        vector, fallback, setup = assess_fit(
            [entry[0] for entry in development],
            [entry[2] for entry in development],
            calendar,
            healthy,
            forced,
            by_member["development"],
            quotas,
            equal,
        )
        calibrated = [
            table_of_releases(path, known & (calendar.year == 2022), groups, ticks, quotas)
            for path, known in zip(paths, healthy, strict=True)
        ]
        cells = {}
        for name, policy in (("equal", [equal] * len(members)), ("allocated", vector)):
            first = np.stack([entry[0][q] for q, entry in zip(policy, calibrated, strict=True)])
            threshold = np.stack([entry[1][q] for q, entry in zip(policy, calibrated, strict=True)])
            cells[name] = quality(
                calendar,
                members,
                healthy,
                forced,
                by_kind["test"],
                first,
                [entry[2] for entry in calibrated],
                policy,
            )
            output[f"{farm}_{clock}_{name}_first"] = first
            output[f"{farm}_{clock}_{name}_threshold"] = threshold
        delta = E120["E119"]["scada_delta"](cells["equal"]["events"], cells["allocated"]["events"])
        forced_change = delta["forced"]
        keeps = all(not x["target"]["lost"] for x in forced_change.values())
        added = bool(forced_change["12"]["target"]["added"])
        passing = not fallback and keeps and cells["allocated"]["criteria"]["observed_risk"]
        passing = passing and cells["allocated"]["criteria"]["attainable"]
        result[clock] = {
            "policies": cells,
            "development": setup,
            "fallback": fallback,
            "changes": delta,
            "retains": keeps,
            "adds_12h": added,
            "observed_pass": passing,
            "minimum": empirical_floor(
                calendar,
                healthy,
                forced,
                by_member["test"],
                [x[0] for x in calibrated],
                [x[2] for x in calibrated],
                quotas,
                equal,
            ),
        }
    return result


def checks():
    options = [{n: (Fraction((i * n) % 3, 4), -n, i, abs(n - 3)) for n in (2, 3, 4)} for i in (1, 2, 3)]
    brute = []
    for combination in product(*options):
        if sum(combination) == 9:
            scores = [case[q] for case, q in zip(options, combination, strict=True)]
            brute.append((tuple(map(sum, zip(*scores, strict=True))), combination))
    assert select(options, 9) == min(brute)
    assert select(options, 5) is None
    values = np.r_[np.ones(38), 2.0, 2.0, 3.0][:, None]
    roles = np.arange(len(values)) < 39
    first, cutoff, support = table_of_releases(values, roles, np.zeros(len(values)), np.array([1]), [1, 30])
    assert support[30][0]["rank"] == 1 and cutoff[30][0] == 2
    assert first[30].tolist()[-2:] == [0, 1] and not first[1].any()


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    specs = read_json(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    arrays = {}
    data = {"versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
    ):
        for farm, spec in specs.items():
            data[farm] = evaluate_farm(farm, spec, source, flags, reports, arrays, args.smoke)
            print(f"{farm}: verified", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **arrays)


if __name__ == "__main__":
    main()
