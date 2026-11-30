"""Symmetric full-path ranking over both review times and loss scales."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E118_ROOT = HERE.parent / "E118-metropt-joint-frontier"
E118 = runpy.run_path(str(E118_ROOT / "replay.py"))
E115, E101, E99 = (E118[k] for k in ("E115", "E101", "E99"))
E114, E110, E108, E88, E107 = (E115[k] for k in ("E114", "E110", "E108", "E88", "E107"))
E113 = E115["E113"]
FOLDS = ("fixed_2020", "through_2022")
MODES = ("phase_prefix", "phase_pair")
ALL = ("prefix", "joint", *MODES)


def upper_coordinate_ranks(paths):
    """Ranks of each role in each fixed tick and channel."""
    _, ticks, channels = paths.shape
    result = np.empty(paths.shape, dtype=int)
    for t in range(ticks):
        for j in range(channels):
            values = paths[:, t, j]
            result[:, t, j] = E115["descending"](np.sort(values), values)
    return result


def phase_ranks(bank, test):
    """Ranks after each observed test prefix, using the same full bank."""
    _, ticks, channels = bank.shape
    m = len(bank)
    raw = upper_coordinate_ranks(bank)
    best = raw.min(axis=(1, 2))
    decisive = (raw == best[:, None, None]) & np.isfinite(bank)
    # A bank entry missing at a decisive coordinate is already displaced by
    # the test placeholder -inf. A finite decisive entry moves only later.
    remaining = np.broadcast_to(decisive.sum(axis=(1, 2)), (len(test), m)).copy()
    ordered = np.sort(best)
    groups = {r: np.flatnonzero(best == r) for r in np.unique(best)}
    own = np.full(len(test), m + 1, dtype=int)
    result = np.empty(test.shape[:2], dtype=int)
    for t in range(ticks):
        for j in range(channels):
            observed = test[:, t, j]
            own = np.minimum(own, 1 + E115["descending"](np.sort(bank[:, t, j]), observed))
            columns = np.flatnonzero(decisive[:, t, j])
            remaining[:, columns] -= observed[:, None] >= bank[columns, t, j]
        total = 1 + np.searchsorted(ordered, own, side="left")
        for r in np.unique(own):
            if r in groups:
                rows = np.flatnonzero(own == r)
                total[rows] += (remaining[np.ix_(rows, groups[r])] > 0).sum(axis=1)
        result[:, t] = total
    assert (np.diff(result, axis=1) <= 0).all()
    return result


def held_count(bank, divisor):
    minimum = upper_coordinate_ranks(bank).min(axis=(1, 2))
    rank = len(bank) - np.searchsorted(np.sort(-minimum), -minimum, side="left")
    return int((rank <= len(bank) // divisor).sum())


def first_releases(paths, healthy, fit, selector, ticks, divisor):
    """Each address uses its own within-group reference periods."""
    release = np.zeros(healthy.shape, dtype=np.uint8)
    available = np.zeros(healthy.shape, dtype=bool)
    ranks = np.empty(paths.shape[:3], dtype=int)
    groups = []
    for j, (path, candidate) in enumerate(zip(paths, healthy, strict=True)):
        for label in np.unique(selector):
            group = selector == label
            bank = path[fit & candidate & group]
            budget = (len(bank) + 1) // divisor
            observed = path[group]
            rank = phase_ranks(bank, observed)
            ranks[j, group] = rank
            crossing = np.isfinite(observed).any(axis=2) & (rank <= budget)
            first = np.where(crossing.any(axis=1), ticks[crossing.argmax(axis=1)], 0)
            np.testing.assert_array_equal(first > 0, rank[:, -1] <= budget)
            release[j, group] = first
            available[j, group] = budget > 0
            held = held_count(bank, divisor)
            assert held <= len(bank) // divisor
            possible = np.isfinite(observed).any(axis=0)
            extreme = np.where(possible, np.inf, -np.inf)[None]
            best_rank = phase_ranks(bank, extreme)[0]
            assert np.all(rank >= best_rank)
            reached = np.flatnonzero(possible.any(axis=1) & (best_rank <= budget))
            earliest = int(ticks[reached[0]]) if len(reached) else None
            groups.append(
                {
                    "address_index": j,
                    "group": int(label),
                    "bank": len(bank),
                    "nominal_places": budget,
                    "held_quota": len(bank) // divisor,
                    "held_false": held,
                    "earliest_possible_tick": earliest,
                    "hypothetical_top_ranks": best_rank.tolist(),
                }
            )
    return release, available, ranks, groups


def check_small():
    rng = np.random.default_rng(11901)
    pool = rng.integers(0, 5, size=(25, 4, 2)).astype(float)
    pool[rng.random(pool.shape) < 0.25] = -np.inf
    pool[0] = -np.inf
    bank, test = pool[:16], pool[16:]
    actual = phase_ranks(bank, test)
    for i, row in enumerate(test):
        for t in range(row.shape[0]):
            inserted = row.copy()
            inserted[t + 1 :] = -np.inf
            joined = np.concatenate((bank, inserted[None, ...]))
            rank = (joined[None, ...] >= joined[:, None, ...]).sum(axis=1).min(axis=(1, 2))
            assert actual[i, t] == (rank <= rank[-1]).sum()
    np.testing.assert_array_equal(phase_ranks(bank[::-1], test[::-1]), actual[::-1])
    _, end = E115["rank_pair"](bank[:, -1, :], test[:, -1, :])
    np.testing.assert_array_equal(phase_ranks(bank[:, -1:], test[:, -1:])[:, 0], end)
    assert phase_ranks(bank, pool[:1])[0, -1] == len(bank) + 1


def measure_metro(year, previous, saved, smoke):
    hours, ticks, events, data, mode, bounds = E101["read_archive"](year)
    errors, _ = E101["phase_error"](data, mode, ticks, bounds[0])
    prefix, recent, _, _ = E101["raw_paths"](errors, mode)
    paths = np.stack((prefix, recent), axis=-1).transpose(2, 0, 1, 3)
    paths = np.where(np.isfinite(paths), paths, -np.inf)
    _, bank, test = E101["role_masks"](hours, events, np.isfinite(paths).all(axis=(0, 2, 3)), bounds)
    for key, expected in (("bank", bank), ("test", test)):
        np.testing.assert_array_equal(expected, saved[f"{year}_{key}"])
    targets = E101["measured_targets"](errors, ticks, events, previous["target_min"])
    out, arrays = {}, {}
    for clock, ticks in E99["CLOCKS"].items():
        if smoke and clock != "end":
            continue
        selected = paths[:, :, ticks - 1]
        fit = np.isin(np.arange(len(hours)), bank)
        both = np.broadcast_to(fit, selected.shape[:2])
        group = np.zeros(len(hours), dtype=int)
        archive = {name: saved[f"{year}_{clock}_{name}_release"].T for name in ("prefix", "joint")}
        outcomes = {k: previous["schedules"][clock]["policies"][k] for k in ("prefix", "joint")}
        for name, used in zip(MODES, (selected[:, :, :, :1], selected), strict=True):
            alarm, _, rank, held = first_releases(used, both, fit, group, ticks, 40)
            if clock == "end":
                np.testing.assert_equal(alarm, archive["prefix" if name == MODES[0] else "joint"])
            # Replace adjacent address's paths and verify local decisions on a fixed
            # measured collection that includes all periods touching events.
            event_hours = saved[f"{year}_event_hours"]
            sample = np.unique(np.r_[bank, event_hours])
            for j in range(2):
                modified = used[:, sample].copy()
                modified[1 - j] = modified[1 - j, ::-1]
                first, _, _, _ = first_releases(modified, both[:, sample], fit[sample], group[sample], ticks, 40)
                np.testing.assert_equal(first[j], alarm[j, sample])
            outcomes[name] = E118["single_summary"](hours, alarm.T, events, targets, test, held)
            outcomes[name]["phase_bank"] = held
            arrays[f"{clock}_{name}_first"] = alarm
            arrays[f"{clock}_{name}_rank"] = rank
        out[clock] = outcomes
    return {"bank": len(bank), "normal": len(test), "schedules": out}, arrays


def find(events, deadline, kind, strong=False):
    return {
        (e["turbine"], e["start"])
        for e in events
        if e["kind"] == kind
        and e["strong" if strong else "target"]
        and e["delay"]["check"] is not None
        and e["delay"]["check"] <= deadline
    }


def scada_delta(old, new):
    result = {}
    for k in E115["TYPES"]:
        result[k] = {}
        for h in (12, 24):
            result[k][str(h)] = {}
            for label, strong in (("target", False), ("strong", True)):
                a, b = find(old, h, k, strong), find(new, h, k, strong)
                result[k][str(h)][label] = {"lost": sorted(a - b), "added": sorted(b - a)}
    return result


def measure_scada(farm, spec, source, flags, saved, outcomes, events, smoke):
    members = spec["members"]
    calendar, values, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, spec, True)
    selectors = E110["groups"](calendar)["half"]
    out, arrays = {}, {}
    for name in FOLDS:
        end, years = E115["FOLDS"][name]
        fit = calendar.year <= end
        assert not (fit & np.isin(calendar.year, years)).any()
        rows = E115["event_rows"](farm, events, name, years)
        out[name] = {}
        for clock, reviews, minimum in E110["SCORES"]:
            if smoke and clock != "closing":
                continue
            ticks = np.asarray(reviews)
            pair, _ = E115["rank_clock"](values, reviews, minimum)
            paths = pair[:, :, ticks - 1]
            frozen = outcomes[farm][name][clock]["half"]["outcomes"]
            policies = {key: frozen[key] for key in ("prefix", "joint")}
            compare = {}
            for mode, used in zip(MODES, (paths[:, :, :, :1], paths), strict=True):
                release, available, rank, held = first_releases(used, healthy, fit, selectors, ticks, 20 * len(members))
                if clock == "closing":
                    label = "prefix" if mode == MODES[0] else "joint"
                    np.testing.assert_equal(release, saved[f"{farm}_{name}_{clock}_half_{label}_first"])
                observed = np.isin(calendar.year, years)
                alarms = E88["hours_to_alarms"]({"check": release[:, observed]}, calendar[observed])["check"]
                by_member = dict(zip(members, alarms, strict=True))
                detected = [
                    {
                        **e,
                        "delay": {
                            "check": E113["first_delay"](by_member[e["turbine"]], e)
                            if not e["excluded"] and not e["outside_archive"]
                            else None
                        },
                    }
                    for e in rows
                ]
                targets = E115["summarize"](detected, members)
                risk = E114["evaluate_risk"](
                    calendar, healthy, forced, release, np.where(available, 0.0, np.inf), targets, members, years
                )
                policies[mode] = {"risk": risk, "targets": targets, "events": detected, "held": held}
                compare[mode] = scada_delta(policies["joint"]["events"], detected)
                arrays[f"{name}_{clock}_{mode}_first"] = release
                arrays[f"{name}_{clock}_{mode}_rank"] = rank
            out[name][clock] = {"policies": policies, "comparison": compare}
    return out, arrays


def chart(metro, scada, output):
    fig, panels = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    x = np.arange(3)
    for i, (k, title) in enumerate(
        zip(ALL, ("Обычный", "Два максимума", "По тактам", "Два скора по тактам"), strict=True)
    ):
        combined = metro["2022"]["schedules"]
        deadline_key = 10 if k in MODES else "10"
        left = [
            sum(
                e["deadlines"][deadline_key]["target"][1] and e["deadlines"][deadline_key]["delay"][1] is not None
                for e in pol[k]["events"]
            )
            for pol in combined.values()
        ]
        # The report also distinguishes the two early and late SCADA roles.
        panel = scada["Penmanshiel"]["through_2022"]
        right = [
            p["policies"][k]["targets"]["forced"]["summary"]["policies"]["check"]["primary"]["24"]["hits"]
            for p in panel.values()
        ]
        for ax, vals in zip(panels, (left, right), strict=True):
            bar = ax.bar(x + (i - 1.5) * 0.19, vals, width=0.18, label=title)
            ax.bar_label(bar, fontsize=8, padding=2)
    panels[0].set_xticks(x, ("1 мин", "5 мин", "Закрытие"))
    panels[1].set_xticks(x, ("1 ч", "3 ч", "Закрытие"))
    panels[0].set_ylim(0, 2.65)
    panels[1].set_ylim(0, 13)
    panels[0].set_yticks((0, 1, 2))
    panels[0].set_title("MetroPT 2022, к 10 мин")
    panels[1].set_title("Penmanshiel 2023–2024, к 24 ч")
    panels[0].set_ylabel("Своевременные обнаружения")
    handles, labels = panels[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=4, fontsize=8)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def load_json(path, key):
    return json.loads(path.read_text(encoding="utf8"))[key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    metro, scada, all_arrays = {}, {}, {}
    metro_old = load_json(E118_ROOT / "results/summary.json", "archives")
    with np.load(E118_ROOT / "results/paths.npz", allow_pickle=False) as saved:
        for year in (2020, 2022):
            metro[str(year)], arrays = measure_metro(year, metro_old[str(year)], saved, args.smoke)
            all_arrays.update({f"{year}_{k}": v for k, v in arrays.items()})
            print(f"MetroPT {year}: rank and prior closure verified", flush=True)
    events = E115["read_reports"]()
    contracts = load_json(E107 / "summary.json", "farms")
    old = load_json(E115["HERE"] / "results/summary.json", "farms")
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(E115["HERE"] / "results/first.npz", allow_pickle=False) as saved,
    ):
        for farm, spec in contracts.items():
            scada[farm], arrays = measure_scada(farm, spec, source, flags, saved, old, events, args.smoke)
            all_arrays.update({f"{farm}_{k}": v for k, v in arrays.items()})
            print(f"SCADA {farm}: rank and prior closure verified", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    data = {"versions": versions, "metropt": metro, "scada": scada}
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **all_arrays)
    chart(metro, scada, out / "comparison.png")


if __name__ == "__main__":
    main()
