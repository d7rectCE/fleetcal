"""Transfer the symmetric two-scale full-path rank from SCADA to CARE."""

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
E104_ROOT = HERE.parent / "E104-care-persistent-loss"
E104 = runpy.run_path(str(E104_ROOT / "replay.py"))
E115 = runpy.run_path(str(HERE.parent / "E115-scada-joint-rank" / "replay.py"))
E95, E96, E75, E13 = (E104[k] for k in ("E95", "E96", "E75", "E13"))
ADDRESSES, SITES, MODES, DEADLINES = (E104[k] for k in ("ADDRESSES", "SITES", "MODES", "DEADLINES"))
DAY, HOUR, MINIMUM = (E104[k] for k in ("DAY", "HOUR", "MINIMUM"))
CLOCKS = {name: tuple(int(t) for t in ticks) for name, ticks in E104["CLOCKS"].items() if name != "closing"}
POLICIES = E115["POLICIES"]
LEVEL = 40


def decisions(bank, late, ticks):
    joined = np.concatenate((bank, late)).transpose(2, 0, 1)
    paired, peaks = E115["rank_clock"](joined, ticks, 6)
    fit = np.arange(joined.shape[1]) < len(bank)
    healthy = np.broadcast_to(fit, joined.shape[:2])
    first, ready, held = E115["make_decisions"](
        paired, peaks, healthy, fit, np.zeros(len(fit), dtype=int), ticks, LEVEL
    )
    late_first = {key: matrix[:, ~fit].T for key, matrix in first.items()}
    late_path = paired[:, ~fit, :, :].transpose(1, 2, 0, 3)
    return late_first, ready, held, late_path


def mixed_check(bank, data, ticks, release):
    for j in range(len(ADDRESSES)):
        alternate = data[:1].copy()
        reference = bank.copy()
        neighbor = 1 - j
        alternate[:, :, neighbor] = data[-1:, :, neighbor]
        reference[:, :, neighbor] = bank[::-1, :, neighbor]
        first, _, _, _ = decisions(reference, alternate, ticks)
        for key in POLICIES:
            assert first[key][0, j] == release[key][0, j]


def event_outcomes(case, table, first, paths, offsets, ticks, ready):
    findings = {}
    coordinate = {"prefix": [0], "recent": [1], "split": [0, 1], "joint": [0, 1]}
    for name, alerts in first.items():
        findings[name] = []
        for j, address in enumerate(ADDRESSES):
            if case["targets"][j] is not True:
                continue
            delay = (table.start - pd.Timestamp(case["onset"])) / HOUR + alerts[:, j]
            timely = (alerts[:, j] > 0) & (delay > 0) & (delay <= DAY)
            if name == "prefix" and ticks[0] == 1:
                assert (float(delay[timely].min()) if timely.any() else None) == case["delay"][j]
            windows = offsets[:, np.asarray(ticks) - 1]
            usable = ready[name][j, -1] & np.isfinite(paths[:, np.asarray(ticks) - 1, j, :][..., coordinate[name]]).any(
                axis=-1
            )
            relevant = ((windows > 0) & (windows <= DAY)).any(axis=1)
            findings[name].append(
                {
                    "episode": case["episode"],
                    "asset": case["asset"],
                    "address": address,
                    "delay": float(delay[timely].min()) if timely.any() else None,
                    "available": {str(h): bool((usable & (windows > 0) & (windows <= h)).any()) for h in DEADLINES},
                    "preempted_days": int(((alerts[:, j] > 0) & (delay <= 0) & relevant).sum()),
                }
            )
    return findings


def episode(source, meta, hourly, flags, channels, exogenous, archives):
    frame, split, onset, _ = hourly
    fit_end = source["FIT_HOURS"]
    identity = meta.event_id
    case = archives["raw"][0][identity]
    if not case["available"]:
        assert not archives["scaled"][0][identity]["available"]
        return None
    table = archives["raw"][1][identity]
    residuals, fit_pairs = source["residuals"](frame, fit_end)
    raw = np.abs(residuals["context"][:, :2])
    ref = E104["reference_rows"](split, fit_end, raw, flags)
    assert fit_end <= ref.min() <= ref.max() < split
    assert (len(ref), fit_pairs) == (case["bank"], case["fit_pairs"])
    assert table.start.tolist() == frame.index[split::DAY].tolist()
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    scaled, _ = E95["scaled_losses"](context, raw, fit_end)
    offsets = E104["event_offsets"](pd.DatetimeIndex(table.start), onset, table.calendar_hours.to_numpy())
    # Padding in the last, partial period cannot become an evaluation tick.
    observed = np.arange(1, DAY + 1)[None, :] <= table.calendar_hours.to_numpy()[:, None]
    normal = table.label.eq("normal") & table.calendar_hours.eq(DAY) & table.paired_hours.ge(MINIMUM)
    results = {}
    for mode, losses in zip(MODES, (raw, scaled), strict=True):
        case, table_for_mode = (archive[identity] for archive in archives[mode])
        np.testing.assert_array_equal(table.start, table_for_mode.start)
        late = E104["test_days"](losses, split)
        np.testing.assert_array_equal(np.isfinite(late).all(axis=2).sum(axis=1), table.paired_hours.to_numpy())
        assert (losses[np.isfinite(losses)] >= 0).all()
        bank = losses[ref]
        for clock, ticks in CLOCKS.items():
            first, ready, held, path = decisions(bank, late, ticks)
            if clock == "hourly":
                for j, model in enumerate(ADDRESSES):
                    expected = table_for_mode[f"{model}_alert"].fillna(0).to_numpy(dtype=int)
                    np.testing.assert_array_equal(
                        np.where(first["prefix"][:, j] <= table.calendar_hours, first["prefix"][:, j], 0), expected
                    )
            assert all(x.all() for name, x in ready.items() if name != "split")
            mixed_check(bank, late, ticks, first)
            first = {
                key: np.where(value <= table.calendar_hours.to_numpy()[:, None], value, 0)
                for key, value in first.items()
            }
            path = np.where(observed[..., None, None], path, -np.inf)
            findings = event_outcomes(case, table, first, path, offsets, ticks, ready)
            results[mode, clock] = {
                "first": first,
                "held": held,
                "bank_size": len(ref),
                "events": findings,
                "false": {k: values[normal] > 0 for k, values in first.items()},
                "assets": table.asset.to_numpy()[normal],
            }
    return results, table


def difference(outcomes):
    result = {}
    for address in ADDRESSES:
        result[address] = {}
        for h in DEADLINES:
            found = {
                method: {
                    r["episode"]
                    for r in data["events"]
                    if r["address"] == address and r["delay"] is not None and r["delay"] <= h
                }
                for method, data in outcomes.items()
            }
            union = found["prefix"] | found["recent"]
            result[address][str(h)] = {
                "union": sorted(union),
                "joint_lost": sorted(union - found["joint"]),
                "joint_added": sorted(found["joint"] - union),
                "split_lost": sorted(union - found["split"]),
            }
    return result


def summarize(rows, name):
    events = [event for r in rows for event in r["events"][name]]
    normal = np.concatenate([r["false"][name] for r in rows])
    frame = pd.DataFrame(normal, columns=ADDRESSES).assign(asset=np.concatenate([r["assets"] for r in rows]))
    clusters = frame.groupby("asset")
    false = normal.sum(axis=0)
    by_address = [[r for r in events if r["address"] == address] for address in ADDRESSES]
    return {
        "normal_days": len(normal),
        "normal_assets": clusters.ngroups,
        "false": false.tolist(),
        "interval": E75["clustered_interval"](clusters[list(ADDRESSES)].sum().sum(axis=1), clusters.size()),
        "local_within": (40 * false <= len(normal)).tolist(),
        "park_within": bool(20 * false.sum() <= len(normal)),
        "events": events,
        "targets": [len(r) for r in by_address],
        "target_assets": [len({r["asset"] for r in group}) for group in by_address],
        "available": {str(h): [sum(r["available"][str(h)] for r in group) for group in by_address] for h in DEADLINES},
        "hits": {
            str(h): [sum(r["delay"] is not None and r["delay"] <= h for r in group) for group in by_address]
            for h in DEADLINES
        },
        "held_count": [sum(r["held"][j]["held_false"][name] for r in rows) for j in range(len(ADDRESSES))],
        "held_allowance": sum(r["bank_size"] // LEVEL for r in rows),
        "bank_sizes": [r["bank_size"] for r in rows],
        "banks_ready": sum((r["bank_size"] + 1) // (LEVEL * (2 if name == "split" else 1)) > 0 for r in rows),
    }


def run_site(site, smoke, archive):
    inputs = {mode: E96["archive"](site, mode) for mode in MODES}
    records, tables, availability = {}, [], []
    for i, args in enumerate(E95["site_inputs"](site)):
        data = episode(*args, inputs)
        case = inputs["raw"][0][args[1].event_id]
        availability.append({"episode": case["episode"], "label": case["label"], "available": case["available"]})
        if data is not None:
            results, table = data
            tables.append(table)
            for key, values in results.items():
                records.setdefault(key, []).append(values)
        if smoke and i == 2:
            break
    if smoke:
        return {}, {}
    table = pd.concat(tables, ignore_index=True)
    np.testing.assert_array_equal(table.start.to_numpy(dtype="datetime64[s]"), archive[f"{site}__start"])
    report, arrays = {"episodes": availability}, {}
    for (mode, clock), rows in records.items():
        outcomes = {name: summarize(rows, name) for name in POLICIES}
        changes = difference(outcomes)
        primary = outcomes["joint"]
        risks = primary["park_within"] and all(primary["local_within"])
        rate = all(m > 0 and 5 * n >= 3 * m for n, m in zip(primary["hits"]["24"], primary["targets"], strict=True))
        preserved = all(not c["24"]["joint_lost"] for c in changes.values())
        support = (
            sum(x["available"] and x["label"] == "normal" for x in availability) >= 20
            and primary["normal_days"] >= 200
            and primary["normal_assets"] >= 12
            and min(primary["targets"]) >= 10
            and min(primary["target_assets"]) >= 8
        )
        criteria = {
            "risk": risks,
            "fraction": rate,
            "keeps_union": preserved,
            "screen": risks and rate and preserved,
            "minimum_support": support,
            "field_pass": risks and rate and preserved and support,
        }
        report.setdefault(mode, {})[clock] = {"outcomes": outcomes, "difference": changes, "criteria": criteria}
        for name in POLICIES:
            key = f"{site}__{mode}__{clock}__{name}"
            arrays[key] = np.concatenate([r["first"][name] for r in rows])
            if name == "prefix":
                np.testing.assert_array_equal(arrays[key], archive[f"{key}__release"])
    return report, arrays


def chart(sites, destination):
    _, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 4), layout="constrained")
    for j, (ax, address) in enumerate(zip(axes, ("Мощность", "Температура масла"), strict=True)):
        for k, (name, label) in enumerate(
            zip(POLICIES, ("Накопленный", "Последние 6 ч", "Деление", "Совместный"), strict=True)
        ):
            selected = [r["raw"]["hourly"]["outcomes"][name] for r in sites.values()]
            values = [d["hits"]["24"][j] / d["targets"][j] if d["targets"][j] else 0 for d in selected]
            bars = ax.bar(np.arange(len(values)) + 0.19 * (k - 1.5), values, width=0.18, label=label)
            ax.bar_label(bars, labels=[f"{d['hits']['24'][j]}/{d['targets'][j]}" for d in selected], fontsize=7)
        ax.set_title(address)
        ax.set_xticks(np.arange(len(sites)), sites)
        ax.axhline(0.6, color="0.4", linestyle="--", linewidth=1)
        ax.set_ylim(0, 1.15)
    axes[0].set_ylabel("Доля обнаружений к 24 ч")
    axes[1].legend(fontsize=8)
    plt.savefig(destination, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    E115["check_small"]()
    sites, arrays = {}, {}
    with np.load(E104_ROOT / "results/releases.npz", allow_pickle=False) as archive:
        for site in SITES:
            sites[site], data = run_site(site, args.smoke, archive)
            arrays.update(data)
            print(f"CARE {site}: causal paths and source parity verified", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    report = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": sites,
    }
    (out / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "first.npz", **arrays)
    chart(sites, out / "comparison.png")


if __name__ == "__main__":
    main()
