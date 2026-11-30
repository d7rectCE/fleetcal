"""Compute exact phase-threshold limits on fixed CARE forecast loss paths."""

import argparse
import json
import platform
import runpy
from dataclasses import dataclass
from fractions import Fraction
from itertools import islice, product
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E96_ROOT = HERE.parent / "E96-care-threshold-transfer"
E96 = runpy.run_path(str(E96_ROOT / "replay.py"))
E95, E75, E13 = (E96[name] for name in ("E95", "E75", "E13"))
HOUR, DAY, ADDRESSES, SITES, MODES, POLICY = (
    E96[name] for name in ("HOUR", "DAY", "ADDRESSES", "SITES", "MODES", "POLICY")
)
MISSING = -np.inf
CLOCKS = {"hourly": np.arange(1, 25), "six_hours": np.arange(6, 25, 6)}
FAMILIES = ("raised", "common", "two_blocks", "phase")


def site_paths(site, smoke):
    saved = {mode: E96["archive"](site, mode) for mode in MODES}
    measurements = {mode: {"healthy": [], "events": [[], []]} for mode in MODES}
    for i, args in enumerate(E95["site_inputs"](site)):
        source, meta, hourly, _, channels, exogenous = args
        frame, split, onset, _ = hourly
        fit_end = source["FIT_HOURS"]
        if saved["raw"][0][meta.event_id]["available"]:
            residuals, fit_pairs = source["residuals"](frame, fit_end)
            raw = np.abs(residuals["context"][:, :2])
            context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
            scaled, _ = E95["scaled_losses"](context, raw, fit_end)
            for mode, losses in zip(MODES, (raw, scaled), strict=True):
                cases, calendar = saved[mode]
                case = cases[meta.event_id]
                assert fit_pairs == case["fit_pairs"]
                table = calendar[meta.event_id]
                assert table.start.tolist() == frame.index[split::DAY].tolist()
                normal, events = episode_paths(losses, split, onset, case, table)
                measurements[mode]["healthy"].extend(normal)
                for dest, source_events in zip(measurements[mode]["events"], events, strict=True):
                    dest.extend(source_events)
        else:
            assert not saved["scaled"][0][meta.event_id]["available"]
        if smoke and i == 2:
            break

    result = {}
    for mode, measure in measurements.items():
        days = np.asarray(measure["healthy"], dtype=float).reshape(-1, DAY, 2)
        result[mode] = [
            {"healthy": days[:, :, address], "events": events} for address, events in enumerate(measure["events"])
        ]
    return result


def episode_paths(losses, split, onset, case, table):
    healthy, series, offsets = [], [], []
    old = np.full(2, np.inf)
    for i, row in enumerate(table.itertuples(index=False)):
        current = losses[split + i * DAY : split + (i + 1) * DAY]
        paired = int(np.isfinite(current).all(axis=1).sum())
        assert (len(current), paired) == (row.calendar_hours, row.paired_hours)
        response = np.arange(1, DAY + 1, dtype=float) + (row.start - onset) / HOUR
        response[len(current) :] = np.nan
        timely = (response > 0) & (response <= DAY)
        scores = np.full((DAY, 2), MISSING)
        for j, address in enumerate(ADDRESSES):
            cutoff = getattr(row, f"{address}_cutoff")
            assert np.isfinite(cutoff) and cutoff > 0
            observations = [*E75["loss_values"](current[:, j]), *([None] * (DAY - len(current)))]
            absolute = POLICY.scores(observations)
            scores[: len(current), j] = [
                v / cutoff if v is not None else MISSING for v in islice(absolute, len(current))
            ]
            fired = np.flatnonzero(scores[:, j] > 1)
            archived = getattr(row, f"{address}_alert")
            assert (fired[0] + 1 if len(fired) else None) == (int(archived) if pd.notna(archived) else None)
            if fired.size and timely[fired[0]]:
                old[j] = min(old[j], response[fired[0]])
        if case["label"] == "normal" and len(current) == DAY and paired >= 18:
            healthy.append(scores)
        if timely.any():
            series.append(scores)
            offsets.append(response)

    events = [[], []]
    for j, eligible in enumerate(case["targets"]):
        if eligible:
            assert 0 < len(series) <= 2
            assert (float(old[j]) if np.isfinite(old[j]) else None) == case["delay"][j]
            days = np.stack(series)[:, :, j]
            events[j].append((case["episode"], days, np.stack(offsets)))
    return healthy, events


@dataclass(frozen=True)
class Witness:
    block: int
    cutoff: float
    before: tuple[float, ...]
    false_days: tuple[int, ...]


def bits(flags):
    return int.from_bytes(np.packbits(flags, bitorder="little").tobytes(), byteorder="little")


def witnesses(groups, blocks, deadline, floor, budgets):
    count = max(blocks) + 1
    healthy = [
        np.stack([group["healthy"][:, blocks == block].max(axis=1) for block in range(count)]) for group in groups
    ]
    options = []
    for site, group in enumerate(groups):
        for _, paths, times in group["events"]:
            choices = set()
            eligible = (times > 0) & (times <= deadline) & np.isfinite(paths)
            for day, phase in np.argwhere(eligible):
                block = int(blocks[phase])
                cutoff = float(np.nextafter(paths[day, phase], -np.inf))
                before = tuple(
                    float(paths[day, :phase][blocks[:phase] == j].max(initial=MISSING)) for j in range(count)
                )
                if cutoff < floor or before[block] > cutoff:
                    continue
                false = tuple(bits(values[block] > cutoff) for values in healthy)
                if any(mask.bit_count() > q for mask, q in zip(false, budgets, strict=True)):
                    continue
                choices.add(Witness(block, cutoff, before, false))
            order = lambda c: (sum(mask.bit_count() for mask in c.false_days), c.block, -c.cutoff, c.before)
            options.append((site, tuple(sorted(choices, key=order))))
    return options


def objective(found, total, false):
    worst = min((Fraction(h, n) for h, n in zip(found, total, strict=True) if n), default=Fraction())
    return worst, sum(found), -sum(false)


def best_profile(options, count, total, budgets):
    zero = (0,) * len(total)
    best = objective(zero, total, zero)
    chosen = ()
    visited = 0

    def search(remaining, present, found, masks):
        nonlocal best, chosen, visited
        visited += 1
        errors = tuple(mask.bit_count() for mask in masks)
        upper = list(found)
        for site, choices in remaining:
            if choices:
                upper[site] += 1
        if objective(upper, total, errors) <= best:
            return
        current = objective(found, total, errors)
        if current > best:
            best, chosen = current, present
        possible = [row for row in remaining if row[1]]
        if not possible:
            return
        pick = min(range(len(possible)), key=lambda i: len(possible[i][1]))
        site, choices = possible.pop(pick)
        for candidate in choices:
            merged = tuple(a | b for a, b in zip(masks, candidate.false_days, strict=True))
            if any(mask.bit_count() > q for mask, q in zip(merged, budgets, strict=True)):
                continue
            next_rows = [
                (
                    loc,
                    tuple(
                        other
                        for other in alternatives
                        if candidate.before[other.block] <= other.cutoff
                        and other.before[candidate.block] <= candidate.cutoff
                    ),
                )
                for loc, alternatives in possible
            ]
            plus = list(found)
            plus[site] += 1
            search(next_rows, (*present, candidate), plus, merged)
        search(possible, present, found, masks)

    search(options, (), zero, zero)
    cutoff = np.full(count, np.inf)
    for item in chosen:
        cutoff[item.block] = min(cutoff[item.block], item.cutoff)
    return cutoff, best, visited


def profile_counts(groups, profile, deadline):
    output = []
    for group in groups:
        normal = (group["healthy"] > profile).any(axis=1)
        detections = {}
        for label, paths, times in group["events"]:
            crossings = paths > profile
            first = crossings.argmax(axis=1)
            delay = times[np.arange(len(paths)), first]
            hits = delay[crossings.any(axis=1) & (delay > 0) & (delay <= deadline)]
            if len(hits):
                detections[int(label)] = float(hits.min())
        output.append(
            {
                "normal_days": len(normal),
                "false": int(normal.sum()),
                "target": len(group["events"]),
                "hits": len(detections),
                "detections": detections,
            }
        )
    return output


def evaluated(result):
    return objective(
        [r["hits"] for r in result],
        [r["target"] for r in result],
        [r["false"] for r in result],
    )


def frontier(groups, blocks, deadline, *, floor=MISSING, quotas=None):
    count = int(max(blocks) + 1)
    total = tuple(len(g["events"]) for g in groups)
    budgets = tuple(len(g["healthy"]) // 40 for g in groups) if quotas is None else quotas
    options = witnesses(groups, blocks, deadline, floor, budgets)
    cutoff, value, visited = best_profile(options, count, total, budgets)
    results = profile_counts(groups, cutoff[blocks], deadline)
    assert evaluated(results) == value
    assert all(r["false"] <= q for r, q in zip(results, budgets, strict=True))
    return {
        "worst_rate": float(value[0]),
        "cutoff": [float(x) if np.isfinite(x) else None for x in cutoff],
        "options": sum(len(choices) for _, choices in options),
        "nodes": visited,
        "sites": results,
    }


def sliced(site, clock):
    positions = clock - 1
    return {
        "healthy": site["healthy"][:, positions],
        "events": [(label, scores[:, positions], time[:, positions]) for label, scores, time in site["events"]],
    }


def families(clock):
    common = np.zeros(len(clock), dtype=int)
    return (common, common, (clock > 12).astype(int), np.arange(len(clock)))


def individual_minima(group, deadline):
    evidence = []
    for event, scores, times in group["events"]:
        reviews = np.argwhere((times > 0) & (times <= deadline) & np.isfinite(scores))
        choices = (
            (int((group["healthy"][:, phase] >= scores[day, phase]).sum()), float(times[day, phase]), int(phase + 1))
            for day, phase in reviews
        )
        best = min(choices, default=None)
        evidence.append(
            {
                "event": int(event),
                "minimum_false": best[0] if best else None,
                "delay": best[1] if best else None,
                "tick": best[2] if best else None,
            }
        )
    return evidence


def run(data):
    previous = json.loads((E96_ROOT / "results/summary.json").read_text(encoding="utf-8"))
    results = {}
    for mode in MODES:
        results[mode] = {}
        for j, address in enumerate(ADDRESSES):
            configs = {}
            for clock_name, clock in CLOCKS.items():
                groups = {site: sliced(data[site][mode][j], clock) for site in SITES}
                configs[clock_name] = {}
                for deadline in (12, 24):
                    bounds = {}
                    for family, blocks in zip(FAMILIES, families(clock), strict=True):
                        family_result = {}
                        for scope in (*SITES, "common"):
                            chosen = SITES if scope == "common" else (scope,)
                            result = frontier(
                                [groups[site] for site in chosen],
                                blocks,
                                deadline,
                                floor=1.0 if family == "raised" else MISSING,
                            )
                            if deadline == DAY and clock_name == "hourly" and family == "raised":
                                archived = previous[mode]["frontier"][address][scope]["sites"]
                                assert evaluated(result["sites"]) == evaluated([archived[s] for s in chosen])
                            result["sites"] = dict(zip(chosen, result["sites"], strict=True))
                            family_result[scope] = result
                        bounds[family] = family_result
                    configs[clock_name][deadline] = bounds
            results[mode][address] = configs
    return results


def check_small():
    for seed in (77901, 77902):
        rng = np.random.default_rng(seed)
        for _ in range(10):
            groups = []
            for loc in range(2):
                paths = rng.integers(0, 5, size=(2, 2, 4)).astype(float)
                paths[rng.random(paths.shape) < 0.2] = MISSING
                times = np.array([[-1, 0, 1, 2], [3, 4, 5, 6]])
                groups.append(
                    {
                        "healthy": rng.integers(0, 5, size=(5, 4)).astype(float),
                        "events": [(loc * 2 + j, path, times) for j, path in enumerate(paths)],
                    }
                )
            quotas = (1, 2)
            values = [*np.nextafter(np.arange(5, dtype=float), -np.inf), np.inf]
            for blocks in (np.zeros(4, dtype=int), np.array([0, 0, 1, 1]), np.arange(4)):
                actual = frontier(groups, blocks, 4, quotas=quotas)
                feasible = []
                for cut in product(values, repeat=max(blocks) + 1):
                    outcome = profile_counts(groups, np.asarray(cut)[blocks], 4)
                    if all(r["false"] <= q for r, q in zip(outcome, quotas, strict=True)):
                        feasible.append(evaluated(outcome))
                assert evaluated(actual["sites"]) == max(feasible)


def chart(results, output):
    fig, axes = plt.subplots(2, 2, figsize=(8.8, 5.2), layout="constrained", sharex=True, sharey=True)
    x = np.arange(len(SITES))
    labels = ("Множитель ≥1", "Общий порог", "Два порога", "По каждому такту")
    for i, mode in enumerate(MODES):
        for j, address in enumerate(ADDRESSES):
            ax = axes[i, j]
            main = results[mode][address]["hourly"][24]
            for k, family in enumerate(FAMILIES):
                rates = [main[family][site]["worst_rate"] for site in SITES]
                ax.bar(x + 0.18 * (k - 1.5), rates, width=0.17, label=labels[k])
            ax.axhline(0.60, ls="--", color="0.5")
            ax.set_xticks(x, SITES)
            ax.set_title(("MAE" if i == 0 else "MAE с поправкой") + (" · мощность" if j == 0 else " · масло"))
    axes[1, 1].legend(loc="upper right", fontsize=8)
    fig.supylabel("Предельная доля в срок")
    fig.savefig(output, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        check_small()
    data = {site: site_paths(site, args.smoke) for site in SITES}
    if args.smoke:
        print("Passed exhaustive small-path comparisons and first-release parity on nine episodes.")
        return
    results = run(data)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "frontier": results,
        "individual_hourly_24h": {
            site: {
                mode: {name: individual_minima(group, 24) for name, group in zip(ADDRESSES, groups, strict=True)}
                for mode, groups in variants.items()
            }
            for site, variants in data.items()
        },
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    rows = {}
    for site, variants in data.items():
        for mode, addresses in variants.items():
            for address, group in zip(ADDRESSES, addresses, strict=True):
                key = f"{site}_{mode}_{address}"
                rows[key + "_healthy"] = group["healthy"]
                for label, scores, times in group["events"]:
                    rows[f"{key}_{label}_score"] = scores
                    rows[f"{key}_{label}_time"] = times
    np.savez_compressed(out / "paths.npz", **rows)
    chart(results, out / "comparison.png")


if __name__ == "__main__":
    main()
