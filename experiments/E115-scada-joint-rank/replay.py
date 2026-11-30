"""Symmetric joint rank of two causal SCADA loss paths."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E114_ROOT = HERE.parent / "E114-scada-chronological-transport"
E114 = runpy.run_path(str(E114_ROOT / "replay.py"))
E113, E110, E108, E88, E107 = (E114[k] for k in ("E113", "E110", "E108", "E88", "E107"))
FOLDS = {**E114["FOLDS"], "through_2022": (2022, (2023, 2024))}
POLICIES = ("prefix", "recent", "split", "joint")
TYPES = E114["TYPES"]


def descending(order, values):
    return len(order) - np.searchsorted(order, values, side="left")


def rank_pair(bank, test):
    counts = np.stack([descending(np.sort(a), b) for a, b in zip(bank.T, test.T, strict=True)], axis=-1) + 1
    bank_rank = np.stack([descending(np.sort(a), a) for a in bank.T], axis=-1)
    minimum = counts.min(axis=-1)
    bank_minimum = bank_rank.min(axis=-1)
    # Insertion increases every bank rank by at most one. Only rows whose
    # original minimum equals the test minimum can leave its lower tail.
    combined = 1 + np.searchsorted(np.sort(bank_minimum), minimum, side="left")
    for r in np.intersect1d(minimum, bank_minimum):
        positions = np.flatnonzero(minimum == r)
        boundary = bank_minimum == r
        boundary_bank = bank[boundary]
        decisive = bank_rank[boundary] == r
        for chunk in np.array_split(positions, (len(positions) + 255) // 256):
            stays = (test[chunk, None, :] < boundary_bank) & decisive
            combined[chunk] += stays.any(axis=-1).sum(axis=1)
    assert np.all(combined <= 2 * minimum)
    return counts, combined


def held_counts(bank, divisor):
    ranks = np.stack([descending(np.sort(a), a) for a in bank.T], axis=-1)
    minimum = ranks.min(axis=-1)
    joint = len(bank) - np.searchsorted(np.sort(-minimum), -minimum, side="left")
    counts = {
        "prefix": int((ranks[:, 0] <= len(bank) // divisor).sum()),
        "recent": int((ranks[:, 1] <= len(bank) // divisor).sum()),
        "split": int((minimum <= len(bank) // (2 * divisor)).sum()),
        "joint": int((joint <= len(bank) // divisor).sum()),
    }
    assert max(counts.values(), default=0) <= len(bank) // divisor
    return counts


def rank_clock(values, ticks, minimum):
    paths = E113["paths_for"](values, ticks, minimum)
    paired = np.stack([paths[name] for name in ("prefix", "recent")], axis=-1)
    peaks = np.maximum(np.maximum.accumulate(paired, axis=2), E113["ABSENT"])
    return paired, peaks


def make_decisions(paired, peaks, healthy, fit, selector, ticks, divisor):
    release = {k: np.zeros(healthy.shape, dtype=np.uint8) for k in POLICIES}
    available = {k: np.zeros(healthy.shape, dtype=bool) for k in POLICIES}
    rank_diagnostics = []
    tick_positions = np.asarray(ticks) - 1
    for j, (path, peak, mask) in enumerate(zip(paired, peaks, healthy, strict=True)):
        for group in np.unique(selector):
            choose = selector == group
            bank = peak[mask & fit & choose, -1]
            final = peak[choose, -1]
            test = peak[choose][:, tick_positions]
            usable = np.isfinite(path[choose][:, tick_positions])
            n, width, channels = test.shape
            marginal, joint = rank_pair(bank, test.reshape(n * width, channels))
            joint = joint.reshape(n, width)
            marginal = marginal.reshape(n, width, 2)
            assert (np.diff(joint, axis=1) <= 0).all()
            np.testing.assert_array_equal(test[:, -1], final)
            allowance = (len(bank) + 1) // divisor
            split_allowance = (len(bank) + 1) // (2 * divisor)
            combined = joint <= allowance
            split = (marginal <= split_allowance) & usable
            crossed = {
                "prefix": (marginal[..., 0] <= allowance) & usable[..., 0],
                "recent": (marginal[..., 1] <= allowance) & usable[..., 1],
                "split": split.any(axis=-1),
                "joint": combined & usable.any(axis=-1),
            }
            for key, check in crossed.items():
                release[key][j, choose] = np.where(check.any(axis=1), np.asarray(ticks)[check.argmax(axis=1)], 0)
                available[key][j, choose] = (split_allowance if key == "split" else allowance) > 0
            split_release = release["split"][j, choose]
            joint_release = release["joint"][j, choose]
            assert np.all((split_release == 0) | ((joint_release > 0) & (joint_release <= split_release)))
            np.testing.assert_array_equal(joint_release > 0, combined[:, -1])
            rank_diagnostics.append(
                {
                    "address_index": j,
                    "group": int(group),
                    "bank_days": len(bank),
                    "nominal_places": allowance,
                    "split_places": split_allowance,
                    "held_false": held_counts(bank, divisor),
                    "both_missing": int((bank == E113["ABSENT"]).all(axis=-1).sum()),
                }
            )
    return release, available, rank_diagnostics


def read_reports():
    refs = {"early": E114_ROOT, "late": E113["E110_ROOT"], "late_extra": E113["E111_ROOT"]}
    return {name: E113["FRONTIER"]["read_json"](path / "results/summary.json") for name, path in refs.items()}


def event_rows(farm, reports, label, years):
    if label != "through_2022":
        return [e for e in reports["early"][farm]["events"] if e["year"] in years]
    source = reports["late"][farm]["policies"]["half"]["events"]
    forced = [
        {
            **e,
            "kind": "forced",
            "target": e["eligible"],
            "excluded": [],
            "outside_archive": False,
            "mae": e["observed_mae"],
            "normal_label_days": 0,
        }
        for e in source
    ]
    return forced + reports["late_extra"][farm]["events"]


def detect(events, members, calendar, decision, years):
    test = np.isin(calendar.year, years)
    alarms = E88["hours_to_alarms"]({key: values[:, test] for key, values in decision.items()}, calendar[test])
    index = {m: j for j, m in enumerate(members)}
    result = {key: [] for key in POLICIES}
    for row in events:
        j = index[row["turbine"]]
        valid = not row["excluded"] and not row["outside_archive"]
        for key in POLICIES:
            when = E113["first_delay"](alarms[key][j], row) if valid else None
            result[key].append({**row, "delay": {"check": when}})
    return result


def summarize(rows, members):
    out = {}
    for kind in TYPES:
        subset = [r for r in rows if r["kind"] == kind]
        out[kind] = {
            "summary": E114["E111"]["tally"](subset),
            "members": {str(m): E114["E111"]["tally"]([r for r in subset if r["turbine"] == m]) for m in members},
        }
    return out


def differences(detection):
    result = {}
    for kind in TYPES:
        result[kind] = {}
        for strength in ("target", "strong"):
            result[kind][strength] = {}
            for h in (12, 24):
                found = {
                    key: {
                        (r["turbine"], r["start"])
                        for r in rows
                        if r["kind"] == kind
                        and r[strength]
                        and r["delay"]["check"] is not None
                        and r["delay"]["check"] <= h
                    }
                    for key, rows in detection.items()
                }
                union = found["prefix"] | found["recent"]
                result[kind][strength][str(h)] = {
                    "union": sorted(union),
                    "both": sorted(found["prefix"] & found["recent"]),
                    "joint_lost": sorted(union - found["joint"]),
                    "joint_new": sorted(found["joint"] - union),
                    "split_lost": sorted(union - found["split"]),
                    "split_new": sorted(found["split"] - union),
                }
    return result


def preemptions(detection, release, calendar, members):
    result = []
    member_index = {m: i for i, m in enumerate(members)}
    for split, joint in zip(detection["split"], detection["joint"], strict=True):
        s, j = split["delay"]["check"], joint["delay"]["check"]
        if not split["target"] or s is None or (j is not None and j <= s):
            continue
        onset = pd.Timestamp(split["start"])
        split_time = onset + pd.Timedelta(round(s * E113["HOUR"]), unit="ns")
        # A 24:00 release belongs to the previous UTC day.
        release_day = (split_time - pd.Timedelta(nanoseconds=1)).floor("D")
        day = calendar.get_loc(release_day)
        member = member_index[split["turbine"]]
        joint_hour = release["joint"][member, day]
        first_joint = release_day + pd.Timedelta(hours=int(joint_hour))
        assert joint_hour > 0 and first_joint < onset
        result.append(
            {
                "turbine": split["turbine"],
                "kind": split["kind"],
                "start": split["start"],
                "prior_joint_release": first_joint.isoformat(),
                "split_delay_h": s,
                "joint_delay_h": j,
            }
        )
    return result


def inspect_prior(farm, label, group, clock, releases, prior, calendar, years):
    for variant in ("prefix", "recent"):
        if label == "through_2022":
            name = f"{farm}_{variant}_{group}_{clock}_release"
        else:
            name = f"{farm}_{label}_{variant}_{clock}_{group}_first"
        chosen = np.isin(calendar.year, years)
        expected = np.zeros(releases[variant].shape, dtype=np.uint8)
        old = prior[name]
        expected[:, : old.shape[1]] = old
        np.testing.assert_array_equal(releases[variant][:, chosen], expected[:, chosen])


def farm_run(farm, status, reports, source, flags, late, early, smoke):
    members = status["members"]
    calendar, values, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, status, True)
    selectors = E110["groups"](calendar)
    divisor = 20 * len(members)
    results, arrays = {}, {}
    for clock, ticks, minimum in E110["SCORES"]:
        paired, peaks = rank_clock(values, ticks, minimum)
        for name, (end, years) in FOLDS.items():
            fit = calendar.year <= end
            assert not (fit & np.isin(calendar.year, years)).any()
            events = event_rows(farm, reports, name, years)
            clock_result = results.setdefault(name, {}).setdefault(clock, {})
            for group in ("all", "half"):
                release, attainable, held = make_decisions(
                    paired, peaks, healthy, fit, selectors[group], ticks, divisor
                )
                inspect_prior(farm, name, group, clock, release, late if end == 2022 else early, calendar, years)
                if smoke:
                    break
                detection = detect(events, members, calendar, release, years)
                outcomes = {}
                for variant in POLICIES:
                    targets = summarize(detection[variant], members)
                    threshold = np.where(attainable[variant], 0.0, np.inf)
                    risk = E114["evaluate_risk"](
                        calendar, healthy, forced, release[variant], threshold, targets, members, years
                    )
                    outcomes[variant] = {"risk": risk, "targets": targets, "events": detection[variant]}
                    arrays[f"{farm}_{name}_{clock}_{group}_{variant}_first"] = release[variant]
                delta = differences(detection)
                risk = outcomes["joint"]["risk"]["criteria"]
                keeps_union = all(not x["joint_lost"] for x in delta["forced"]["target"].values())
                clock_result[group] = {
                    "outcomes": outcomes,
                    "differences": delta,
                    "held": held,
                    "preemptions": preemptions(detection, release, calendar, members),
                    "retains_forced_union": keeps_union,
                    "descriptive_pass": risk["attainable_ranks"] and risk["within_risk"] and keeps_union,
                }
        print(f"{farm}: {clock} verified", flush=True)
    return results, arrays


def check_small():
    bank = np.array([[0, 1], [2, 3], [2, 1], [-1, -1], [3, 0]])
    test = np.array([[-1, -1], [0, 1], [2, 1], [2, 3], [4, 3], [4, 4]])
    marginal, joint = rank_pair(bank, test)
    for i, row in enumerate(test):
        pool = np.vstack((bank, row))
        ranks = (pool[None, :, :] >= pool[:, None, :]).sum(axis=1)
        amount = (ranks.min(axis=1) <= ranks[-1].min()).sum()
        np.testing.assert_array_equal(marginal[i], ranks[-1])
        np.testing.assert_equal(joint[i], amount)
    assert (np.diff(joint) <= 0).all()
    assert held_counts(bank, 2)["joint"] <= 2


def chart(farms, path):
    data = farms["Penmanshiel"]
    _, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 4), layout="constrained")
    for ax, h in zip(axes, ("12", "24"), strict=True):
        for i, (key, label) in enumerate(
            zip(POLICIES, ("Накопленный", "Последние 6 ч", "Деление бюджета", "Совместный ранг"), strict=True)
        ):
            values = []
            for name in FOLDS:
                r = data[name]["three_hours"]["half"]["outcomes"][key]["targets"]["forced"]["summary"]
                values.append(r["policies"]["check"]["primary"][h]["hits"])
            bars = ax.bar(np.arange(len(values)) + (i - 1.5) * 0.19, values, 0.18, label=label)
            ax.bar_label(bars, fontsize=8, padding=2)
        ax.set_xticks(np.arange(3), ("2021–22\nБанк 2020", "2022\nБанк 2020–21", "2023–24\nБанк 2020–22"))
        ax.set_title(f"Срок {h} ч")
        ax.set_ylim(0, 13)
    axes[0].set_ylabel("Найденные цели аварий Penmanshiel")
    axes[0].legend(fontsize=8)
    plt.savefig(path, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    reports = read_reports()
    contract = E113["FRONTIER"]["read_json"](E107 / "summary.json")
    farms, arrays = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(E113["HERE"] / "results/paths.npz", allow_pickle=False) as late,
        np.load(E114_ROOT / "results/paths.npz", allow_pickle=False) as early,
    ):
        for farm, spec in contract.items():
            farms[farm], data = farm_run(farm, spec, reports, source, flags, late, early, args.smoke)
            arrays.update(data)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
    }
    (out / "summary.json").write_text(
        json.dumps({"versions": versions, "farms": farms}, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    np.savez_compressed(out / "first.npz", **arrays)
    chart(farms, out / "discovery.png")


if __name__ == "__main__":
    main()
