"""Find archive-only upper bounds for an unchanged first-release loss score."""

import argparse
import itertools
import json
import math
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E110 = HERE.parent / "E110-scada-calendar-tail"
E111 = HERE.parent / "E111-scada-curtailment-loss"
E110_CODE = runpy.run_path(str(E110 / "replay.py"))
E108 = E110_CODE["E108"]
E88 = E108["E88"]
HOUR = E88["NANO_HOUR"]
FORMS = {"all": (False, False), "clock": (False, True), "half": (True, False), "half_clock": (True, True)}
RISK_LABELS = ("local_2023", "local_2024", "mixed_pooled")


class BinaryProgram:
    def __init__(self):
        self.cost = []
        self.integrality = []
        self.row = []
        self.column = []
        self.value = []
        self.lower = []
        self.upper = []

    def variables(self, n, objective=0, integer=False):
        start = len(self.cost)
        self.cost.extend([objective] * n)
        self.integrality.extend([int(integer)] * n)
        return np.arange(start, start + n, dtype=np.int32)

    def bound(self, positive, negative=(), lo=-np.inf, hi=np.inf):
        index = len(self.lower)
        self.row.extend([index] * (len(positive) + len(negative)))
        self.column.extend(positive)
        self.column.extend(negative)
        self.value.extend([1.0] * len(positive))
        self.value.extend([-1.0] * len(negative))
        self.lower.append(lo)
        self.upper.append(hi)

    def solve(self):
        matrix = coo_matrix((self.value, (self.row, self.column)), shape=(len(self.lower), len(self.cost))).tocsc()
        return milp(
            self.cost,
            integrality=self.integrality,
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(matrix, self.lower, self.upper),
            options={"mip_rel_gap": 0.0},
        )


def make_blocks(half, form, count):
    season, flexible = FORMS[form]
    by_tick = np.arange(count) if flexible else np.zeros(count, dtype=int)
    return by_tick + (half[:, None] * (int(by_tick[-1]) + 1) if season else np.zeros((len(half), 1), dtype=int))


def windows(events, grid, deadline):
    decision_times = grid.ravel()
    width = grid.shape[1]
    result = []
    for item in events:
        start = pd.Timestamp(item["start"]).value
        stop = min(pd.Timestamp(item["end"]).value, start + deadline * HOUR)
        lo = decision_times.searchsorted(start)
        hi = decision_times.searchsorted(stop, side="right")
        days = []
        if lo < hi:
            for day in range(lo // width, (hi - 1) // width + 1):
                floor = day * width
                days.append((day, max(lo - floor, 0), min(hi - floor, width)))
        result.append(days)
    return result


def candidate_levels(scores, blocks, target_windows):
    choices = [set() for _ in range(int(blocks.max()) + 1)]
    for event in target_windows:
        for day, start, stop in event:
            for block, score in zip(blocks[day, start:stop], scores[day, start:stop], strict=True):
                if np.isfinite(score):
                    choices[block].add(float(score))
    return [np.array([*sorted(values), np.inf]) for values in choices]


def add_events(problem, crossing, event_windows, retained):
    hits = problem.variables(len(event_windows), objective=0 if retained else -1)
    for hit, window in zip(hits, event_windows, strict=True):
        branches = problem.variables(len(window))
        for branch, (day, start, stop) in zip(branches, window, strict=True):
            current = crossing[day]
            during = np.concatenate(current[start:stop])
            problem.bound([branch], during, hi=0)
            for before in current[:start]:
                if len(before):
                    problem.bound([branch, *before], hi=1)
        problem.bound([hit], branches, hi=0)
        if retained:
            problem.bound([hit], lo=1)
    return hits


def add_risk(problem, crossing, masks, quotas):
    days = np.flatnonzero(masks.any(axis=0))
    false = problem.variables(len(days))
    for variable, day in zip(false, days, strict=True):
        for options in crossing[day]:
            if len(options):
                problem.bound(options, [variable], hi=0)
    for mask, quota in zip(masks, quotas, strict=True):
        problem.bound(false[mask[days]], hi=int(quota))


def first_tick(scores, blocks, inclusive):
    # Infinite scores are reserved for unavailable checks and disabled thresholds.
    crossed = np.isfinite(scores) & (scores >= inclusive[blocks])
    return np.where(crossed.any(axis=1), crossed.argmax(axis=1), -1)


def replay(first, events):
    return np.array([any(start <= first[day] < stop for day, start, stop in window) for window in events], dtype=bool)


def optimize(scores, blocks, objective, required, masks, quotas):
    domain = candidate_levels(scores, blocks, objective + required)
    problem = BinaryProgram()
    choices = [problem.variables(len(levels), integer=len(levels) > 1) for levels in domain]
    for variable in choices:
        problem.bound(variable, lo=1, hi=1)
    prefix = [np.searchsorted(levels, scores, side="right") for levels in domain]
    crossing = [[choices[block][: prefix[block][d, t]] for t, block in enumerate(day)] for d, day in enumerate(blocks)]
    add_events(problem, crossing, objective, retained=False)
    add_events(problem, crossing, required, retained=True)
    add_risk(problem, crossing, masks, quotas)
    result = problem.solve()
    if result.status == 2:
        if not required:
            raise ValueError("No-release profile should always be feasible")
        return {"status": "infeasible", "hits": None}
    if result.status != 0:
        raise RuntimeError(result.message)
    selected = np.array([levels[np.argmax(result.x[ids])] for levels, ids in zip(domain, choices, strict=True)])
    first = first_tick(scores, blocks, selected)
    false = (masks & (first >= 0)).sum(axis=1)
    hit = replay(first, objective)
    assert (false <= quotas).all() and replay(first, required).all()
    value = int(hit.sum())
    assert abs(result.fun + value) < 1e-6
    dual = result.get("mip_dual_bound")
    if dual is None:
        assert all(len(x) == 1 for x in domain)
        dual = result.fun
    assert math.floor(-dual + 1e-6) == value
    return {
        "status": "optimal",
        "hits": value,
        "dual_upper": float(-dual),
        "false": false.tolist(),
        "thresholds": [float(np.nextafter(x, -np.inf)) if np.isfinite(x) else None for x in selected],
        "domain_sizes": [len(x) for x in domain],
        "hit_positions": np.flatnonzero(hit).tolist(),
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))["farms"]


def address_tasks(events, old, turbine):
    data = [x for x in events if x["turbine"] == turbine and x["target"]]
    tasks = {name: ([x for x in data if x["kind"] == name], False) for name in ("technical", "grid", "scheduled")}
    if old is not None:
        tech = tasks["technical"][0]
        tasks["technical_with_forced"] = (tech, True)
        tasks["technical_strong_with_forced"] = ([x for x in tech if x["strong"]], True)
    return {name: task for name, task in tasks.items() if task[0]}


def study(farm, contract, old, arrays, source, smoke):
    calendar = pd.to_datetime(arrays[f"{farm}_calendar"], unit="ns", utc=True).as_unit("ns")
    assert np.array_equal(calendar.asi8, source[f"{farm}_calendar"])
    check = calendar.year >= 2023
    half = E110_CODE["groups"](calendar)["half"][check]
    healthy = arrays[f"{farm}_healthy"][:, check]
    forced = arrays[f"{farm}_forced"][:, check]
    mixed = forced.any(axis=0) & healthy.any(axis=0)
    yearly = np.stack([calendar.year[check] == year for year in (2023, 2024)])
    count = len(contract["members"])
    values = source[f"{farm}_losses"][:, check]
    study_rows = []
    for clock, ticks, minimum in E108["SCORES"]:
        grid = calendar.asi8[check, None] + np.asarray(ticks) * HOUR
        _, full_paths = E88["score"](values, ticks, minimum)
        paths = full_paths[..., np.asarray(ticks) - 1]
        blocks = {name: make_blocks(half, name, len(ticks)) for name in FORMS}
        for j, turbine in enumerate(contract["members"]):
            primary = farm == "Kelmarsh" and turbine == 4
            if smoke and not primary:
                continue
            old_cases = [x for x in old if x["eligible"] and x["turbine"] == turbine]
            tasks = address_tasks(contract["events"], old_cases if primary else None, turbine)
            if smoke:
                tasks = {"technical_with_forced": tasks["technical_with_forced"]}
            masks = healthy[j] & np.concatenate((yearly, mixed[None, :]))
            support = masks.sum(axis=1)
            quotas = support // (20 * count)
            baselines = {}
            for label in ("all", "half"):
                key = f"{farm}_{label}_{clock}"
                time = arrays[f"{key}_release"][j, check]
                indices = np.searchsorted(ticks, time)
                baselines[label] = {
                    "first": np.where(time > 0, indices, -1),
                    "false": (masks & (time > 0)).sum(axis=1),
                }
                cutoff = arrays[f"{key}_cutoff"][j, check]
                above = paths[j] > cutoff[:, None]
                np.testing.assert_equal(
                    np.where(above.any(axis=1), above.argmax(axis=1), -1), baselines[label]["first"]
                )
            for name, (events, guard) in tasks.items():
                for deadline in (12,) if smoke else (12, 24):
                    objective = windows(events, grid, deadline)
                    required_cases = [
                        x
                        for x in old_cases
                        if guard and x["delay"][clock] is not None and x["delay"][clock] <= deadline
                    ]
                    required = windows(required_cases, grid, deadline)
                    assert replay(baselines["half"]["first"], required).all()
                    baseline_rows = {}
                    for label, row in baselines.items():
                        observed = replay(row["first"], objective)
                        np.testing.assert_equal(
                            observed,
                            [
                                x["delay"][f"{label}/{clock}"] is not None
                                and x["delay"][f"{label}/{clock}"] <= deadline
                                for x in events
                            ],
                        )
                        baseline_rows[label] = {
                            "hits": int(observed.sum()),
                            "false": row["false"].tolist(),
                            "within": bool((row["false"] <= quotas).all()),
                        }
                    frontier = {
                        key: optimize(paths[j], block, objective, required, masks, quotas)
                        for key, block in blocks.items()
                    }
                    for smaller, larger in (
                        ("all", "half"),
                        ("all", "clock"),
                        ("half", "half_clock"),
                        ("clock", "half_clock"),
                    ):
                        a, b = frontier[smaller]["hits"], frontier[larger]["hits"]
                        assert a is None or (b is not None and b >= a)
                    study_rows.append(
                        {
                            "farm": farm,
                            "turbine": turbine,
                            "clock": clock,
                            "target": name,
                            "deadline": deadline,
                            "targets": [x["start"] for x in events],
                            "retained": [x["start"] for x in required_cases],
                            "support": support.tolist(),
                            "quotas": quotas.tolist(),
                            "baseline": baseline_rows,
                            "frontier": frontier,
                        }
                    )
    return study_rows


def check_small():
    scores = np.array([[4, 3, 8], [2, 6, 7], [9, 4, 2], [-np.inf, 7, 6]])
    blocks = make_blocks(np.zeros(len(scores), dtype=int), "clock", scores.shape[1])
    objective = [[(0, 1, 3)], [(2, 0, 1), (3, 1, 2)], [(3, 2, 3)]]
    required = [[(1, 1, 2)]]
    masks = np.array([[0, 1, 1, 0], [1, 0, 0, 0]], dtype=bool)
    for quotas in (np.array([0, 0]), np.array([1, 1]), np.array([2, 1])):
        values = []
        for v in itertools.product(*candidate_levels(scores, blocks, objective + required)):
            first = first_tick(scores, blocks, np.array(v))
            if replay(first, required).all() and ((masks & (first >= 0)).sum(axis=1) <= quotas).all():
                values.append(int(replay(first, objective).sum()))
        assert optimize(scores, blocks, objective, required, masks, quotas)["hits"] == max(values, default=None)
    raw_grid = np.array([[22, 23, 24], [46, 47, 48]]) * HOUR
    ev = [{"start": pd.Timestamp(23 * HOUR, tz="UTC"), "end": pd.Timestamp(50 * HOUR, tz="UTC")}]
    assert windows(ev, raw_grid, 24) == [[(0, 1, 3), (1, 0, 2)]]


def chart(rows, path):
    chosen = [r for r in rows if r["target"] == "technical_with_forced"]
    _, panels = plt.subplots(1, 2, sharey=True, figsize=(10, 4), layout="constrained")
    for ax, deadline in zip(panels, (12, 24), strict=True):
        records = [r for r in chosen if r["deadline"] == deadline]
        x = np.arange(len(records))
        for i, (key, title) in enumerate(
            (("observed", "Полугодовой E110"), ("all", "Один порог"), ("half_clock", "Сезон и такт"))
        ):
            vals = [r["baseline"]["half"]["hits"] if key == "observed" else r["frontier"][key]["hits"] for r in records]
            bars = ax.bar(x + (i - 1) * 0.24, [z if z is not None else 0 for z in vals], 0.23, label=title)
            ax.bar_label(bars, labels=[str(z) if z is not None else "н/д" for z in vals], fontsize=8, padding=2)
        ax.set_xticks(x, ("Каждый час", "Раз в 3 ч", "Закрытие"))
        ax.set_title(f"Срок {deadline} ч")
        goal = math.ceil(len(records[0]["targets"]) * (0.60 if deadline == 12 else 0.80))
        ax.axhline(goal, color="0.35", linestyle="--", linewidth=1)
        ax.set_ylim(0, len(records[0]["targets"]) + 2)
    panels[0].set_ylabel("Найденные технические цели WT4")
    panels[0].legend(fontsize=8)
    plt.savefig(path, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    extra = read_json(E111 / "results/summary.json")
    base = read_json(E110 / "results/summary.json")
    all_rows = []
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E110 / "results/paths.npz", allow_pickle=False) as arrays,
    ):
        for farm in ("Kelmarsh",) if args.smoke else extra:
            old = base[farm]["policies"]["half"]["events"]
            contract = {"members": base[farm]["members"], "events": extra[farm]["events"]}
            all_rows.extend(study(farm, contract, old, arrays, source, args.smoke))
            print(f"{farm}: {len(all_rows)} tasks completed", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    record = {
        "versions": {"python": platform.python_version(), "scipy": scipy.__version__, "numpy": np.__version__},
        "risk_groups": RISK_LABELS,
        "tasks": all_rows,
    }
    (out / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    chart(all_rows, out / "frontier.png")


if __name__ == "__main__":
    main()
