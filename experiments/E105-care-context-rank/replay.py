"""Evaluate prospective wind-context groups for complete-path ranks on CARE."""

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
E96, E95, E75, E13 = (E104[name] for name in ("E96", "E95", "E75", "E13"))
HOUR, DAY, ADDRESSES, SITES, MINIMUM = (E104[name] for name in ("HOUR", "DAY", "ADDRESSES", "SITES", "MINIMUM"))
CLOCKS = {name: E104["CLOCKS"][name] for name in ("hourly", "six_hours")}
INPUTS = (("scaled", "prefix"), ("raw", "prefix"), ("raw", "persistent12"))
RULES = ("pooled", "matched_pooled", "fixed", "balanced", "guard")
DEADLINES = (12, 24)
REQUIRED = 40
MISSING = -np.inf


def wind_context(wind, starts):
    earlier = np.asarray(starts)[:, None] + np.arange(-6, 0)
    sample = np.where(earlier >= 0, wind[np.maximum(earlier, 0)], np.nan)
    count = np.isfinite(sample).sum(axis=1)
    return np.where(count >= 4, np.nansum(sample, axis=1) / np.maximum(count, 1), np.nan)


def balanced_split(context):
    sorted_wind = np.sort(context[np.isfinite(context)])
    count = len(sorted_wind)
    if count < 2 * REQUIRED:
        return np.nan
    left = np.arange(REQUIRED, count - REQUIRED + 1)
    distinct = sorted_wind[left - 1] < sorted_wind[left]
    if not distinct.any():
        return np.nan
    choices = left[distinct]
    split = choices[np.argmin(np.abs(2 * choices - count))]
    return float(sorted_wind[split - 1])


def rank_cut(maxima):
    rank = (len(maxima) + 1) // REQUIRED
    if rank:
        return np.sort(maxima, axis=0)[-rank]
    return np.full(maxima.shape[1], np.inf)


def group_cut(reference_wind, maxima, wind, border):
    if not np.isfinite(wind) or not np.isfinite(border):
        return np.full(maxima.shape[1], np.inf)
    same = np.isfinite(reference_wind) & ((reference_wind > border) == (wind > border))
    return rank_cut(maxima[same])


def select_cutoffs(reference_wind, maxima, wind, fixed_border):
    pooled = np.broadcast_to(rank_cut(maxima), (len(wind), maxima.shape[1]))
    fixed = np.stack([group_cut(reference_wind, maxima, value, fixed_border) for value in wind])
    balanced = np.stack(
        [group_cut(reference_wind, maxima, value, balanced_split(np.r_[reference_wind, value])) for value in wind]
    )
    return {
        "pooled": pooled,
        "matched_pooled": np.where(np.isfinite(balanced), pooled, np.inf),
        "fixed": fixed,
        "balanced": balanced,
        "guard": np.maximum(pooled, balanced),
    }


def finite_flags(maxima):
    size = len(maxima)
    ordered = np.sort(maxima, axis=0)
    return np.column_stack(
        [
            size - np.searchsorted(ordered[:, j], values, side="left") <= size // REQUIRED
            for j, values in enumerate(maxima.T)
        ]
    )


def groups(wind, border):
    observed = np.isfinite(wind) & np.isfinite(border)
    return (observed & (wind <= border), observed & (wind > border))


def role_audit(wind, bank, border):
    pooled = finite_flags(bank)
    output = {"pooled": pooled}
    for rule, split in (("fixed", border), ("balanced", balanced_split(wind))):
        passed = np.zeros_like(pooled)
        ready = np.zeros(len(wind), dtype=bool)
        for group in groups(wind, split):
            if group.sum() >= REQUIRED:
                ready |= group
                passed[group] = finite_flags(bank[group])
                assert np.all(passed[group].sum(axis=0) <= group.sum() // REQUIRED)
        output[rule] = passed
        if rule == "balanced":
            output["matched_pooled"] = pooled & ready[:, None]
            output["guard"] = pooled & passed
    for value in output.values():
        assert np.all(value.sum(axis=0) <= len(wind) // REQUIRED)
    return output


def release(paths, cutoffs, clock):
    over = paths > cutoffs[:, None, :]
    return np.where(over.any(axis=1), clock[over.argmax(axis=1)], 0)


def episode_variant(bank_paths, test_paths, bank_wind, test_wind, fixed_border, clock, table, case):
    maxima = bank_paths.max(axis=1)
    assert np.isfinite(maxima).all()
    cutoffs = select_cutoffs(bank_wind, maxima, test_wind, fixed_border)
    roles = role_audit(bank_wind, maxima, fixed_border)
    score = np.where(clock[None, :, None] <= table.calendar_hours.to_numpy()[:, None, None], test_paths, MISSING)
    offsets = E104["event_offsets"](
        pd.DatetimeIndex(table.start), pd.Timestamp(case["onset"]), table.calendar_hours.to_numpy()
    )
    valid_normal = table.label.eq("normal") & table.calendar_hours.eq(DAY) & table.paired_hours.ge(MINIMUM)
    result = {}
    wind_known = np.isfinite(test_wind)
    for rule, threshold in cutoffs.items():
        alerts = release(score, threshold, clock)
        for j in range(len(ADDRESSES)):
            mixed = score.copy()
            mixed[:, :, 1 - j] = score[::-1, :, 1 - j]
            np.testing.assert_array_equal(release(mixed, threshold, clock)[:, j], alerts[:, j])
        ready = np.isfinite(threshold[:, 0])
        available = np.isfinite(score) & ready[:, None, None]
        within = {t: (offsets[:, clock - 1] > 0) & (offsets[:, clock - 1] <= t) for t in DEADLINES}
        events = []
        for j, eligible in enumerate(case["targets"]):
            if eligible is not True:
                continue
            alert_offset = (table.start - pd.Timestamp(case["onset"])) / HOUR + alerts[:, j]
            timely = (alerts[:, j] > 0) & (alert_offset > 0) & (alert_offset <= DAY)
            record = {
                "episode": case["episode"],
                "address": ADDRESSES[j],
                "delay": float(alert_offset[timely].min()) if timely.any() else None,
                "available": {str(t): bool((within[t] & available[:, :, j]).any()) for t in DEADLINES},
                "wind_known": {
                    str(t): bool((within[t] & np.isfinite(score[:, :, j]) & wind_known[:, None]).any())
                    for t in DEADLINES
                },
            }
            events.append(record)
        result[rule] = {
            "assets": table.asset.to_numpy()[valid_normal],
            "false_paths": alerts[valid_normal] > 0,
            "ready": ready[valid_normal],
            "wind_known": wind_known[valid_normal],
            "first": alerts,
            "cutoff": threshold,
            "events": events,
            "finite": roles[rule].sum(axis=0),
            "bank_size": len(maxima),
            "wind_known_bank": int(np.isfinite(bank_wind).sum()),
        }
    return result


def score_for(loss, method):
    if method == "prefix":
        return E104["existing_score"](loss, E104["PREFIX"], CLOCKS["hourly"])
    return E104["recent"](loss, 12, 8, 6)


def read_episode(source, meta, hourly, flags, channels, exogenous, cases, days):
    frame, split, _, _ = hourly
    fit_end = source["FIT_HOURS"]
    case = cases[meta.event_id]
    if not case["available"]:
        return None
    table = days[meta.event_id]
    assert table.start.tolist() == frame.index[split::DAY].tolist()
    raw_error, measured = source["residuals"](frame, fit_end)
    raw = np.abs(raw_error["context"][:, :2])
    wind = frame[exogenous[0]].to_numpy(dtype=float)
    ref = E104["reference_rows"](split, fit_end, raw, flags)
    assert (len(ref), measured) == (case["bank"], case["fit_pairs"])
    assert ref[0, 0] - 6 >= 0 and ref[-1, -1] < split
    period_wind = wind_context(wind, np.arange(split, len(wind), DAY))
    bank_wind = wind_context(wind, ref[:, 0])
    train_wind = wind_context(wind, np.arange(split % DAY, fit_end + 1, DAY))
    known = np.isfinite(train_wind)
    fixed_border = float(np.median(train_wind[known])) if known.any() else np.nan
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    scaled, _ = E95["scaled_losses"](context, raw, fit_end)
    losses = {"raw": raw, "scaled": scaled}
    record = {}
    for mode, method in INPUTS:
        history = score_for(losses[mode][ref], method)
        test = score_for(E104["test_days"](losses[mode], split), method)
        for name, clock in CLOCKS.items():
            variants = episode_variant(
                history[:, clock - 1], test[:, clock - 1], bank_wind, period_wind, fixed_border, clock, table, case
            )
            for rule, value in variants.items():
                record[mode, method, name, rule] = value
    return record, table, period_wind, fixed_border


def replay_site(site, smoke):
    cases, days = E96["archive"](site, "raw")
    rows, records, winds, borders = [], {}, [], []
    for i, args in enumerate(E95["site_inputs"](site)):
        result = read_episode(*args, cases, days)
        if result is not None:
            data, table, wind, border = result
            rows.append(table)
            winds.append(wind)
            borders.append(np.full(len(wind), border))
            for key, variant in data.items():
                records.setdefault(key, []).append(variant)
        if smoke and i == 2:
            break
    return records, pd.concat(rows, ignore_index=True), np.concatenate(winds), np.concatenate(borders)


def summarize(rows):
    assets = np.concatenate([r["assets"] for r in rows])
    errors = np.concatenate([r["false_paths"] for r in rows])
    ready = np.concatenate([r["ready"] for r in rows])
    wind = np.concatenate([r["wind_known"] for r in rows])
    frame = pd.DataFrame(errors, columns=ADDRESSES).assign(asset=assets)
    grouping = frame.groupby("asset")
    events = [event for r in rows for event in r["events"]]
    per_address = [[event for event in events if event["address"] == name] for name in ADDRESSES]
    return {
        "normal_days": len(ready),
        "available_days": int(ready.sum()),
        "unavailable_days_no_wind": int((~ready & ~wind).sum()),
        "unavailable_days_with_wind": int((~ready & wind).sum()),
        "false": errors.sum(axis=0).tolist(),
        "interval": E75["clustered_interval"](grouping[list(ADDRESSES)].sum().sum(axis=1), grouping.size()),
        "mixed_false": errors.sum(axis=0).tolist(),
        "targets": [len(records) for records in per_address],
        "timely": {
            str(t): [sum(e["delay"] is not None and e["delay"] <= t for e in records) for records in per_address]
            for t in DEADLINES
        },
        "available_targets": {
            str(t): [sum(e["available"][str(t)] for e in records) for records in per_address] for t in DEADLINES
        },
        "targets_with_wind": {
            str(t): [sum(e["wind_known"][str(t)] for e in records) for records in per_address] for t in DEADLINES
        },
        "events": events,
        "finite_count": np.sum([r["finite"] for r in rows], axis=0).tolist(),
        "finite_days": sum(r["bank_size"] for r in rows),
        "finite_cap": sum(r["bank_size"] // REQUIRED for r in rows),
        "finite_wind_contexts": sum(r["wind_known_bank"] for r in rows),
    }


def chart(sites, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    x = np.arange(len(SITES))
    labels = ("Общий", "Общий на доступных", "Две фиксированные", "Две сбалансированные", "Пересечение")
    for i, (rule, label) in enumerate(zip(RULES, labels, strict=True)):
        rows = [sites[site]["scaled_prefix"]["hourly"][rule] for site in SITES]
        pos = x + 0.15 * (i - 2)
        axes[0].bar(pos, [sum(r["false"]) / r["normal_days"] for r in rows], width=0.14, label=label)
        axes[1].bar(pos, [r["available_days"] / r["normal_days"] for r in rows], width=0.14)
    axes[0].axhline(0.05, color="0.5", linestyle="--")
    axes[1].axhline(0.90, color="0.5", linestyle="--")
    axes[0].set_ylabel("Ложных адресов за сутки")
    axes[1].set_ylabel("Доля доступных штатных суток")
    axes[0].legend(fontsize=8)
    for ax in axes:
        ax.set_xticks(x, SITES)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def smoke_check():
    full = np.arange(85, dtype=float)
    full[1] = full[0]
    rng = np.random.default_rng(77501)
    assert balanced_split(full) == balanced_split(rng.permutation(full)) == 41.0
    assert np.isnan(balanced_split(np.r_[np.zeros(50), np.ones(30), np.nan]))
    assert balanced_split(np.r_[np.zeros(40), np.ones(40), np.nan]) == 0.0
    empty = np.arange(78, dtype=float)
    assert np.isnan(balanced_split(np.r_[empty, np.nan]))
    values = np.column_stack((full, full[::-1]))
    held = role_audit(full, values, 40)
    for i in range(len(full)):
        ref = np.arange(len(full)) != i
        cut = select_cutoffs(full[ref], values[ref], full[i : i + 1], 40)
        for name, threshold in cut.items():
            np.testing.assert_array_equal(values[i] > threshold[0], held[name][i])
    wind = np.arange(24, dtype=float)
    changed = wind.copy()
    changed[8:] += 1000.0
    np.testing.assert_array_equal(wind_context(wind, [6, 8]), wind_context(changed, [6, 8]))
    changed[2:5] = np.nan
    assert np.isnan(wind_context(changed, [6])[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_check()
    sites, arrays = {}, {}
    with np.load(E104_ROOT / "results/releases.npz", allow_pickle=False) as previous:
        for site in SITES:
            variants, table, wind, border = replay_site(site, args.smoke)
            sites[site] = {}
            num = len(table)
            np.testing.assert_array_equal(table.episode.to_numpy(), previous[f"{site}__episode"][:num])
            arrays[f"{site}__episode"] = table.episode.to_numpy()
            arrays[f"{site}__asset"] = table.asset.to_numpy()
            arrays[f"{site}__start"] = table.start.to_numpy(dtype="datetime64[s]")
            arrays[f"{site}__context"] = wind
            arrays[f"{site}__fixed_border"] = border
            for (mode, method, clock, rule), rows in variants.items():
                old_key = f"{site}__{mode}__{clock}__{method}__release"
                key = f"{site}__{mode}__{method}__{clock}__{rule}"
                first = np.concatenate([r["first"] for r in rows])
                if rule == "pooled":
                    np.testing.assert_array_equal(first, previous[old_key][:num])
                if not args.smoke:
                    sites[site].setdefault(f"{mode}_{method}", {}).setdefault(clock, {})[rule] = summarize(rows)
                    arrays[key + "__release"] = first
                    arrays[key + "__cutoff"] = np.concatenate([r["cutoff"] for r in rows])
    if args.smoke:
        print("Passed tie-safe context grouping, role permutation, causal wind and E104 parity in nine episodes.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": sites,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(sites, out / "comparison.png")


if __name__ == "__main__":
    main()
